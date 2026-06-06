from __future__ import annotations

from pathlib import Path

from app.core.file_utils import safe_filename, unique_path


def format_student_filename(
    pattern: str,
    *,
    name: str,
    nis: str = "",
    class_name: str = "",
    extension: str,
    output_dir: Path,
) -> Path:
    value = pattern.format(
        nama_siswa=name or "tanpa_nama",
        nis=nis or "tanpa_nis",
        kelas=class_name or "tanpa_kelas",
    )
    safe = safe_filename(value)
    if not extension.startswith("."):
        extension = f".{extension}"
    return unique_path(output_dir / f"{safe}{extension.lower()}")

