from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QInputDialog,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QStackedWidget,
    QWidget,
)

from app import __app_name__
from app.core.database import Database
from app.core.project_manager import ProjectContext, ProjectManager
from app.ui.dashboard_page import DashboardPage
from app.ui.export_page import ExportPage
from app.ui.import_page import ImportPage
from app.ui.processing_page import ProcessingPage
from app.ui.review_page import ReviewPage
from app.ui.settings_page import SettingsPage
from app.ui.style import APP_STYLESHEET


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(__app_name__)
        self.resize(1280, 820)
        self.setStyleSheet(APP_STYLESHEET)
        self.context: ProjectContext | None = None
        self.db: Database | None = None

        root = QWidget()
        root.setObjectName("appRoot")
        layout = QHBoxLayout(root)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(14)
        self.nav = QListWidget()
        self.nav.setObjectName("sideNav")
        self.nav.setFixedWidth(210)
        self.stack = QStackedWidget()
        self.stack.setObjectName("contentStack")
        layout.addWidget(self.nav)
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(root)

        self.pages = [
            ("Dashboard", DashboardPage(self)),
            ("Import Data", ImportPage(self)),
            ("Batch Processing", ProcessingPage(self)),
            ("Review & Penamaan", ReviewPage(self)),
            ("Export", ExportPage(self)),
            ("Settings", SettingsPage(self)),
        ]
        for label, page in self.pages:
            self.nav.addItem(QListWidgetItem(label))
            self.stack.addWidget(page)
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.nav.setCurrentRow(0)

    def create_project(self) -> None:
        base = QFileDialog.getExistingDirectory(self, "Pilih Folder Induk Project")
        if not base:
            return
        name, ok = QInputDialog.getText(self, "Nama Project", "Nama project:")
        if not ok or not name.strip():
            return
        try:
            context = ProjectManager.create_project(Path(base), name.strip())
            self.set_project(context)
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Gagal membuat project", str(exc))

    def open_project(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Buka Folder Project")
        if not folder:
            return
        try:
            context = ProjectManager.open_project(Path(folder))
            self.set_project(context)
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Gagal membuka project", str(exc))

    def set_project(self, context: ProjectContext) -> None:
        if self.db:
            self.db.close()
        self.context = context
        self.db = Database(context.db_path)
        self.db.initialize()
        self.refresh_all()
        self.statusBar().showMessage(f"Project aktif: {context.root}")

    def ensure_project(self) -> bool:
        if self.context and self.db:
            return True
        QMessageBox.information(self, "Project belum dibuka", "Buat atau buka project terlebih dahulu.")
        return False

    def refresh_all(self) -> None:
        for _, page in self.pages:
            refresh = getattr(page, "refresh", None)
            if callable(refresh):
                refresh()

    def closeEvent(self, event) -> None:  # noqa: N802
        if self.db:
            self.db.close()
        super().closeEvent(event)
