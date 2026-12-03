from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QWidget


class PageHeader(QWidget):
    """Wspólny nagłówek stron: przycisk powrotu, tytuł i miejsce na akcje po prawej."""

    def __init__(self, title: str, go_to, target: str = "home", back_text: str = "←  Wróć"):
        super().__init__()
        self.setObjectName("PageHeader")

        self.back_button = QPushButton(back_text)
        self.back_button.setObjectName("BackButton")
        self.back_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.back_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.back_button.clicked.connect(lambda: go_to(target))

        self.title = QLabel(title)
        self.title.setObjectName("PageTitle")
        self.title.setWordWrap(True)

        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(16)
        self._layout.addWidget(self.back_button)
        self._layout.addWidget(self.title, 1)

    def set_title(self, text: str):
        self.title.setText(text)

    def add_right(self, widget: QWidget):
        self._layout.addWidget(widget, 0, Qt.AlignmentFlag.AlignVCenter)
