from __future__ import annotations

import logging
from pathlib import Path

from PySide6.QtCore import QThread, Signal

from app.core.auto_cropper import AutoCropper
from app.core.background_remover import BackgroundRemover
from app.core.constants import REVIEW_NEEDED, REVIEW_NORMAL, STATUS_DONE, STATUS_FAILED, STATUS_PROCESSING, STATUS_REVIEW
from app.core.database import Database
from app.core.face_detector import FaceDetector
from app.core.project_manager import ProjectContext

logger = logging.getLogger(__name__)


class BatchWorker(QThread):
    progress_changed = Signal(int, int, str)
    item_changed = Signal(int, str)
    finished_with_summary = Signal(int, int)

    def __init__(
        self,
        context: ProjectContext,
        preset_key: str,
        output_size: tuple[int, int],
        framing_key: str,
        include_failed: bool = False,
        include_done: bool = False,
    ):
        super().__init__()
        self.context = context
        self.preset_key = preset_key
        self.output_size = output_size
        self.framing_key = framing_key
        self.include_failed = include_failed
        self.include_done = include_done
        self._stop_requested = False

    def stop(self) -> None:
        self._stop_requested = True

    def run(self) -> None:
        db = Database(self.context.db_path)
        remover = BackgroundRemover()
        detector = FaceDetector()
        cropper = AutoCropper()
        done = 0
        failed = 0
        try:
            photos = db.photos_for_processing(include_failed=self.include_failed, include_done=self.include_done)
            total = len(photos)
            for index, photo in enumerate(photos, start=1):
                if self._stop_requested:
                    break
                self.progress_changed.emit(index - 1, total, Path(photo["original_path"]).name)
                try:
                    db.update_photo_processing(photo["id"], status=STATUS_PROCESSING)
                    self.item_changed.emit(photo["id"], STATUS_PROCESSING)

                    original = Path(photo["original_path"])
                    bg_path = self.context.bg_removed_dir / f"{original.stem}.png"
                    cropped_path = self.context.cropped_dir / f"{original.stem}.png"
                    preview_path = self.context.preview_dir / f"{original.stem}.jpg"

                    remover.remove_background(original, bg_path)
                    faces = detector.detect(original)
                    face = faces[0] if len(faces) == 1 else None
                    crop_result = cropper.crop(
                        bg_path,
                        cropped_path,
                        preview_path,
                        face,
                        self.preset_key,
                        self.output_size,
                        self.framing_key,
                    )

                    if len(faces) == 1 and crop_result.aligned:
                        status = STATUS_DONE
                        review = REVIEW_NORMAL
                        face_detected = True
                    else:
                        status = STATUS_REVIEW
                        review = REVIEW_NEEDED
                        face_detected = len(faces) == 1

                    db.update_photo_processing(
                        photo["id"],
                        bg_removed_path=str(bg_path),
                        cropped_path=str(cropped_path),
                        preview_path=str(preview_path),
                        face_detected=face_detected,
                        status=status,
                        review_status=review,
                    )
                    done += 1
                    self.item_changed.emit(photo["id"], status)
                except Exception as exc:  # noqa: BLE001
                    failed += 1
                    logger.exception("Pemrosesan foto gagal: %s", photo["original_path"])
                    db.update_photo_processing(photo["id"], status=STATUS_FAILED, review_status=REVIEW_NEEDED)
                    self.item_changed.emit(photo["id"], f"{STATUS_FAILED}: {exc}")
                self.progress_changed.emit(index, total, Path(photo["original_path"]).name)
        finally:
            detector.close()
            db.close()
            self.finished_with_summary.emit(done, failed)
