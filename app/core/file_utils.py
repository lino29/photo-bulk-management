from __future__ import annotations

import re
import shutil
from pathlib import Path


WINDOWS_ILLEGAL_CHARS = r'<>:"/\|?*'


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def unique_path(path: Path) -> Path:
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    parent = path.parent
    counter = 1
    while True:
        candidate = parent / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def copy_unique(source: Path, destination_dir: Path) -> Path:
    ensure_dir(destination_dir)
    destination = unique_path(destination_dir / source.name)
    shutil.copy2(source, destination)
    return destination


def safe_filename(value: str, replace_spaces: bool = True) -> str:
    cleaned = "".join("_" if char in WINDOWS_ILLEGAL_CHARS else char for char in value)
    cleaned = re.sub(r"\s+", "_", cleaned.strip()) if replace_spaces else cleaned.strip()
    cleaned = re.sub(r"_+", "_", cleaned)
    cleaned = cleaned.strip(" ._")
    return cleaned or "tanpa_nama"


def relative_to_project(path: Path, project_root: Path) -> str:
    try:
        return str(path.resolve().relative_to(project_root.resolve()))
    except ValueError:
        return str(path.resolve())

