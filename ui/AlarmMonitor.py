from datetime import datetime

from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtWidgets import QSystemTrayIcon

from loaders.OffersLoader import OffersLoader
from models.Alarm import Alarm
from models.Alarmy import Alarmy
from models.Oferta import Oferta
from ui.AppLogo import create_app_icon
from ui.ToastNotification import ToastManager


class AlarmMonitor(QObject):
    """Odświeża ceny produktów z alarmów po starcie i co 15 minut oraz wysyła powiadomienia."""

    REFRESH_INTERVAL_MS = 15 * 60 * 1000
    STARTUP_DELAY_MS = 300

    updated = Signal()
    notified = Signal(object, object)

    def __init__(self, alarmy: Alarmy, on_click=None, parent=None):
        super().__init__(parent)
        self.alarmy = alarmy
        self._on_click = on_click
        self._token = 0
        self._loader: OffersLoader | None = None
        self._loading = False
        self.last_refresh: datetime | None = None

        self.toast_manager = ToastManager(on_click=self._on_click, parent=self)

        self._startup_timer = QTimer(self)
        self._startup_timer.setSingleShot(True)
        self._startup_timer.setInterval(self.STARTUP_DELAY_MS)
        self._startup_timer.timeout.connect(self.odswiez_ceny)

        self._timer = QTimer(self)
        self._timer.setInterval(self.REFRESH_INTERVAL_MS)
        self._timer.timeout.connect(self.odswiez_ceny)

        self.tray_icon: QSystemTrayIcon | None = None
        if QSystemTrayIcon.isSystemTrayAvailable():
            tray = QSystemTrayIcon(create_app_icon(), self)
            tray.setToolTip("Sklep – Alarmy cenowe")
            if self._on_click is not None:
                tray.messageClicked.connect(self._on_click)
                tray.activated.connect(self._on_tray_activated)
            tray.show()
            self.tray_icon = tray

    def _on_tray_activated(self, reason):
        if reason in (
            QSystemTrayIcon.ActivationReason.Trigger,
            QSystemTrayIcon.ActivationReason.DoubleClick,
        ):
            if self._on_click is not None:
                self._on_click()

    @property
    def loading(self) -> bool:
        return self._loading

    def start(self):
        for alarm in self.alarmy.alarmy:
            alarm.powiadomiono = False
        self._timer.start()
        # Pierwsze sprawdzenie cen zaraz po pokazaniu okna i starcie pętli zdarzeń.
        self._startup_timer.start()

    def stop(self):
        self._startup_timer.stop()
        self._timer.stop()
        if self._loader is not None:
            self._loader.anuluj()
            self._loader = None
        self._loading = False
        self.toast_manager.close_all()
        if self.tray_icon is not None:
            self.tray_icon.hide()

    def odswiez_ceny(self):
        self._startup_timer.stop()
        self._token += 1
        if self._loader is not None:
            self._loader.anuluj()
            self._loader = None

        eans = [alarm.produkt.EAN for alarm in self.alarmy.alarmy]
        if not eans:
            self._loading = False
            self.updated.emit()
            return

        self._loading = True
        self.updated.emit()

        loader = OffersLoader(self._token, eans, parent=self)
        loader.item.connect(self._on_offers)
        loader.done.connect(self._on_done)
        loader.failed.connect(self._on_failed)
        self._loader = loader
        loader.start()

    def _on_offers(self, token: int, ean: str, oferty, blad):
        if token != self._token:
            return
        alarm = self.alarmy.znajdz(ean)
        if alarm is None:
            return
        if oferty is None:
            alarm.produkt.set_offers_error(blad or "Nieznany błąd.")
        else:
            alarm.produkt.set_offers(oferty)
            self.last_refresh = datetime.now()
            self.sprawdz_alarm(alarm)
        self.updated.emit()

    def _on_done(self, token: int, _wynik):
        if token != self._token:
            return
        self._loading = False
        self._loader = None
        self.updated.emit()

    def _on_failed(self, token: int, _blad: str):
        if token != self._token:
            return
        self._loading = False
        self._loader = None
        self.updated.emit()

    def po_zmianie_alarmu(self, alarm: Alarm):
        if alarm.produkt.offers_loaded:
            self.sprawdz_alarm(alarm)
        else:
            self.odswiez_ceny()

    def sprawdz_alarm(self, alarm: Alarm) -> bool:
        if not alarm.sprawdz_powiadomienie():
            return False
        oferta = alarm.produkt.lowest_price()
        if oferta is None:
            return False
        self._wyslij_powiadomienie(alarm, oferta)
        self.notified.emit(alarm, oferta)
        return True

    def _wyslij_powiadomienie(self, alarm: Alarm, oferta: Oferta):
        tytul = "Alarm cenowy – cena osiągnięta!"
        szczegoly = (
            f"Cena brutto: {oferta.cena_brutto:.2f} zł ({oferta.hurtownia}) "
            f"• próg: {alarm.cena:.2f} zł"
        )
        self.toast_manager.pokaz(tytul, alarm.produkt.name, szczegoly)
