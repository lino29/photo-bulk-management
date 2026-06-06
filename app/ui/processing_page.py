from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QFormLayout, QLabel, QMessageBox, QProgressBar, QPushButton, QSpinBox, QTextEdit, QVBoxLayout, QWidget

from app.core.constants import CROP_FRAMING_PRESETS, PHOTO_PRESETS, resolve_photo_size
from app.workers.batch_worker import BatchWorker


class ProcessingPage(QWidget):
    def __init__(self, main_window) -> None:
        super().__init__()
        self.main_window = main_window
        self.worker: BatchWorker | None = None

        layout = QVBoxLayout(self)
        title = QLabel("Batch Processing")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        self.progress = QProgressBar()
        layout.addWidget(self.progress)
        self.status_label = QLabel("Siap memproses foto.")
        layout.addWidget(self.status_label)

        preset_form = QFormLayout()
        self.preset_combo = QComboBox()
        for key, preset in PHOTO_PRESETS.items():
            self.preset_combo.addItem(preset.label, key)
        self.preset_combo.currentIndexChanged.connect(self.update_custom_controls)
        preset_form.addRow("Preset automatic crop", self.preset_combo)

        self.framing_combo = QComboBox()
        for key, preset in CROP_FRAMING_PRESETS.items():
            self.framing_combo.addItem(preset.label, key)
        preset_form.addRow("Komposisi crop", self.framing_combo)

        self.custom_width = QSpinBox()
        self.custom_width.setRange(100, 6000)
        self.custom_width.setValue(900)
        preset_form.addRow("Custom width", self.custom_width)

        self.custom_height = QSpinBox()
        self.custom_height.setRange(100, 6000)
        self.custom_height.setValue(1200)
        preset_form.addRow("Custom height", self.custom_height)
        layout.addLayout(preset_form)

        self.start_button = QPushButton("Mulai Proses")
        self.start_button.setObjectName("primaryButton")
        self.start_button.clicked.connect(lambda: self.start_processing(False))
        layout.addWidget(self.start_button)

        self.retry_button = QPushButton("Proses Ulang Foto Gagal/Review")
        self.retry_button.clicked.connect(lambda: self.start_processing(True))
        layout.addWidget(self.retry_button)

        self.reprocess_all_button = QPushButton("Proses Ulang Semua Foto")
        self.reprocess_all_button.clicked.connect(lambda: self.start_processing(True, include_done=True))
        layout.addWidget(self.reprocess_all_button)

        self.stop_button = QPushButton("Stop")
        self.stop_button.clicked.connect(self.stop_processing)
        self.stop_button.setEnabled(False)
        layout.addWidget(self.stop_button)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)

    def start_processing(self, include_failed: bool, include_done: bool = False) -> None:
        if not self.main_window.ensure_project():
            return
        if self.worker and self.worker.isRunning():
            return
        preset_key = self.preset_combo.currentData()
        framing_key = self.framing_combo.currentData()
        self.main_window.db.set_setting("photo_preset", preset_key)
        self.main_window.db.set_setting("crop_framing", framing_key)
        self.main_window.db.set_setting("custom_photo_width", str(self.custom_width.value()))
        self.main_window.db.set_setting("custom_photo_height", str(self.custom_height.value()))
        output_size = resolve_photo_size(preset_key, self.custom_width.value(), self.custom_height.value())
        self.worker = BatchWorker(
            self.main_window.context,
            preset_key,
            output_size,
            framing_key,
            include_failed=include_failed,
            include_done=include_done,
        )
        self.worker.progress_changed.connect(self.on_progress)
        self.worker.item_changed.connect(self.on_item_changed)
        self.worker.finished_with_summary.connect(self.on_finished)
        self.progress.setValue(0)
        self.log.clear()
        self.start_button.setEnabled(False)
        self.retry_button.setEnabled(False)
        self.reprocess_all_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.worker.start()

    def stop_processing(self) -> None:
        if self.worker:
            self.worker.stop()
            self.status_label.setText("Menghentikan proses setelah foto saat ini selesai...")

    def on_progress(self, current: int, total: int, filename: str) -> None:
        self.progress.setMaximum(total or 1)
        self.progress.setValue(current)
        self.status_label.setText(f"{current}/{total} - {filename}")

    def on_item_changed(self, photo_id: int, status: str) -> None:
        self.log.append(f"Foto ID {photo_id}: {status}")

    def on_finished(self, done: int, failed: int) -> None:
        self.start_button.setEnabled(True)
        self.retry_button.setEnabled(True)
        self.reprocess_all_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.status_label.setText(f"Selesai. Berhasil: {done}, gagal: {failed}")
        self.main_window.refresh_all()
        if failed:
            QMessageBox.warning(self, "Sebagian foto gagal", f"{failed} foto gagal diproses. Lihat logs/processing.log.")

    def refresh(self) -> None:
        if not self.main_window.db:
            return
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

    def update_custom_controls(self) -> None:
        enabled = self.preset_combo.currentData() == "custom"
        self.custom_width.setEnabled(enabled)
        self.custom_height.setEnabled(enabled)
