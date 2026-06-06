from __future__ import annotations

import logging
from pathlib import Path

from PIL import Image

from app.core.constants import BACKGROUND_COLORS, resolve_photo_size
from app.core.database import Database
from app.core.filename_formatter import format_student_filename
from app.core.image_utils import flatten_background, open_image

logger = logging.getLogger(__name__)


class ImageExporter:
    def __init__(self, db: Database):
        self.db = db

    def export_assigned(
        self,
        output_dir: Path,
        *,
        file_format: str,
        preset_key: str,
        background_name: str,
        custom_background: str,
        filename_format: str,
        jpg_quality: int,
        output_size: tuple[int, int] | None = None,
    ) -> tuple[int, list[str]]:
        output_dir.mkdir(parents=True, exist_ok=True)
        output_width, output_height = output_size or resolve_photo_size(preset_key)
        extension = ".png" if file_format.upper() == "PNG" else ".jpg"
        exported = 0
        errors: list[str] = []

        photos = [photo for photo in self.db.list_photos("Sudah diberi nama") if photo["cropped_path"]]
        for photo in photos:
            try:
                destination = format_student_filename(
                    filename_format,
                    name=photo["student_name"] or "",
                    nis=photo["nis"] or "",
                    class_name=photo["class_name"] or "",
                    extension=extension,
                    output_dir=output_dir,
                )
                background = self._resolve_background(background_name, custom_background)
                with open_image(Path(photo["cropped_path"])) as source:
                    image = source.convert("RGBA").resize((output_width, output_height), Image.Resampling.LANCZOS)
                    if extension == ".jpg":
                        flatten_background(image, background or "#FFFFFF").save(destination, "JPEG", quality=jpg_quality)
                    else:
                        if background_name == "Transparan":
                            image.save(destination, "PNG")
                        else:
                            flatten_background(image, background or "#FFFFFF").save(destination, "PNG")
                self.db.set_final_path(photo["id"], str(destination))
                exported += 1
            except Exception as exc:  # noqa: BLE001
                logger.exception("Export foto gagal: %s", photo["id"])
                errors.append(f"Foto ID {photo['id']}: {exc}")
        return exported, errors

    def _resolve_background(self, background_name: str, custom_background: str) -> str:
        if background_name == "Custom warna":
            return custom_background or "#FFFFFF"
        if background_name == "Transparan":
            return custom_background or "#FFFFFF"
        return BACKGROUND_COLORS.get(background_name) or custom_background or "#FFFFFF"
