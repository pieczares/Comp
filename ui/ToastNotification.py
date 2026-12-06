from PySide6.QtCore import QObject, QPoint, Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QApplication, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout,
)

from ui.AppLogo import create_logo_pixmap


class ToastNotification(QFrame):
    """Niezależny dymek powiadomienia w prawym dolnym rogu ekranu."""

    closed = Signal(object)
    clicked = Signal()

    WIDTH = 380
    DURATION_MS = 12_000

    def __init__(self, tytul: str, nazwa_produktu: str, szczegoly_ceny: str, duration_ms: int = DURATION_MS):
        super().__init__(None)
        self.setObjectName("ToastNotification")
        self.setWindowFlags(
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WidgetAttribute.WA_QuitOnClose, False)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedWidth(self.WIDTH)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 14, 14)
        root.setSpacing(6)

        top = QHBoxLayout()
        top.setSpacing(10)

        badge = QLabel()
        badge.setObjectName("ToastLogo")
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge.setFixedSize(32, 32)
        badge.setPixmap(create_logo_pixmap(32))

        title_label = QLabel(tytul)
        title_label.setObjectName("ToastTitle")
        title_label.setWordWrap(True)
        title_label.setTextFormat(Qt.TextFormat.PlainText)

        close_btn = QPushButton("✕")
        close_btn.setObjectName("ToastCloseButton")
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        close_btn.clicked.connect(self.zamknij)

        top.addWidget(badge)
        top.addWidget(title_label, 1)
        top.addWidget(close_btn, 0, Qt.AlignmentFlag.AlignTop)

        product_label = QLabel(nazwa_produktu)
        product_label.setObjectName("ToastProduct")
        product_label.setWordWrap(True)
        product_label.setTextFormat(Qt.TextFormat.PlainText)

        price_label = QLabel(szczegoly_ceny)
        price_label.setObjectName("ToastPrice")
        price_label.setWordWrap(True)
        price_label.setTextFormat(Qt.TextFormat.PlainText)

        hint_label = QLabel("Kliknij, aby przejść do alarmów cenowych")
        hint_label.setObjectName("ToastHint")

        root.addLayout(top)
        root.addWidget(product_label)
        root.addWidget(price_label)
        root.addWidget(hint_label)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(duration_ms)
        self._timer.timeout.connect(self.zamknij)
        self._closed = False

    def pokaz(self):
        self.adjustSize()
        self.show()
        self.raise_()
        self._timer.start()

    def enterEvent(self, event):
        self._timer.stop()
        super().enterEvent(event)

    def leaveEvent(self, event):
        if not self._closed:
            self._timer.start()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
            self.zamknij()
            event.accept()
            return
        super().mousePressEvent(event)

    def zamknij(self):
        if self._closed:
            return
        self._closed = True
        self._timer.stop()
        self.hide()
        self.closed.emit(self)
        self.deleteLater()


class ToastManager(QObject):
    """Zarządza wyświetlaniem i układaniem dymków powiadomień na pulpicie."""

    MARGIN_RIGHT = 20
    MARGIN_BOTTOM = 20
    SPACING = 10

    def __init__(self, on_click=None, parent=None):
        super().__init__(parent)
        self._on_click = on_click
        self._toasts: list[ToastNotification] = []

    @property
    def active_toasts(self) -> list[ToastNotification]:
        return list(self._toasts)

    def pokaz(self, tytul: str, nazwa_produktu: str, szczegoly_ceny: str) -> ToastNotification:
        toast = ToastNotification(tytul, nazwa_produktu, szczegoly_ceny)
        if self._on_click is not None:
            toast.clicked.connect(self._on_click)
        toast.closed.connect(self._on_toast_closed)
        self._toasts.append(toast)
        toast.adjustSize()
        self._rozmiesc()
        toast.pokaz()
        self._rozmiesc()
        return toast

    def _on_toast_closed(self, toast: ToastNotification):
        if toast in self._toasts:
            self._toasts.remove(toast)
        self._rozmiesc()

    def _rozmiesc(self):
        screen = QApplication.primaryScreen()
        if screen is None:
            return
        avail = screen.availableGeometry()
        x_right = avail.right() - self.MARGIN_RIGHT + 1
        y_bottom = avail.bottom() - self.MARGIN_BOTTOM + 1

        for toast in reversed(self._toasts):
            w = toast.width()
            h = toast.sizeHint().height()
            toast.resize(w, h)
            y_bottom -= h
            toast.move(QPoint(x_right - w, y_bottom))
            y_bottom -= self.SPACING

    def close_all(self):
        for toast in list(self._toasts):
            toast.zamknij()
        self._toasts.clear()
