from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Student:
    id: int
    name: str
    nis: str = ""
    class_name: str = ""
    is_assigned: bool = False

