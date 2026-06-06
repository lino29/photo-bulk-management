from __future__ import annotations

from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class DashboardPage(QWidget):
    def __init__(self, main_window) -> None:
        super().__init__()
        self.main_window = main_window
        self.stats: dict[str, QLabel] = {}

        layout = QVBoxLayout(self)
        title = QLabel("Dashboard")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        actions = QFrame()
        actions.setObjectName("panel")
        action_layout = QGridLayout(actions)
        action_layout.setContentsMargins(14, 14, 14, 14)
        action_layout.setHorizontalSpacing(12)
        action_layout.setVerticalSpacing(10)
        action_title = QLabel("Project")
        action_title.setObjectName("sectionLabel")
        action_hint = QLabel("Buat project baru atau buka project lama untuk mulai mengelola foto.")
        action_hint.setObjectName("mutedLabel")
        self.create_button = QPushButton("Buat Project Baru")
        self.open_button = QPushButton("Buka Project")
        self.create_button.setObjectName("primaryButton")
        self.create_button.clicked.connect(self.main_window.create_project)
        self.open_button.clicked.connect(self.main_window.open_project)
        action_layout.addWidget(action_title, 0, 0, 1, 2)
        action_layout.addWidget(action_hint, 1, 0, 1, 2)
        action_layout.addWidget(self.create_button, 2, 0)
        action_layout.addWidget(self.open_button, 2, 1)
        active_label = QLabel("Project aktif:")
        active_label.setObjectName("mutedLabel")
        action_layout.addWidget(active_label, 3, 0)
        self.project_label = QLabel("-")
        self.project_label.setWordWrap(True)
        action_layout.addWidget(self.project_label, 3, 1)
        layout.addWidget(actions)

        grid = QGridLayout()
        labels = [
            ("total_photos", "Total foto"),
            ("total_students", "Total siswa"),
            ("processed", "Foto sudah diproses"),
            ("unprocessed", "Foto belum diproses"),
            ("assigned", "Foto sudah diberi nama"),
            ("unassigned", "Foto belum diberi nama"),
            ("review", "Foto perlu review"),
            ("failed", "Foto gagal proses"),
        ]
        for index, (key, label) in enumerate(labels):
            panel = QFrame()
            panel.setObjectName("panel")
            panel_layout = QVBoxLayout(panel)
            panel_layout.setContentsMargins(12, 12, 12, 12)
            panel_layout.setSpacing(6)
            value_label = QLabel("0")
            value_label.setObjectName("statValue")
            label_widget = QLabel(label)
            label_widget.setObjectName("statLabel")
            panel_layout.addWidget(value_label)
            panel_layout.addWidget(label_widget)
            self.stats[key] = value_label
            grid.addWidget(panel, index // 4, index % 4)
        layout.addLayout(grid)
        layout.addStretch()

    def refresh(self) -> None:
        context = self.main_window.context
        self.project_label.setText(str(context.root) if context else "-")
        counts = self.main_window.db.dashboard_counts() if self.main_window.db else {}
        for key, label in self.stats.items():
            label.setText(str(counts.get(key, 0)))
