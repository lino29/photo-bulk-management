import sys

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

from app import __app_name__
from app.ui.main_window import MainWindow
from app.ui.style import APP_STYLESHEET


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(__app_name__)
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 9))
    app.setStyleSheet(APP_STYLESHEET)

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
