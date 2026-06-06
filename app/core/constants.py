from __future__ import annotations

from dataclasses import dataclass
from typing import Final


STATUS_UNPROCESSED: Final = "Belum Diproses"
STATUS_PROCESSING: Final = "Diproses"
STATUS_DONE: Final = "Selesai Diproses"
STATUS_REVIEW: Final = "Perlu Review"
STATUS_FAILED: Final = "Gagal"

REVIEW_NORMAL: Final = "Normal"
REVIEW_NEEDED: Final = "Perlu Review"

SUPPORTED_IMAGE_EXTENSIONS: Final = {".jpg", ".jpeg", ".png"}


@dataclass(frozen=True)
class PhotoPreset:
    key: str
    label: str
    width: int
    height: int


@dataclass(frozen=True)
class CropFramingPreset:
    key: str
    label: str
    target_face_x: float
    target_face_y: float
    face_height_ratio: float
    min_face_height_ratio: float
    max_face_height_ratio: float
    horizontal_tolerance: float = 0.06
    vertical_tolerance: float = 0.06
    min_zoom: float = 0.72
    max_zoom: float = 1.55
    max_adjustments: int = 12


PHOTO_PRESETS: Final = {
    "3x4": PhotoPreset("3x4", "3x4 - 900 x 1200 px", 900, 1200),
    "4x6": PhotoPreset("4x6", "4x6 - 1200 x 1800 px", 1200, 1800),
    "2x3": PhotoPreset("2x3", "2x3 - 600 x 900 px", 600, 900),
    "half_body": PhotoPreset("half_body", "Setengah badan - 1000 x 1500 px", 1000, 1500),
    "square": PhotoPreset("square", "Kotak - 1000 x 1000 px", 1000, 1000),
    "custom": PhotoPreset("custom", "Custom", 900, 1200),
}

CROP_FRAMING_PRESETS: Final = {
    "bust": CropFramingPreset(
        "bust",
        "Pas foto dada - kepala dekat atas",
        target_face_x=0.50,
        target_face_y=0.28,
        face_height_ratio=0.28,
        min_face_height_ratio=0.24,
        max_face_height_ratio=0.34,
    ),
    "half_body_tight": CropFramingPreset(
        "half_body_tight",
        "Setengah badan rapat",
        target_face_x=0.50,
        target_face_y=0.24,
        face_height_ratio=0.22,
        min_face_height_ratio=0.18,
        max_face_height_ratio=0.27,
    ),
    "half_body": CropFramingPreset(
        "half_body",
        "Setengah badan longgar",
        target_face_x=0.50,
        target_face_y=0.22,
        face_height_ratio=0.18,
        min_face_height_ratio=0.14,
        max_face_height_ratio=0.23,
    ),
    "headshot": CropFramingPreset(
        "headshot",
        "Wajah dan bahu",
        target_face_x=0.50,
        target_face_y=0.34,
        face_height_ratio=0.36,
        min_face_height_ratio=0.31,
        max_face_height_ratio=0.44,
    ),
}

DEFAULT_SETTINGS: Final = {
    "photo_preset": "3x4",
    "crop_framing": "bust",
    "custom_photo_width": "900",
    "custom_photo_height": "1200",
    "background_color": "Putih",
    "custom_background_color": "#FFFFFF",
    "filename_format": "{kelas}_{nis}_{nama_siswa}",
    "jpg_quality": "92",
    "worker_count": "1",
    "save_preview": "1",
}

BACKGROUND_COLORS: Final = {
    "Transparan": None,
    "Putih": "#FFFFFF",
    "Biru": "#1E5BFF",
    "Merah": "#D91E18",
    "Custom warna": None,
}


def resolve_photo_size(preset_key: str, custom_width: int | str | None = None, custom_height: int | str | None = None) -> tuple[int, int]:
    if preset_key == "custom":
        width = _positive_int(custom_width, PHOTO_PRESETS["3x4"].width)
        height = _positive_int(custom_height, PHOTO_PRESETS["3x4"].height)
        return width, height
    preset = PHOTO_PRESETS.get(preset_key, PHOTO_PRESETS["3x4"])
    return preset.width, preset.height


def resolve_crop_framing(framing_key: str | None) -> CropFramingPreset:
    return CROP_FRAMING_PRESETS.get(framing_key or "bust", CROP_FRAMING_PRESETS["bust"])


def _positive_int(value: int | str | None, fallback: int) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return fallback
    return parsed if parsed > 0 else fallback
