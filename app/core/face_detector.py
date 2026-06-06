from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import cv2

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class FaceBox:
    x: int
    y: int
    width: int
    height: int
    score: float = 0.0


class FaceDetector:
    def __init__(self) -> None:
        self._mp_detection = None
        self._mp_model = None
        try:
            import mediapipe as mp

            self._mp_detection = mp.solutions.face_detection
            self._mp_model = self._mp_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5)
        except Exception as exc:  # noqa: BLE001
            logger.warning("MediaPipe tidak tersedia, face detection memakai OpenCV Haar: %s", exc)

        cascade_path = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
        self._haar = cv2.CascadeClassifier(str(cascade_path))

    def close(self) -> None:
        if self._mp_model is not None:
            self._mp_model.close()

    def detect(self, image_path: Path) -> list[FaceBox]:
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"Foto gagal dibaca: {image_path}")

        if self._mp_model is not None:
            return self._detect_mediapipe(image)
        return self._detect_haar(image)

    def _detect_mediapipe(self, image) -> list[FaceBox]:
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        height, width = rgb.shape[:2]
        result = self._mp_model.process(rgb)
        boxes: list[FaceBox] = []
        for detection in result.detections or []:
            relative = detection.location_data.relative_bounding_box
            x = max(0, int(relative.xmin * width))
            y = max(0, int(relative.ymin * height))
            w = min(width - x, int(relative.width * width))
            h = min(height - y, int(relative.height * height))
            score = float(detection.score[0]) if detection.score else 0.0
            boxes.append(FaceBox(x=x, y=y, width=w, height=h, score=score))
        return boxes

    def _detect_haar(self, image) -> list[FaceBox]:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self._haar.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40))
        return [FaceBox(int(x), int(y), int(w), int(h), 0.0) for x, y, w, h in faces]

