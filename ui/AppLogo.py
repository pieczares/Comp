from pathlib import Path

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication, QStyle

BASE_DIR = Path(__file__).resolve().parent.parent
LOGO_FILE = BASE_DIR / "logo.svg"
LOGO_FULL_FILE = BASE_DIR / "logo_full.svg"

_FALLBACK_SVG = b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="512" height="512">
  <defs>
    <linearGradient id="bgGradIcon" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0F172A" />
      <stop offset="100%" stop-color="#1E293B" />
    </linearGradient>
    <linearGradient id="leafGradIcon" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#059669" />
      <stop offset="100%" stop-color="#34D399" />
    </linearGradient>
  </defs>
  <rect x="4" y="4" width="112" height="112" rx="26" fill="url(#bgGradIcon)" />
  <path d="M 53 32 C 53 22, 62 18, 74 19 C 73 29, 63 34, 53 32 Z" fill="url(#leafGradIcon)" />
  <path d="M 72 43.5 A 26 26 0 1 0 72 84.5" fill="none" stroke="#FFFFFF" stroke-width="11" stroke-linecap="round" />
  <g stroke="#F59E0B" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none">
    <path d="M 48 57 L 88 57" />
    <path d="M 81 51.5 L 88 57 L 81 62.5" />
  </g>
  <g stroke="#10B981" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none">
    <path d="M 88 71 L 48 71" />
    <path d="M 55 65.5 L 48 71 L 55 76.5" />
  </g>
</svg>"""

_FALLBACK_FULL_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 120" width="400" height="120">
  <defs>
    <linearGradient id="bgGradFull" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0F172A" />
      <stop offset="100%" stop-color="#1E293B" />
    </linearGradient>
    <linearGradient id="leafGradFull" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#059669" />
      <stop offset="100%" stop-color="#34D399" />
    </linearGradient>
  </defs>
  <rect x="8" y="8" width="104" height="104" rx="24" fill="url(#bgGradFull)" />
  <path d="M 53 32 C 53 22, 62 18, 74 19 C 73 29, 63 34, 53 32 Z" fill="url(#leafGradFull)" />
  <path d="M 72 43.5 A 26 26 0 1 0 72 84.5" fill="none" stroke="#FFFFFF" stroke-width="11" stroke-linecap="round" />
  <g stroke="#F59E0B" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none">
    <path d="M 48 57 L 88 57" />
    <path d="M 81 51.5 L 88 57 L 81 62.5" />
  </g>
  <g stroke="#10B981" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none">
    <path d="M 88 71 L 48 71" />
    <path d="M 55 65.5 L 48 71 L 55 76.5" />
  </g>
  <text x="132" y="64" font-family="Inter, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="44" font-weight="800" letter-spacing="-1">
    <tspan fill="#0F172A">Comp</tspan><tspan fill="#059669">Food</tspan>
  </text>
  <text x="134" y="88" font-family="Inter, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif" font-size="11.5" font-weight="700" letter-spacing="2.2" fill="#64748B">
    PORÓWNYWARKA HURTOWNI
  </text>
</svg>""".encode("utf-8")


def _load_renderer(plik: Path, fallback: bytes) -> QSvgRenderer:
    if plik.exists():
        renderer = QSvgRenderer(str(plik))
        if renderer.isValid():
            return renderer
    return QSvgRenderer(QByteArray(fallback))


def _render_svg(renderer: QSvgRenderer, width: int, height: int, dpr: float | None = None) -> QPixmap:
    if dpr is None:
        app = QApplication.instance()
        screen = app.primaryScreen() if app is not None else None
        dpr = screen.devicePixelRatio() if screen is not None else 1.0

    px_w = max(1, int(round(width * dpr)))
    px_h = max(1, int(round(height * dpr)))
    pixmap = QPixmap(px_w, px_h)
    pixmap.fill(Qt.GlobalColor.transparent)

    if renderer.isValid():
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        renderer.render(painter, QRectF(0, 0, px_w, px_h))
        painter.end()

    pixmap.setDevicePixelRatio(dpr)
    return pixmap


def create_logo_pixmap(size: int, dpr: float | None = None) -> QPixmap:
    return _render_svg(_load_renderer(LOGO_FILE, _FALLBACK_SVG), size, size, dpr)


def create_full_logo_pixmap(width: int = 400, height: int = 120, dpr: float | None = None) -> QPixmap:
    return _render_svg(_load_renderer(LOGO_FULL_FILE, _FALLBACK_FULL_SVG), width, height, dpr)


def create_app_icon() -> QIcon:
    icon = QIcon()
    for size in (16, 24, 32, 48, 64, 128, 256):
        pixmap = create_logo_pixmap(size, dpr=1.0)
        if not pixmap.isNull():
            icon.addPixmap(pixmap)
    if icon.isNull() and QApplication.instance() is not None:
        return QApplication.style().standardIcon(
            QStyle.StandardPixmap.SP_MessageBoxInformation
        )
    return icon
