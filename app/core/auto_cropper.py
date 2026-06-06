from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from app.core.constants import resolve_crop_framing, resolve_photo_size
from app.core.face_detector import FaceBox
from app.core.image_utils import open_image, save_preview


@dataclass(frozen=True)
class CropResult:
    output_path: Path
    preview_path: Path
    used_face: bool
    aligned: bool = True


class AutoCropper:
    def crop(
        self,
        input_path: Path,
        output_path: Path,
        preview_path: Path,
        face: FaceBox | None,
        preset_key: str = "3x4",
        output_size: tuple[int, int] | None = None,
        framing_key: str = "bust",
    ) -> CropResult:
        output_width, output_height = output_size or resolve_photo_size(preset_key)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        preview_path.parent.mkdir(parents=True, exist_ok=True)

        with open_image(input_path) as source:
            image = source.convert("RGBA")
            crop_box = self._face_crop_box(image.size, face, output_width / output_height, framing_key)
            cropped = image.crop(crop_box).resize((output_width, output_height), Image.Resampling.LANCZOS)
            cropped.save(output_path, "PNG")

        save_preview(output_path, preview_path)
        aligned = False
        if face is not None:
            framing = resolve_crop_framing(framing_key)
            aligned = self._is_crop_aligned(self._crop_metrics(crop_box, face), framing)
        return CropResult(output_path=output_path, preview_path=preview_path, used_face=face is not None, aligned=aligned)

    def manual_crop(
        self,
        input_path: Path,
        output_path: Path,
        preview_path: Path,
        *,
        center_x_ratio: float,
        top_ratio: float,
        zoom: float,
        preset_key: str = "3x4",
        output_size: tuple[int, int] | None = None,
    ) -> CropResult:
        output_width, output_height = output_size or resolve_photo_size(preset_key)
        with open_image(input_path) as source:
            image = source.convert("RGBA")
            width, height = image.size
            ratio = output_width / output_height
            crop_height = int(height / max(1.0, zoom))
            crop_width = int(crop_height * ratio)
            if crop_width > width:
                crop_width = int(width / max(1.0, zoom))
                crop_height = int(crop_width / ratio)
            center_x = int(width * center_x_ratio)
            left = center_x - crop_width // 2
            top = int((height - crop_height) * top_ratio)
            left, top, right, bottom = self._clamp_box(left, top, crop_width, crop_height, width, height)
            cropped = image.crop((left, top, right, bottom)).resize((output_width, output_height), Image.Resampling.LANCZOS)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            cropped.save(output_path, "PNG")
        save_preview(output_path, preview_path)
        return CropResult(output_path=output_path, preview_path=preview_path, used_face=False, aligned=True)

    def _face_crop_box(
        self,
        image_size: tuple[int, int],
        face: FaceBox | None,
        target_ratio: float,
        framing_key: str = "bust",
    ) -> tuple[int, int, int, int]:
        image_width, image_height = image_size
        if face is None:
            return self._center_crop_box(image_width, image_height, target_ratio)

        framing = resolve_crop_framing(framing_key)
        zoom = 1.0
        best_box: tuple[int, int, int, int] | None = None
        best_score = float("inf")

        for _ in range(framing.max_adjustments):
            box = self._box_from_face_anchor(image_width, image_height, face, target_ratio, framing, zoom)
            metrics = self._crop_metrics(box, face)
            score = self._crop_score(metrics, framing)
            if score < best_score:
                best_box = box
                best_score = score
            if self._is_crop_aligned(metrics, framing):
                return box

            next_zoom = self._next_zoom(metrics, framing, zoom)
            if abs(next_zoom - zoom) < 0.001:
                break
            zoom = next_zoom

        return best_box or self._center_crop_box(image_width, image_height, target_ratio)

    def _box_from_face_anchor(
        self,
        image_width: int,
        image_height: int,
        face: FaceBox,
        target_ratio: float,
        framing,
        zoom: float,
    ) -> tuple[int, int, int, int]:
        face_center_x = face.x + face.width / 2
        face_center_y = face.y + face.height / 2
        desired_face_ratio = framing.face_height_ratio * zoom

        crop_height = face.height / desired_face_ratio
        crop_width = crop_height * target_ratio

        if crop_width > image_width:
            crop_width = image_width
            crop_height = crop_width / target_ratio
        if crop_height > image_height:
            crop_height = image_height
            crop_width = crop_height * target_ratio
        if crop_width > image_width:
            crop_width = image_width
            crop_height = crop_width / target_ratio

        left = int(face_center_x - crop_width * framing.target_face_x)
        top = int(face_center_y - crop_height * framing.target_face_y)
        return self._clamp_box(left, top, int(crop_width), int(crop_height), image_width, image_height)

    def _crop_metrics(self, box: tuple[int, int, int, int], face: FaceBox) -> dict[str, float]:
        left, top, right, bottom = box
        crop_width = max(1, right - left)
        crop_height = max(1, bottom - top)
        face_center_x = face.x + face.width / 2
        face_center_y = face.y + face.height / 2
        return {
            "face_center_x": (face_center_x - left) / crop_width,
            "face_center_y": (face_center_y - top) / crop_height,
            "face_height_ratio": face.height / crop_height,
        }

    def _is_crop_aligned(self, metrics: dict[str, float], framing) -> bool:
        return (
            abs(metrics["face_center_x"] - framing.target_face_x) <= framing.horizontal_tolerance
            and abs(metrics["face_center_y"] - framing.target_face_y) <= framing.vertical_tolerance
            and framing.min_face_height_ratio <= metrics["face_height_ratio"] <= framing.max_face_height_ratio
        )

    def _crop_score(self, metrics: dict[str, float], framing) -> float:
        size_penalty = 0.0
        if metrics["face_height_ratio"] < framing.min_face_height_ratio:
            size_penalty = framing.min_face_height_ratio - metrics["face_height_ratio"]
        elif metrics["face_height_ratio"] > framing.max_face_height_ratio:
            size_penalty = metrics["face_height_ratio"] - framing.max_face_height_ratio
        return (
            abs(metrics["face_center_x"] - framing.target_face_x) * 1.2
            + abs(metrics["face_center_y"] - framing.target_face_y) * 1.8
            + size_penalty * 2.0
        )

    def _next_zoom(self, metrics: dict[str, float], framing, zoom: float) -> float:
        if metrics["face_height_ratio"] < framing.min_face_height_ratio:
            zoom *= 1.08
        elif metrics["face_height_ratio"] > framing.max_face_height_ratio:
            zoom *= 0.92
        elif metrics["face_center_y"] > framing.target_face_y + framing.vertical_tolerance:
            zoom *= 1.07
        elif metrics["face_center_y"] < framing.target_face_y - framing.vertical_tolerance:
            zoom *= 0.94
        elif abs(metrics["face_center_x"] - framing.target_face_x) > framing.horizontal_tolerance:
            zoom *= 1.05
        return max(framing.min_zoom, min(framing.max_zoom, zoom))

    def _center_crop_box(self, width: int, height: int, target_ratio: float) -> tuple[int, int, int, int]:
        current_ratio = width / height
        if current_ratio > target_ratio:
            crop_height = height
            crop_width = int(height * target_ratio)
        else:
            crop_width = width
            crop_height = int(width / target_ratio)
        left = (width - crop_width) // 2
        top = (height - crop_height) // 2
        return left, top, left + crop_width, top + crop_height

    def _clamp_box(
        self,
        left: int,
        top: int,
        crop_width: int,
        crop_height: int,
        image_width: int,
        image_height: int,
    ) -> tuple[int, int, int, int]:
        crop_width = min(crop_width, image_width)
        crop_height = min(crop_height, image_height)
        left = max(0, min(left, image_width - crop_width))
        top = max(0, min(top, image_height - crop_height))
        return left, top, left + crop_width, top + crop_height
