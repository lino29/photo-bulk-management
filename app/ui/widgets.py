from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QLabel


class ImagePreview(QLabel):
    def __init__(self, text: str = "Belum ada foto") -> None:
        super().__init__(text)
        self._path: Path | None = None
        self.setAlignment(Qt.AlignCenter)
        self.setMinimumSize(320, 420)
        self.setStyleSheet("background: #FFFFFF; border: 1px solid #D9DEE7; border-radius: 6px; color: #6B7280;")

    def set_image(self, path: str | Path | None) -> None:
        self._path = Path(path) if path else None
        self._refresh()

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._refresh()

    def _refresh(self) -> None:
        if not self._path or not self._path.exists():
            self.setPixmap(QPixmap())
            self.setText("Belum ada foto")
            return
        pixmap = QPixmap(str(self._path))
        if pixmap.isNull():
            self.setPixmap(QPixmap())
            self.setText("Foto tidak bisa ditampilkan")
            return
        self.setText("")
        self.setPixmap(pixmap.scaled(self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))

