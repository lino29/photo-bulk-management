from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFormLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from app.core.constants import BACKGROUND_COLORS, PHOTO_PRESETS
from app.core.constants import resolve_photo_size
from app.core.image_exporter import ImageExporter
from app.core.report_exporter import ReportExporter


class ExportPage(QWidget):
    def __init__(self, main_window) -> None:
        super().__init__()
        self.main_window = main_window
        self.output_dir: Path | None = None

        layout = QVBoxLayout(self)
        title = QLabel("Export")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        form = QFormLayout()
        self.output_label = QLabel("-")
        choose_output = QPushButton("Pilih Folder Output")
        choose_output.clicked.connect(self.choose_output)
        form.addRow("Folder output", choose_output)
        form.addRow("", self.output_label)

        self.format_combo = QComboBox()
        self.format_combo.addItems(["JPG", "PNG"])
        form.addRow("Format file", self.format_combo)

        self.preset_combo = QComboBox()
        for key, preset in PHOTO_PRESETS.items():
            self.preset_combo.addItem(preset.label, key)
        self.preset_combo.currentIndexChanged.connect(self.update_custom_controls)
        form.addRow("Ukuran", self.preset_combo)

        self.custom_width = QSpinBox()
        self.custom_width.setRange(100, 6000)
        self.custom_width.setValue(900)
        form.addRow("Custom width", self.custom_width)

        self.custom_height = QSpinBox()
        self.custom_height.setRange(100, 6000)
        self.custom_height.setValue(1200)
        form.addRow("Custom height", self.custom_height)

        self.bg_combo = QComboBox()
        self.bg_combo.addItems(BACKGROUND_COLORS.keys())
        form.addRow("Background", self.bg_combo)

        self.custom_bg = QLineEdit("#FFFFFF")
        form.addRow("Custom warna", self.custom_bg)

        self.filename_format = QComboBox()
        self.filename_format.addItems([
            "{nama_siswa}",
            "{kelas}_{nama_siswa}",
            "{nis}_{nama_siswa}",
            "{kelas}_{nis}_{nama_siswa}",
        ])
        form.addRow("Format nama file", self.filename_format)

        self.jpg_quality = QSpinBox()
        self.jpg_quality.setRange(50, 100)
        self.jpg_quality.setValue(92)
        form.addRow("Kualitas JPG", self.jpg_quality)
        layout.addLayout(form)

        self.export_button = QPushButton("Export Foto Final")
        self.export_button.setObjectName("primaryButton")
        self.export_button.clicked.connect(self.export_images)
        layout.addWidget(self.export_button)

        self.report_button = QPushButton("Export Laporan Excel")
        self.report_button.clicked.connect(self.export_report)
        layout.addWidget(self.report_button)
        layout.addStretch()

    def choose_output(self) -> None:
        if not self.main_window.ensure_project():
            return
        folder = QFileDialog.getExistingDirectory(self, "Pilih Folder Output", str(self.main_window.context.output_dir))
        if folder:
            self.output_dir = Path(folder)
            self.output_label.setText(str(self.output_dir))

    def refresh(self) -> None:
        if self.main_window.context and not self.output_dir:
            self.output_dir = self.main_window.context.output_dir
            self.output_label.setText(str(self.output_dir))
        if self.main_window.db:
            settings = self.main_window.db.get_settings()
            self.jpg_quality.setValue(int(settings.get("jpg_quality", "92")))
            index = self.preset_combo.findData(settings.get("photo_preset", "3x4"))
            if index >= 0:
                self.preset_combo.setCurrentIndex(index)
            self.custom_width.setValue(int(settings.get("custom_photo_width", "900")))
            self.custom_height.setValue(int(settings.get("custom_photo_height", "1200")))
            index = self.filename_format.findText(settings.get("filename_format", "{kelas}_{nis}_{nama_siswa}"))
            if index >= 0:
                self.filename_format.setCurrentIndex(index)
            self.update_custom_controls()

    def export_images(self) -> None:
        if not self.main_window.ensure_project():
            return
        output_dir = self.output_dir or self.main_window.context.output_dir
        try:
            exporter = ImageExporter(self.main_window.db)
            preset_key = self.preset_combo.currentData()
            output_size = resolve_photo_size(preset_key, self.custom_width.value(), self.custom_height.value())
            count, errors = exporter.export_assigned(
                output_dir,
                file_format=self.format_combo.currentText(),
                preset_key=preset_key,
                background_name=self.bg_combo.currentText(),
                custom_background=self.custom_bg.text(),
                filename_format=self.filename_format.currentText(),
                jpg_quality=self.jpg_quality.value(),
                output_size=output_size,
            )
            self.main_window.refresh_all()
            message = f"Berhasil export {count} foto ke {output_dir}."
            if errors:
                message += f"\nGagal: {len(errors)}"
            QMessageBox.information(self, "Export selesai", message)
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Export gagal", str(exc))

    def export_report(self) -> None:
        if not self.main_window.ensure_project():
            return
        default = self.main_window.context.output_dir / "laporan_export.xlsx"
        path, _ = QFileDialog.getSaveFileName(self, "Simpan Laporan", str(default), filter="Excel (*.xlsx)")
        if not path:
            return
        try:
            ReportExporter(self.main_window.db).export_excel(Path(path))
            QMessageBox.information(self, "Laporan selesai", f"Laporan disimpan ke {path}.")
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Export laporan gagal", str(exc))

    def update_custom_controls(self) -> None:
        enabled = self.preset_combo.currentData() == "custom"
        self.custom_width.setEnabled(enabled)
        self.custom_height.setEnabled(enabled)
