from PySide6.QtWidgets import QMainWindow, QStackedWidget

from models.Alarmy import Alarmy
from models.Koszyk import Koszyk
from models.Produkt import Produkt
from models.Ulubione import Ulubione
from ui.AlarmMonitor import AlarmMonitor
from ui.AppLogo import create_app_icon
from ui.AlarmsPage import AlarmsPage
from ui.HomePage import HomePage
from ui.OffersPage import OffersPage
from ui.CartPage import CartPage
from ui.FavoritesPage import FavoritesPage
from ui.ProductDetailsPage import ProductDetailsPage


class MainWindow(QMainWindow):
    def __init__(self, koszyk: Koszyk, ulubione: Ulubione, alarmy: Alarmy):
        super().__init__()
        self.koszyk = koszyk
        self.ulubione = ulubione
        self.alarmy = alarmy

        self.setWindowTitle("CompFood")
        self.setWindowIcon(create_app_icon())
        self.resize(1180, 760)
        self.setMinimumSize(900, 600)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.alarm_monitor = AlarmMonitor(
            self.alarmy,
            on_click=self._open_alarms_from_notification,
            parent=self,
        )

        self.home_page = HomePage(self.go_to)
        self.offers_page = OffersPage(self.ulubione, self.go_to)
        self.cart_page = CartPage(self.go_to, self.koszyk)
        self.favorites_page = FavoritesPage(self.go_to, self.koszyk, self.ulubione, self.alarmy)
        self.alarms_page = AlarmsPage(self.go_to, self.alarmy, self.alarm_monitor)
        self.product_details_page = ProductDetailsPage(self.go_to, self.koszyk, self.ulubione)

        self.offers_page.product_selected.connect(self.show_product_details)
        self.favorites_page.alarm_changed.connect(self.alarm_monitor.po_zmianie_alarmu)

        self.stack.addWidget(self.home_page)
        self.stack.addWidget(self.offers_page)
        self.stack.addWidget(self.cart_page)
        self.stack.addWidget(self.favorites_page)
        self.stack.addWidget(self.alarms_page)
        self.stack.addWidget(self.product_details_page)

        self.alarm_monitor.start()

    def _open_alarms_from_notification(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()
        self.go_to("alarms")

    def closeEvent(self, event):
        self.alarm_monitor.stop()
        super().closeEvent(event)

    #Przełączanie między stronami
    def go_to(self, page_name: str):
        pages = {
            "home": self.home_page,
            "offers": self.offers_page,
            "cart": self.cart_page,
            "favorites": self.favorites_page,
            "alarms": self.alarms_page,
        }

        # FavoritesPage i AlarmsPage odświeżają się same w showEvent.
        page = pages.get(page_name)
        if page:
            self.stack.setCurrentWidget(page)

    #Otwarcie strony produktu, wywołanie z OffersPage, przekazanie obiektu Produkt do ProductDetailsPage
    def show_product_details(self, produkt: Produkt):
        self.product_details_page.set_product(produkt)
        self.stack.setCurrentWidget(self.product_details_page)
