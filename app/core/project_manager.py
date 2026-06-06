from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from app.core.database import Database
from app.core.file_utils import ensure_dir, safe_filename
from app.core.logger import configure_logging


PROJECT_DIRS = (
    "raw",
    "processed/bg_removed",
    "processed/cropped",
    "processed/preview",
    "output",
    "data",
    "logs",
)


@dataclass(frozen=True)
class ProjectContext:
    root: Path
    db_path: Path

    @property
    def raw_dir(self) -> Path:
        return self.root / "raw"

    @property
    def bg_removed_dir(self) -> Path:
        return self.root / "processed" / "bg_removed"

    @property
    def cropped_dir(self) -> Path:
        return self.root / "processed" / "cropped"

    @property
    def preview_dir(self) -> Path:
        return self.root / "processed" / "preview"

    @property
    def output_dir(self) -> Path:
        return self.root / "output"

    @property
    def data_dir(self) -> Path:
        return self.root / "data"

    @property
    def logs_dir(self) -> Path:
        return self.root / "logs"


class ProjectManager:
    @staticmethod
    def create_project(base_dir: Path, project_name: str) -> ProjectContext:
        project_root = base_dir / safe_filename(project_name, replace_spaces=True)
        project_root.mkdir(parents=True, exist_ok=True)
        return ProjectManager.initialize_project(project_root, project_name)

    @staticmethod
    def open_project(path: Path) -> ProjectContext:
        project_root = path
        if path.is_file():
            project_root = path.parent.parent if path.parent.name == "data" else path.parent
        return ProjectManager.initialize_project(project_root, project_root.name)

    @staticmethod
    def initialize_project(project_root: Path, project_name: str) -> ProjectContext:
        for relative in PROJECT_DIRS:
            ensure_dir(project_root / relative)

        context = ProjectContext(
            root=project_root.resolve(),
            db_path=(project_root / "data" / "project.sqlite").resolve(),
        )
        configure_logging(context.logs_dir)

        db = Database(context.db_path)
        db.initialize()
        db.set_metadata("project_name", project_name)
        db.set_metadata("project_root", str(context.root))
        db.close()
        return context

