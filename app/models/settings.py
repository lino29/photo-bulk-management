from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    photo_preset: str
    background_color: str
    filename_format: str
    jpg_quality: int
    worker_count: int
    save_preview: bool

