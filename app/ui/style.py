APP_STYLESHEET = """
QMainWindow {
    background: #F3F6FA;
}
QWidget {
    font-family: "Segoe UI", "Arial", sans-serif;
    font-size: 13px;
    color: #1F2937;
    background: transparent;
}
QWidget#appRoot {
    background: #F3F6FA;
}
QDialog,
QMessageBox,
QFileDialog,
QInputDialog {
    background: #F3F6FA;
    color: #1F2937;
}
QDialog QLabel,
QMessageBox QLabel,
QFileDialog QLabel,
QInputDialog QLabel {
    color: #1F2937;
}
QStackedWidget#contentStack {
    background: #F3F6FA;
    border: 0;
}
QLabel {
    color: #1F2937;
}
QStatusBar {
    color: #374151;
    background: #FFFFFF;
    border-top: 1px solid #D7DEE8;
}
QListWidget#sideNav {
    background: #FFFFFF;
    border: 1px solid #D7DEE8;
    border-radius: 6px;
    padding: 6px;
    outline: 0;
}
QListWidget#sideNav::item {
    min-height: 34px;
    padding: 7px 10px;
    margin: 2px 0;
    border-radius: 4px;
    color: #374151;
}
QListWidget#sideNav::item:hover {
    background: #EEF4FF;
    color: #174EA6;
}
QListWidget#sideNav::item:selected {
    background: #1F6FEB;
    color: #FFFFFF;
    font-weight: 600;
}
QPushButton {
    padding: 8px 13px;
    border-radius: 4px;
    border: 1px solid #C9CED6;
    background: #FFFFFF;
    color: #1F2937;
    font-weight: 500;
}
QPushButton:hover {
    background: #F0F3F7;
}
QPushButton:pressed {
    background: #E3E8EF;
}
QPushButton:disabled {
    background: #EEF1F5;
    border-color: #D7DEE8;
    color: #8A95A3;
}
QPushButton#primaryButton {
    background: #1F6FEB;
    border-color: #1F6FEB;
    color: white;
}
QLineEdit, QComboBox, QSpinBox {
    padding: 6px 8px;
    border: 1px solid #C9CED6;
    border-radius: 4px;
    background: #FFFFFF;
    color: #111827;
    selection-background-color: #1F6FEB;
    selection-color: #FFFFFF;
}
QLineEdit:disabled, QComboBox:disabled, QSpinBox:disabled {
    background: #EEF1F5;
    color: #6B7280;
}
QComboBox QAbstractItemView {
    background: #FFFFFF;
    color: #111827;
    selection-background-color: #1F6FEB;
    selection-color: #FFFFFF;
}
QTableWidget, QListWidget {
    background: #FFFFFF;
    border: 1px solid #D9DEE7;
    border-radius: 4px;
    color: #1F2937;
    gridline-color: #E5E7EB;
    selection-background-color: #DCEBFF;
    selection-color: #111827;
}
QHeaderView::section {
    background: #F3F6FA;
    color: #374151;
    padding: 7px 8px;
    border: 0;
    border-bottom: 1px solid #D9DEE7;
    font-weight: 600;
}
QTextEdit {
    background: #FFFFFF;
    color: #111827;
    border: 1px solid #D9DEE7;
    border-radius: 4px;
}
QCheckBox {
    color: #1F2937;
    spacing: 8px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
}
QSlider::groove:horizontal {
    background: #D7DEE8;
    height: 6px;
    border-radius: 3px;
}
QSlider::sub-page:horizontal {
    background: #1F6FEB;
    height: 6px;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #FFFFFF;
    border: 1px solid #4B5563;
    width: 16px;
    height: 16px;
    margin: -6px 0;
    border-radius: 8px;
}
QLabel#pageTitle {
    font-size: 22px;
    font-weight: 700;
    color: #111827;
    padding: 3px 0 8px 0;
}
QLabel#statValue {
    font-size: 28px;
    font-weight: 700;
    color: #111827;
}
QLabel#statLabel {
    color: #5F6B7A;
    font-weight: 500;
}
QLabel#sectionLabel {
    color: #111827;
    font-size: 15px;
    font-weight: 700;
}
QLabel#mutedLabel {
    color: #5F6B7A;
}
QFrame#panel {
    background: #FFFFFF;
    border: 1px solid #D9DEE7;
    border-radius: 6px;
}
QProgressBar {
    background: #FFFFFF;
    border: 1px solid #D9DEE7;
    border-radius: 4px;
    color: #111827;
    text-align: center;
    min-height: 22px;
}
QProgressBar::chunk {
    background: #1F6FEB;
    border-radius: 3px;
}
"""
