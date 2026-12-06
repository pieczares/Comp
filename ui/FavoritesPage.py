from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame, QLabel, QScrollArea, QVBoxLayout, QWidget, QHBoxLayout,
)

from loaders.OffersLoader import OffersLoader
from models.Alarmy import Alarmy
from models.Koszyk import Koszyk
from models.Produkt import Produkt
from models.Ulubione import Ulubione
from ui.AlarmButton import AlarmButton
from ui.OffersTable import OffersTable
from ui.PageHeader import PageHeader
from ui.FavoriteButton import FavoriteButton


class FavoritesPage(QWidget):
    alarm_changed = Signal(object)

    def __init__(self, go_to, koszyk: Koszyk, ulubione: Ulubione, alarmy: Alarmy):
        super().__init__()
        self.koszyk = koszyk
        self.ulubione = ulubione
        self.alarmy = alarmy

        self._token = 0
        self._loader: OffersLoader | None = None
        # EAN -> lista (layout na oferty, produkt); uzupełniane, gdy przyjdą oferty.
        self._holders: dict[str, list[tuple[QVBoxLayout, Produkt]]] = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 24)
        layout.setSpacing(16)

        header = PageHeader("Ulubione", go_to)

        self.empty_label = QLabel("Nie masz jeszcze ulubionych produktów.")
        self.empty_label.setObjectName("EmptyLabel")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        container = QWidget()
        self.items_layout = QVBoxLayout(container)
        self.items_layout.setContentsMargins(0, 0, 0, 0)
        self.items_layout.setSpacing(16)

        self.scroll = QScrollArea()
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setWidgetResizable(True)
        self.scroll.setWidget(container)
        self.items_layout.setContentsMargins(0, 0, 8, 0)

        layout.addWidget(header)
        layout.addWidget(self.empty_label)
        layout.addWidget(self.scroll)

    def showEvent(self, event):
        super().showEvent(event)
        self.update_favorites()

    def update_favorites(self):
        self._token += 1
        if self._loader is not None:
            self._loader.anuluj()
            self._loader = None
        self._holders.clear()

        while self.items_layout.count():
            item = self.items_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.deleteLater()

        produkty = list(self.ulubione.produkty)
        self.empty_label.setVisible(not produkty)
        self.scroll.setVisible(bool(produkty))

        for produkt in produkty:
            self.items_layout.addWidget(self._create_item(produkt))
        self.items_layout.addStretch()

        if produkty:
            loader = OffersLoader(self._token, [produkt.EAN for produkt in produkty])
            loader.item.connect(self._on_offers)
            self._loader = loader
            loader.start()

    def _on_offers(self, token: int, ean: str, oferty, blad):
        if token != self._token:
            return
        for holder, produkt in self._holders.get(ean, []):
            if oferty is None:
                produkt.set_offers_error(blad or "Nieznany błąd.")
                self._render_offers(holder, produkt, f"Nie udało się pobrać ofert: {blad}")
            else:
                produkt.set_offers(oferty)
                self._render_offers(holder, produkt)
        if oferty is not None:
            alarm = self.alarmy.znajdz(ean)
            if alarm is not None:
                alarm.produkt.set_offers(oferty)
                self.alarm_changed.emit(alarm)

    def _create_item(self, produkt: Produkt) -> QFrame:
        frame = QFrame()
        frame.setObjectName("Card")

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(10)

        hlayout = QHBoxLayout()

        name_label = QLabel(produkt.name)
        name_label.setObjectName("ProductName")
        name_label.setWordWrap(True)
        name_label.setTextFormat(Qt.TextFormat.PlainText)

        alarm_button = AlarmButton(self.alarmy, produkt)
        alarm_button.alarm_changed.connect(self.alarm_changed.emit)
        fav_button = FavoriteButton(self.ulubione, produkt)

        hlayout.addWidget(name_label)
        hlayout.addStretch()
        hlayout.addWidget(alarm_button)
        hlayout.addWidget(fav_button)

        ean_label = QLabel(f"Kod: {produkt.EAN}")
        ean_label.setObjectName("MutedLabel")
        ean_label.setTextFormat(Qt.TextFormat.PlainText)

        layout.addLayout(hlayout)
        layout.addWidget(ean_label)

        holder = QVBoxLayout()
        holder.setContentsMargins(0, 0, 0, 0)
        layout.addLayout(holder)
        self._holders.setdefault(produkt.EAN, []).append((holder, produkt))

        # Ostatnio znane oferty (z zapisu) pokazujemy od razu, reszta w tle.
        self._render_offers(holder, produkt, None if produkt.offers else "Ładowanie ofert…")

        return frame

    def _render_offers(self, holder: QVBoxLayout, produkt: Produkt, status: str | None = None):
        while holder.count():
            item = holder.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.deleteLater()

        if status:
            label = QLabel(status)
            label.setObjectName("StatusLabel")
            label.setTextFormat(Qt.TextFormat.PlainText)
            label.setWordWrap(True)
            holder.addWidget(label)
        elif produkt.offers:
            table = OffersTable(self.koszyk, fit_height=True)
            table.set_offers(produkt.offers, produkt.EAN, produkt.name)
            holder.addWidget(table)
        else:
            holder.addWidget(QLabel("Brak dostępnych ofert"))
