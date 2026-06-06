from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Photo:
    id: int
    original_path: str
    processing_status: str
    review_status: str
    assigned_student_id: int | None = None

