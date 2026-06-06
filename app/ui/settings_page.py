from __future__ import annotations

from PySide6.QtWidgets import QCheckBox, QComboBox, QFormLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QSpinBox, QVBoxLayout, QWidget

from app.core.constants import BACKGROUND_COLORS, CROP_FRAMING_PRESETS, PHOTO_PRESETS


class SettingsPage(QWidget):
    def __init__(self, main_window) -> None:
        super().__init__()
        self.main_window = main_window
        layout = QVBoxLayout(self)
        title = QLabel("Settings")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        form = QFormLayout()
        self.preset_combo = QComboBox()
        for key, preset in PHOTO_PRESETS.items():
            self.preset_combo.addItem(preset.label, key)
        self.preset_combo.currentIndexChanged.connect(self.update_custom_controls)
        form.addRow("Preset ukuran default", self.preset_combo)

        self.framing_combo = QComboBox()
        for key, preset in CROP_FRAMING_PRESETS.items():
            self.framing_combo.addItem(preset.label, key)
        form.addRow("Komposisi crop default", self.framing_combo)

        self.custom_width = QSpinBox()
        self.custom_width.setRange(100, 6000)
        form.addRow("Custom width", self.custom_width)

        self.custom_height = QSpinBox()
        self.custom_height.setRange(100, 6000)
        form.addRow("Custom height", self.custom_height)

        self.bg_combo = QComboBox()
        self.bg_combo.addItems(BACKGROUND_COLORS.keys())
        form.addRow("Background default", self.bg_combo)

        self.custom_bg = QLineEdit("#FFFFFF")
        form.addRow("Custom warna", self.custom_bg)

        self.filename_format = QComboBox()
        self.filename_format.addItems([
            "{nama_siswa}",
            "{kelas}_{nama_siswa}",
            "{nis}_{nama_siswa}",
            "{kelas}_{nis}_{nama_siswa}",
        ])
        form.addRow("Format nama file default", self.filename_format)

        self.jpg_quality = QSpinBox()
        self.jpg_quality.setRange(50, 100)
        form.addRow("Kualitas JPG", self.jpg_quality)

        self.worker_count = QSpinBox()
        self.worker_count.setRange(1, 4)
        form.addRow("Jumlah worker proses batch", self.worker_count)

        self.save_preview = QCheckBox("Simpan preview ringan")
        form.addRow("Preview", self.save_preview)
        layout.addLayout(form)

        self.save_button = QPushButton("Simpan Settings")
        self.save_button.setObjectName("primaryButton")
        self.save_button.clicked.connect(self.save)
        layout.addWidget(self.save_button)
        layout.addStretch()

    def refresh(self) -> None:
        if not self.main_window.db:
            return
        settings = self.main_window.db.get_settings()
        self._set_combo_data(self.preset_combo, settings.get("photo_preset", "3x4"))
        self._set_combo_data(self.framing_combo, settings.get("crop_framing", "bust"))
        self.custom_width.setValue(int(settings.get("custom_photo_width", "900")))
        self.custom_height.setValue(int(settings.get("custom_photo_height", "1200")))
        self._set_combo_text(self.bg_combo, settings.get("background_color", "Putih"))
        self._set_combo_text(self.filename_format, settings.get("filename_format", "{kelas}_{nis}_{nama_siswa}"))
        self.custom_bg.setText(settings.get("custom_background_color", "#FFFFFF"))
        self.jpg_quality.setValue(int(settings.get("jpg_quality", "92")))
        self.worker_count.setValue(int(settings.get("worker_count", "1")))
        self.save_preview.setChecked(settings.get("save_preview", "1") == "1")
        self.update_custom_controls()

    def _set_combo_data(self, combo: QComboBox, value: str) -> None:
        index = combo.findData(value)
        if index >= 0:
            combo.setCurrentIndex(index)

    def _set_combo_text(self, combo: QComboBox, value: str) -> None:
        index = combo.findText(value)
        if index >= 0:
            combo.setCurrentIndex(index)

    def save(self) -> None:
        if not self.main_window.ensure_project():
            return
        db = self.main_window.db
        db.set_setting("photo_preset", self.preset_combo.currentData())
        db.set_setting("crop_framing", self.framing_combo.currentData())
        db.set_setting("custom_photo_width", str(self.custom_width.value()))
        db.set_setting("custom_photo_height", str(self.custom_height.value()))
        db.set_setting("background_color", self.bg_combo.currentText())
        db.set_setting("custom_background_color", self.custom_bg.text())
        db.set_setting("filename_format", self.filename_format.currentText())
        db.set_setting("jpg_quality", str(self.jpg_quality.value()))
        db.set_setting("worker_count", str(self.worker_count.value()))
        db.set_setting("save_preview", "1" if self.save_preview.isChecked() else "0")
        QMessageBox.information(self, "Settings tersimpan", "Pengaturan project sudah disimpan.")

    def update_custom_controls(self) -> None:
        enabled = self.preset_combo.currentData() == "custom"
        self.custom_width.setEnabled(enabled)
        self.custom_height.setEnabled(enabled)
