from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.core.photo_importer import PhotoImporter
from app.core.student_importer import StudentImporter


class ColumnMappingDialog(QDialog):
    def __init__(self, columns: list[str], guessed: dict[str, str | None], parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Mapping Kolom Siswa")
        layout = QFormLayout(self)
        choices = [""] + columns
        self.name_combo = QComboBox()
        self.nis_combo = QComboBox()
        self.class_combo = QComboBox()
        for combo in (self.name_combo, self.nis_combo, self.class_combo):
            combo.addItems(choices)

        self._set_current(self.name_combo, guessed.get("name"))
        self._set_current(self.nis_combo, guessed.get("nis"))
        self._set_current(self.class_combo, guessed.get("class_name"))
        layout.addRow("Nama Siswa", self.name_combo)
        layout.addRow("NIS", self.nis_combo)
        layout.addRow("Kelas", self.class_combo)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _set_current(self, combo: QComboBox, value: str | None) -> None:
        if value:
            index = combo.findText(value)
            if index >= 0:
                combo.setCurrentIndex(index)

    def mapping(self) -> dict[str, str | None]:
        return {
            "name": self.name_combo.currentText() or None,
            "nis": self.nis_combo.currentText() or None,
            "class_name": self.class_combo.currentText() or None,
        }


class ImportPage(QWidget):
    def __init__(self, main_window) -> None:
        super().__init__()
        self.main_window = main_window

        layout = QVBoxLayout(self)
        title = QLabel("Import Data")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        row = QHBoxLayout()
        photo_panel = QFrame()
        photo_panel.setObjectName("panel")
        photo_layout = QVBoxLayout(photo_panel)
        photo_layout.addWidget(QLabel("Import Foto"))
        self.import_photo_button = QPushButton("Pilih Folder Foto")
        self.import_photo_button.clicked.connect(self.import_photos)
        photo_layout.addWidget(self.import_photo_button)
        self.photo_status = QLabel("Belum ada import.")
        photo_layout.addWidget(self.photo_status)

        student_panel = QFrame()
        student_panel.setObjectName("panel")
        student_layout = QVBoxLayout(student_panel)
        student_layout.addWidget(QLabel("Import Daftar Nama"))
        self.import_student_button = QPushButton("Pilih Excel/CSV")
        self.import_student_button.clicked.connect(self.import_students)
        student_layout.addWidget(self.import_student_button)
        self.student_status = QLabel("Belum ada import.")
        student_layout.addWidget(self.student_status)

        row.addWidget(photo_panel)
        row.addWidget(student_panel)
        layout.addLayout(row)

        self.photo_table = QTableWidget(0, 4)
        self.photo_table.setHorizontalHeaderLabels(["ID", "File Asli", "Status", "Nama Siswa"])
        layout.addWidget(QLabel("Data Foto"))
        layout.addWidget(self.photo_table)

        self.student_table = QTableWidget(0, 4)
        self.student_table.setHorizontalHeaderLabels(["ID", "NIS", "Nama", "Kelas"])
        layout.addWidget(QLabel("Data Siswa"))
        layout.addWidget(self.student_table)

    def require_project(self) -> bool:
        if not self.main_window.ensure_project():
            return False
        return True

    def import_photos(self) -> None:
        if not self.require_project():
            return
        folder = QFileDialog.getExistingDirectory(self, "Pilih Folder Foto")
        if not folder:
            return
        importer = PhotoImporter(self.main_window.context, self.main_window.db)
        imported, errors = importer.import_folder(Path(folder))
        self.photo_status.setText(f"Berhasil import {imported} foto. Gagal: {len(errors)}")
        if errors:
            QMessageBox.warning(self, "Sebagian foto gagal", "\n".join(errors[:10]))
        self.main_window.refresh_all()

    def import_students(self) -> None:
        if not self.require_project():
            return
        path, _ = QFileDialog.getOpenFileName(self, "Pilih Daftar Siswa", filter="Data siswa (*.xlsx *.xls *.csv)")
        if not path:
            return
        try:
            df = StudentImporter.read_table(Path(path))
            columns = [str(column) for column in df.columns]
            guessed = StudentImporter.guess_mapping(columns)
            dialog = ColumnMappingDialog(columns, guessed, self)
            if dialog.exec() != QDialog.Accepted:
                return
            rows = StudentImporter.rows_from_mapping(df, dialog.mapping())
            inserted = self.main_window.db.insert_students(rows)
            self.student_status.setText(f"Berhasil import {inserted} siswa.")
            self.main_window.refresh_all()
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Import siswa gagal", str(exc))

    def refresh(self) -> None:
        db = self.main_window.db
        if not db:
            self.photo_table.setRowCount(0)
            self.student_table.setRowCount(0)
            return

        photos = db.list_photos()[:100]
        self.photo_table.setRowCount(len(photos))
        for row_index, photo in enumerate(photos):
            values = [
                photo["id"],
                Path(photo["original_path"]).name,
                photo["processing_status"],
                photo["student_name"] or "",
            ]
            for col, value in enumerate(values):
                self.photo_table.setItem(row_index, col, QTableWidgetItem(str(value)))

        students = db.list_students(limit=100)
        self.student_table.setRowCount(len(students))
        for row_index, student in enumerate(students):
            values = [student["id"], student["nis"] or "", student["name"], student["class_name"] or ""]
            for col, value in enumerate(values):
                self.student_table.setItem(row_index, col, QTableWidgetItem(str(value)))

