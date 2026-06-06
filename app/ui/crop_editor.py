from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLabel, QMessageBox, QPushButton, QSlider, QSpinBox, QVBoxLayout

from app.core.constants import CROP_FRAMING_PRESETS, PHOTO_PRESETS, resolve_photo_size
from app.core.auto_cropper import AutoCropper
from app.core.face_detector import FaceDetector
from app.ui.widgets import ImagePreview


class CropEditorDialog(QDialog):
    def __init__(self, main_window, photo_id: int, parent=None) -> None:
        super().__init__(parent)
        self.main_window = main_window
        self.photo_id = photo_id
        self.setWindowTitle("Edit Crop Manual")
        self.resize(720, 760)

        self.photo = self.main_window.db.get_photo(photo_id)
        layout = QVBoxLayout(self)
        self.preview = ImagePreview()
        layout.addWidget(self.preview)

        form = QFormLayout()
        self.preset_combo = QComboBox()
        for key, preset in PHOTO_PRESETS.items():
            self.preset_combo.addItem(preset.label, key)
        self.preset_combo.currentIndexChanged.connect(self.update_custom_controls)
        form.addRow("Preset crop", self.preset_combo)

        self.framing_combo = QComboBox()
        for key, preset in CROP_FRAMING_PRESETS.items():
            self.framing_combo.addItem(preset.label, key)
        form.addRow("Komposisi auto crop", self.framing_combo)

        self.custom_width = QSpinBox()
        self.custom_width.setRange(100, 6000)
        self.custom_width.setValue(900)
        form.addRow("Custom width", self.custom_width)

        self.custom_height = QSpinBox()
        self.custom_height.setRange(100, 6000)
        self.custom_height.setValue(1200)
        form.addRow("Custom height", self.custom_height)

        self.x_slider = self._slider(0, 100, 50)
        self.top_slider = self._slider(0, 100, 20)
        self.zoom_slider = self._slider(100, 300, 140)
        form.addRow("Posisi horizontal", self.x_slider)
        form.addRow("Posisi atas", self.top_slider)
        form.addRow("Zoom", self.zoom_slider)
        layout.addLayout(form)
        layout.addWidget(QLabel("Gunakan slider untuk menyesuaikan crop, lalu simpan."))

        self.auto_crop_button = QPushButton("Reset Auto Crop")
        self.auto_crop_button.clicked.connect(self.reset_auto_crop)
        layout.addWidget(self.auto_crop_button)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.save_crop)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.load_settings()
        self.preview.set_image(self._source_path())

    def _slider(self, minimum: int, maximum: int, value: int) -> QSlider:
        slider = QSlider(Qt.Horizontal)
        slider.setMinimum(minimum)
        slider.setMaximum(maximum)
        slider.setValue(value)
        return slider

    def _source_path(self) -> str | None:
        if not self.photo:
            return None
        return self.photo["bg_removed_path"] or self.photo["original_path"]

    def load_settings(self) -> None:
        settings = self.main_window.db.get_settings()
        index = self.preset_combo.findData(settings.get("photo_preset", "3x4"))
        if index >= 0:
            self.preset_combo.setCurrentIndex(index)
        index = self.framing_combo.findData(settings.get("crop_framing", "bust"))
        if index >= 0:
            self.framing_combo.setCurrentIndex(index)
        self.custom_width.setValue(int(settings.get("custom_photo_width", "900")))
        self.custom_height.setValue(int(settings.get("custom_photo_height", "1200")))
        self.update_custom_controls()

    def selected_preset(self) -> tuple[str, tuple[int, int]]:
        preset_key = self.preset_combo.currentData()
        output_size = resolve_photo_size(preset_key, self.custom_width.value(), self.custom_height.value())
        return preset_key, output_size

    def update_custom_controls(self) -> None:
        enabled = self.preset_combo.currentData() == "custom"
        self.custom_width.setEnabled(enabled)
        self.custom_height.setEnabled(enabled)

    def reset_auto_crop(self) -> None:
        if not self.photo:
            return
        try:
            source = Path(self._source_path())
            original = Path(self.photo["original_path"])
            output = self.main_window.context.cropped_dir / f"{original.stem}_auto.png"
            preview = self.main_window.context.preview_dir / f"{original.stem}_auto.jpg"
            detector = FaceDetector()
            try:
                faces = detector.detect(original)
            finally:
                detector.close()
            face = faces[0] if len(faces) == 1 else None
            preset_key, output_size = self.selected_preset()
            crop_result = AutoCropper().crop(
                source,
                output,
                preview,
                face,
                preset_key=preset_key,
                output_size=output_size,
                framing_key=self.framing_combo.currentData(),
            )
            self.main_window.db.update_photo_processing(
                self.photo_id,
                cropped_path=str(output),
                preview_path=str(preview),
                face_detected=len(faces) == 1,
                status="Selesai Diproses" if len(faces) == 1 and crop_result.aligned else "Perlu Review",
                review_status="Normal" if len(faces) == 1 and crop_result.aligned else "Perlu Review",
            )
            self.preview.set_image(preview)
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Auto crop gagal", str(exc))

    def save_crop(self) -> None:
        if not self.photo:
            return
        try:
            source = Path(self._source_path())
            original = Path(self.photo["original_path"])
            output = self.main_window.context.cropped_dir / f"{original.stem}_manual.png"
            preview = self.main_window.context.preview_dir / f"{original.stem}_manual.jpg"
            preset_key, output_size = self.selected_preset()
            AutoCropper().manual_crop(
                source,
                output,
                preview,
                center_x_ratio=self.x_slider.value() / 100,
                top_ratio=self.top_slider.value() / 100,
                zoom=self.zoom_slider.value() / 100,
                preset_key=preset_key,
                output_size=output_size,
            )
            self.main_window.db.update_photo_processing(
                self.photo_id,
                cropped_path=str(output),
                preview_path=str(preview),
                status="Selesai Diproses",
                review_status="Normal",
            )
            self.accept()
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Simpan crop gagal", str(exc))
