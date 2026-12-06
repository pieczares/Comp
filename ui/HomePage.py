from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ui.AppLogo import create_full_logo_pixmap


class Tile(QFrame):
    def __init__(self, title: str, subtitle: str, on_click):
        super().__init__()

        self.setObjectName("Tile")
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(150)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(10)

        title_label = QLabel(title)
        title_label.setObjectName("TileTitle")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setWordWrap(True)

        subtitle_label = QLabel(subtitle)
        subtitle_label.setObjectName("TileSubtitle")
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setWordWrap(True)
        title_label.setWordWrap(True)

        layout.addWidget(title_label)
        layout.addWidget(subtitle_label)

        self.mousePressEvent = lambda event: on_click()


class HomePage(QWidget):
    def __init__(self, go_to):
        super().__init__()

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(48, 32, 48, 48)
        root_layout.setSpacing(12)

        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignCenter)
        logo_label.setPixmap(create_full_logo_pixmap(400, 120))

        header = QLabel("Witaj w sklepie")
        header.setObjectName("HeroTitle")
        header.setAlignment(Qt.AlignCenter)

        hero_subtitle = QLabel("Porównuj ceny hurtowni, zapisuj ulubione i ustawiaj alarmy cenowe")
        hero_subtitle.setObjectName("HeroSubtitle")
        hero_subtitle.setAlignment(Qt.AlignCenter)

        tiles_layout = QGridLayout()
        tiles_layout.setSpacing(20)
        tiles_layout.setContentsMargins(0, 24, 0, 0)
        for column in range(4):
            tiles_layout.setColumnStretch(column, 1)

        tiles_layout.addWidget(
            Tile("Przeglądaj ofertę", "Zobacz dostępne produkty", lambda: go_to("offers")),
            0, 0,
        )
        tiles_layout.addWidget(
            Tile("Koszyk", "Sprawdź wybrane produkty", lambda: go_to("cart")),
            0, 1,
        )
        tiles_layout.addWidget(
            Tile("Ulubione", "Twoje zapisane produkty", lambda: go_to("favorites")),
            0, 2,
        )
        tiles_layout.addWidget(
            Tile("Alarmy cenowe", "Zarządzaj alarmami", lambda: go_to("alarms")),
            0, 3,
        )

        root_layout.addStretch(1)
        root_layout.addWidget(logo_label)
        root_layout.addWidget(header)
        root_layout.addWidget(hero_subtitle)
        root_layout.addLayout(tiles_layout)
        root_layout.addStretch(2)
