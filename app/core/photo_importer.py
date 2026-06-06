from __future__ import annotations

import logging
from pathlib import Path

from app.core.constants import SUPPORTED_IMAGE_EXTENSIONS
from app.core.database import Database
from app.core.file_utils import copy_unique
from app.core.project_manager import ProjectContext

logger = logging.getLogger(__name__)


class PhotoImporter:
    def __init__(self, context: ProjectContext, db: Database):
        self.context = context
        self.db = db

    def import_folder(self, folder: Path) -> tuple[int, list[str]]:
        imported = 0
        errors: list[str] = []
        for path in sorted(folder.iterdir()):
            if not path.is_file() or path.suffix.lower() not in SUPPORTED_IMAGE_EXTENSIONS:
                continue
            try:
                copied = copy_unique(path, self.context.raw_dir)
                inserted_id = self.db.insert_photo(str(copied))
                if inserted_id is not None:
                    imported += 1
            except Exception as exc:  # noqa: BLE001
                logger.exception("Foto gagal diimport: %s", path)
                errors.append(f"{path.name}: {exc}")
        return imported, errors

