"""
Splash Screen — shown on startup
"""
from PyQt6.QtWidgets import QSplashScreen, QWidget, QVBoxLayout, QLabel, QProgressBar
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap, QPainter, QColor, QFont, QLinearGradient, QBrush, QPen


class SplashScreen(QSplashScreen):
    def __init__(self):
        # Create a pixmap for the splash background
        pixmap = self._create_pixmap()
        super().__init__(pixmap, Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)

        self._progress = 0
        self._status   = "Starting..."

    def _create_pixmap(self):
        w, h = 560, 320
        px = QPixmap(w, h)
        px.fill(QColor("#0a0a0f"))

        p = QPainter(px)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Dark gradient background
        grad = QLinearGradient(0, 0, w, h)
        grad.setColorAt(0, QColor("#0d0d1a"))
        grad.setColorAt(1, QColor("#060608"))
        p.fillRect(0, 0, w, h, QBrush(grad))

        # Accent glow top-left
        glow = QLinearGradient(0, 0, 200, 150)
        glow.setColorAt(0, QColor(0, 220, 180, 30))
        glow.setColorAt(1, QColor(0, 0, 0, 0))
        p.fillRect(0, 0, 250, 180, QBrush(glow))

        # Border
        p.setPen(QPen(QColor("#1a2a28"), 1))
        p.drawRect(0, 0, w - 1, h - 1)
        p.setPen(QPen(QColor("#00dcc0"), 1))
        p.drawLine(0, 0, 80, 0)
        p.drawLine(0, 0, 0, 60)

        # Hand icon (unicode drawn large)
        p.setFont(QFont("Segoe UI Emoji", 48))
        p.setPen(QColor("#00dcc0"))
        p.drawText(40, 120, "🖐")

        # App name
        p.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        p.setPen(QColor("#e8f0ef"))
        p.drawText(130, 100, "GestureLauncher")

        # Tagline
        p.setFont(QFont("Segoe UI", 11))
        p.setPen(QColor("#4a7a74"))
        p.drawText(132, 128, "Control your desktop with hand gestures")

        # Version
        p.setFont(QFont("Segoe UI", 9))
        p.setPen(QColor("#2a4a46"))
        p.drawText(132, 150, "v1.0.0")

        p.end()
        return px

    def set_progress(self, value: int, message: str):
        self._progress = value
        self._status   = message
        self.repaint()

    def drawContents(self, painter: QPainter):
        w = self.width()
        h = self.height()

        # Progress bar background
        bar_y  = h - 48
        bar_h  = 3
        bar_pad = 40
        bar_w  = w - bar_pad * 2

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#1a2a28"))
        painter.drawRect(bar_pad, bar_y, bar_w, bar_h)

        # Progress fill
        fill_w = int(bar_w * self._progress / 100)
        if fill_w > 0:
            grad = QLinearGradient(bar_pad, 0, bar_pad + fill_w, 0)
            grad.setColorAt(0, QColor("#00dcc0"))
            grad.setColorAt(1, QColor("#00ffcc"))
            painter.setBrush(QBrush(grad))
            painter.drawRect(bar_pad, bar_y, fill_w, bar_h)

        # Status text
        painter.setFont(QFont("Segoe UI", 9))
        painter.setPen(QColor("#3a6a64"))
        painter.drawText(bar_pad, h - 18, self._status)

        # Percent
        painter.setPen(QColor("#00dcc0"))
        painter.drawText(w - bar_pad - 30, h - 18, f"{self._progress}%")
