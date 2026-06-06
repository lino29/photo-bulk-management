from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.ui.crop_editor import CropEditorDialog
from app.ui.widgets import ImagePreview


class ReviewPage(QWidget):
    def __init__(self, main_window) -> None:
        super().__init__()
        self.main_window = main_window
        self.photos = []
        self.index = 0
        self.selected_student_id: int | None = None
        self._original_dialog: QWidget | None = None

        layout = QVBoxLayout(self)
        title = QLabel("Review & Penamaan")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        self.filter_combo = QComboBox()
        self.filter_combo.addItems([
            "Semua foto",
            "Belum diproses",
            "Selesai diproses",
            "Belum diberi nama",
            "Sudah diberi nama",
            "Perlu review",
            "Gagal",
        ])
        self.filter_combo.currentTextChanged.connect(self.refresh)
        layout.addWidget(self.filter_combo)

        content = QHBoxLayout()
        left = QVBoxLayout()
        self.preview = ImagePreview()
        left.addWidget(self.preview)
        self.photo_info = QLabel("-")
        left.addWidget(self.photo_info)
        nav = QHBoxLayout()
        self.prev_button = QPushButton("Sebelumnya")
        self.next_button = QPushButton("Berikutnya")
        self.original_button = QPushButton("Lihat Foto Asli")
        self.crop_button = QPushButton("Edit Crop")
        self.prev_button.clicked.connect(self.previous_photo)
        self.next_button.clicked.connect(self.next_photo)
        self.original_button.clicked.connect(self.show_original)
        self.crop_button.clicked.connect(self.edit_crop)
        for button in (self.prev_button, self.next_button, self.original_button, self.crop_button):
            nav.addWidget(button)
        left.addLayout(nav)

        right = QVBoxLayout()
        right.addWidget(QLabel("Search Nama"))
        self.search = QLineEdit()
        self.search.setPlaceholderText("Ketik nama, NIS, atau kelas")
        self.search.textChanged.connect(self.refresh_students)
        right.addWidget(self.search)

        self.hide_assigned_check = QCheckBox("Sembunyikan nama yang sudah tersimpan")
        self.hide_assigned_check.setChecked(True)
        self.hide_assigned_check.stateChanged.connect(self.refresh_students)
        right.addWidget(self.hide_assigned_check)

        self.student_count_label = QLabel("0 nama tersedia")
        self.student_count_label.setObjectName("mutedLabel")
        right.addWidget(self.student_count_label)

        self.student_list = QListWidget()
        self.student_list.itemClicked.connect(self.select_student)
        right.addWidget(self.student_list)
        self.selected_label = QLabel("Nama terpilih: -")
        right.addWidget(self.selected_label)
        self.save_button = QPushButton("Simpan & Lanjut")
        self.save_button.setObjectName("primaryButton")
        self.skip_button = QPushButton("Lewati")
        self.review_button = QPushButton("Tandai Review")
        self.save_button.clicked.connect(self.save_and_next)
        self.skip_button.clicked.connect(self.next_photo)
        self.review_button.clicked.connect(self.mark_review)
        right.addWidget(self.save_button)
        right.addWidget(self.skip_button)
        right.addWidget(self.review_button)

        content.addLayout(left, 2)
        content.addLayout(right, 1)
        layout.addLayout(content)

        QShortcut(QKeySequence("Ctrl+F"), self, activated=self.search.setFocus)
        QShortcut(QKeySequence(Qt.Key_Right), self, activated=self.next_photo)
        QShortcut(QKeySequence(Qt.Key_Left), self, activated=self.previous_photo)
        QShortcut(QKeySequence(Qt.Key_R), self, activated=self.mark_review)
        QShortcut(QKeySequence(Qt.Key_Return), self, activated=self.save_and_next)

    def refresh(self) -> None:
        db = self.main_window.db
        self.photos = db.list_photos(self.filter_combo.currentText()) if db else []
        if self.index >= len(self.photos):
            self.index = max(0, len(self.photos) - 1)
        self.load_current_photo()
        self.refresh_students()

    def load_current_photo(self) -> None:
        self.selected_student_id = None
        if not self.photos:
            self.preview.set_image(None)
            self.photo_info.setText("Belum ada foto.")
            self.selected_label.setText("Nama terpilih: -")
            return
        photo = self.photos[self.index]
        image_path = photo["preview_path"] or photo["cropped_path"] or photo["original_path"]
        self.preview.set_image(image_path)
        assigned = photo["student_name"] or "Belum diberi nama"
        self.photo_info.setText(
            f"Foto {self.index + 1}/{len(self.photos)} | ID {photo['id']} | {Path(photo['original_path']).name} | {photo['processing_status']} | {assigned}"
        )
        if photo["assigned_student_id"]:
            self.selected_student_id = photo["assigned_student_id"]
            self.selected_label.setText(f"Nama terpilih: {assigned}")
        else:
            self.selected_label.setText("Nama terpilih: -")

    def refresh_students(self) -> None:
        self.student_list.clear()
        if not self.main_window.db:
            self.student_count_label.setText("0 nama tersedia")
            return
        only_unassigned = self.hide_assigned_check.isChecked()
        students = self.main_window.db.list_students(self.search.text(), only_unassigned=only_unassigned, limit=200)
        for student in students:
            suffix = " (sudah dipakai)" if student["is_assigned"] else ""
            item = QListWidgetItem(f"{student['name']} | {student['nis'] or '-'} | {student['class_name'] or '-'}{suffix}")
            item.setData(Qt.UserRole, student["id"])
            self.student_list.addItem(item)
        mode = "belum dipakai" if only_unassigned else "total"
        self.student_count_label.setText(f"{len(students)} nama {mode} ditampilkan")

    def select_student(self, item: QListWidgetItem) -> None:
        student_id = item.data(Qt.UserRole)
        student = self.main_window.db.get_student(student_id)
        self.selected_student_id = student_id
        self.selected_label.setText(f"Nama terpilih: {student['name']} | {student['nis'] or '-'} | {student['class_name'] or '-'}")

    def current_photo(self):
        if not self.photos:
            return None
        return self.main_window.db.get_photo(self.photos[self.index]["id"])

    def save_and_next(self) -> None:
        photo = self.current_photo()
        if not photo or not self.selected_student_id:
            return
        student = self.main_window.db.get_student(self.selected_student_id)
        if student["is_assigned"] and photo["assigned_student_id"] != self.selected_student_id:
            answer = QMessageBox.question(
                self,
                "Nama sudah dipakai",
                "Nama siswa ini sudah dipakai di foto lain. Tetap gunakan?",
            )
            if answer != QMessageBox.Yes:
                return
        self.main_window.db.assign_photo(photo["id"], self.selected_student_id)
        self.main_window.refresh_all()
        self.next_photo()

    def mark_review(self) -> None:
        photo = self.current_photo()
        if not photo:
            return
        self.main_window.db.mark_review(photo["id"])
        self.main_window.refresh_all()

    def previous_photo(self) -> None:
        if self.photos:
            self.index = max(0, self.index - 1)
            self.load_current_photo()

    def next_photo(self) -> None:
        if self.photos:
            self.index = min(len(self.photos) - 1, self.index + 1)
            self.load_current_photo()

    def show_original(self) -> None:
        photo = self.current_photo()
        if not photo:
            return
        dialog = QWidget(self, Qt.Window)
        dialog.setWindowTitle("Foto Asli")
        dialog.resize(800, 700)
        layout = QVBoxLayout(dialog)
        preview = ImagePreview()
        preview.set_image(photo["original_path"])
        layout.addWidget(preview)
        self._original_dialog = dialog
        dialog.show()
        dialog.activateWindow()

    def edit_crop(self) -> None:
        photo = self.current_photo()
        if not photo:
            return
        dialog = CropEditorDialog(self.main_window, photo["id"], self)
        if dialog.exec():
            self.main_window.refresh_all()
