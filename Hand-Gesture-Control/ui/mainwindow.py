"""
MainWindow — Primary desktop application window
"""
import os, sys
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QSystemTrayIcon,
    QMenu, QSizePolicy, QStackedWidget, QScrollArea,
    QCheckBox, QSlider, QSpinBox, QLineEdit, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal, QSize, QPropertyAnimation, QEasingCurve, QPoint
from PyQt6.QtGui import (QIcon, QFont, QColor, QPixmap, QPainter, QBrush,
                          QPen, QLinearGradient, QAction, QPalette, QFontDatabase)

from core.gesture_engine import GestureEngine
from core.startup import StartupService
from ui.styles import APP_STYLESHEET


# ─────────────────────────────────────────────
#  GESTURE CARD WIDGET
# ─────────────────────────────────────────────
class GestureCard(QFrame):
    def __init__(self, emoji, gesture_name, app_name, color, parent=None):
        super().__init__(parent)
        self.gesture_name = gesture_name
        self.color_hex    = color
        self._active      = False

        self.setFixedHeight(72)
        self.setObjectName("gestureCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(14)

        # Emoji badge
        self.badge = QLabel(emoji)
        self.badge.setFixedSize(42, 42)
        self.badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.badge.setFont(QFont("Segoe UI Emoji", 20))
        self.badge.setObjectName("gestureBadge")
        layout.addWidget(self.badge)

        # Text
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)
        self.name_label = QLabel(gesture_name)
        self.name_label.setObjectName("gestureName")
        self.app_label  = QLabel(app_name)
        self.app_label.setObjectName("gestureApp")
        text_layout.addWidget(self.name_label)
        text_layout.addWidget(self.app_label)
        layout.addLayout(text_layout)

        layout.addStretch()

        # Status dot
        self.dot = QLabel("●")
        self.dot.setObjectName("statusDot")
        self.dot.setFixedWidth(16)
        layout.addWidget(self.dot)

        self._set_inactive_style()

    def set_active(self, active: bool):
        if self._active == active:
            return
        self._active = active
        if active:
            self._set_active_style()
        else:
            self._set_inactive_style()

    def _set_active_style(self):
        col = self.color_hex
        self.setStyleSheet(f"""
            #gestureCard {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 {col}22, stop:1 #0d1118);
                border: 1px solid {col}66;
                border-radius: 10px;
            }}
        """)
        self.dot.setStyleSheet(f"color: {self.color_hex}; font-size: 14px;")

    def _set_inactive_style(self):
        self.setStyleSheet("""
            #gestureCard {
                background: #0d1118;
                border: 1px solid #1e2a38;
                border-radius: 10px;
            }
            #gestureCard:hover {
                border: 1px solid #2e3e52;
                background: #111820;
            }
        """)
        self.dot.setStyleSheet("color: #1e2a38; font-size: 14px;")


# ─────────────────────────────────────────────
#  CAMERA PREVIEW WIDGET
# ─────────────────────────────────────────────
class CameraPreview(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 200)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setObjectName("cameraPreview")
        self._show_placeholder()

    def _show_placeholder(self):
        px = QPixmap(320, 200)
        px.fill(QColor("#090d12"))
        p = QPainter(px)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QColor("#1e2a38"))
        p.setFont(QFont("Segoe UI", 11))
        p.drawText(px.rect(), Qt.AlignmentFlag.AlignCenter, "📷  Camera feed\nwill appear here")
        p.end()
        self.setPixmap(px)

    def update_frame(self, pixmap: QPixmap):
        scaled = pixmap.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        self.setPixmap(scaled)


# ─────────────────────────────────────────────
#  NAV BUTTON
# ─────────────────────────────────────────────
class NavButton(QPushButton):
    def __init__(self, icon_text, label, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setFixedHeight(44)
        self.setObjectName("navButton")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(10)
        ico = QLabel(icon_text)
        ico.setFont(QFont("Segoe UI Emoji", 14))
        lbl = QLabel(label)
        lbl.setObjectName("navLabel")
        layout.addWidget(ico)
        layout.addWidget(lbl)
        layout.addStretch()


# ─────────────────────────────────────────────
#  STATUS BAR WIDGET
# ─────────────────────────────────────────────
class StatusBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("appStatusBar")
        self.setFixedHeight(32)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(20)

        self.status_dot  = QLabel("●")
        self.status_dot.setObjectName("statusGreenDot")
        self.status_text = QLabel("Idle")
        self.status_text.setObjectName("statusBarText")
        self.fps_label   = QLabel("FPS: —")
        self.fps_label.setObjectName("statusBarMeta")
        self.cam_label   = QLabel("Camera: —")
        self.cam_label.setObjectName("statusBarMeta")

        layout.addWidget(self.status_dot)
        layout.addWidget(self.status_text)
        layout.addStretch()
        layout.addWidget(self.fps_label)
        layout.addWidget(self.cam_label)

    def update(self, gesture, fps, cam_ok):
        if gesture and gesture != "none":
            self.status_dot.setStyleSheet("color: #00dcc0; font-size: 10px;")
            self.status_text.setText(f"Detected: {gesture.replace('_', ' ').title()}")
        elif cam_ok:
            self.status_dot.setStyleSheet("color: #2ecc71; font-size: 10px;")
            self.status_text.setText("Listening…")
        else:
            self.status_dot.setStyleSheet("color: #e74c3c; font-size: 10px;")
            self.status_text.setText("Camera offline")
        self.fps_label.setText(f"FPS: {fps:.0f}")
        self.cam_label.setText("Camera: Active" if cam_ok else "Camera: Off")


# ─────────────────────────────────────────────
#  DASHBOARD PAGE
# ─────────────────────────────────────────────
class DashboardPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        # LEFT — gesture cards
        left = QVBoxLayout()
        left.setSpacing(10)

        title = QLabel("Gesture Bindings")
        title.setObjectName("sectionTitle")
        left.addWidget(title)

        self.cards = {}
        gesture_defs = [
            ("🌊", "Wave",          "→  Spotify",                      "#00dcc0"),
            ("👍", "Thumbs Up",     "→  Brave Browser",                "#2ecc71"),
            ("🤌", "Snap",          "→  Google Chrome",                "#9b59b6"),
            ("🖕", "Middle Finger", "→  Visual Studio Code",           "#e74c3c"),
            ("👏", "Clap",          "→  ChatGPT · Claude · AntiGravity","#f39c12"),
        ]
        for emoji, name, app, color in gesture_defs:
            card = GestureCard(emoji, name, app, color)
            self.cards[name.lower().replace(" ", "_")] = card
            left.addWidget(card)

        left.addStretch()
        layout.addLayout(left, 3)

        # RIGHT — camera + stats
        right = QVBoxLayout()
        right.setSpacing(10)

        cam_title = QLabel("Live Preview")
        cam_title.setObjectName("sectionTitle")
        right.addWidget(cam_title)

        self.preview = CameraPreview()
        right.addWidget(self.preview)

        # Gesture log
        log_title = QLabel("Recent Activity")
        log_title.setObjectName("sectionTitle")
        right.addWidget(log_title)

        self.log_list = QVBoxLayout()
        self.log_list.setSpacing(4)
        self._log_entries = []
        log_container = QWidget()
        log_container.setLayout(self.log_list)
        log_container.setObjectName("logContainer")
        right.addWidget(log_container)

        right.addStretch()
        layout.addLayout(right, 2)

    def add_log(self, message: str):
        # Keep last 5
        entry = QLabel(message)
        entry.setObjectName("logEntry")
        if len(self._log_entries) >= 5:
            old = self._log_entries.pop(0)
            self.log_list.removeWidget(old)
            old.deleteLater()
        self._log_entries.append(entry)
        self.log_list.addWidget(entry)


# ─────────────────────────────────────────────
#  SETTINGS PAGE
# ─────────────────────────────────────────────
class SettingsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(24)

        title = QLabel("Settings")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        # Startup
        self._add_section(layout, "⚡  System")
        self.startup_cb = self._add_toggle(layout, "Launch at Windows startup", True)
        self.tray_cb    = self._add_toggle(layout, "Minimize to system tray", True)

        # Detection
        self._add_section(layout, "🎯  Detection")
        self.sensitivity_row = self._add_slider(layout, "Detection Sensitivity", 1, 10, 7)
        self.hold_row        = self._add_slider(layout, "Hold Duration (frames)", 5, 30, 15)
        self.cooldown_row    = self._add_slider(layout, "Cooldown (seconds)", 1, 10, 3)

        # Camera
        self._add_section(layout, "📷  Camera")
        self.cam_index = self._add_spinbox(layout, "Camera Index", 0, 5, 0)
        self.flip_cb   = self._add_toggle(layout, "Mirror camera feed", True)

        # Save button
        layout.addStretch()
        save_btn = QPushButton("  Save Settings")
        save_btn.setObjectName("primaryButton")
        save_btn.setFixedHeight(42)
        save_btn.clicked.connect(self._save)
        layout.addWidget(save_btn)

    def _add_section(self, layout, title):
        label = QLabel(title)
        label.setObjectName("settingsSection")
        layout.addWidget(label)

    def _add_toggle(self, layout, label_text, default=False):
        row = QHBoxLayout()
        lbl = QLabel(label_text)
        lbl.setObjectName("settingsLabel")
        cb  = QCheckBox()
        cb.setChecked(default)
        cb.setObjectName("toggleSwitch")
        row.addWidget(lbl)
        row.addStretch()
        row.addWidget(cb)
        layout.addLayout(row)
        return cb

    def _add_slider(self, layout, label_text, min_v, max_v, default):
        row = QHBoxLayout()
        lbl = QLabel(label_text)
        lbl.setObjectName("settingsLabel")
        sl  = QSlider(Qt.Orientation.Horizontal)
        sl.setRange(min_v, max_v)
        sl.setValue(default)
        sl.setFixedWidth(160)
        sl.setObjectName("settingsSlider")
        val = QLabel(str(default))
        val.setObjectName("sliderValue")
        val.setFixedWidth(24)
        sl.valueChanged.connect(lambda v: val.setText(str(v)))
        row.addWidget(lbl)
        row.addStretch()
        row.addWidget(sl)
        row.addWidget(val)
        layout.addLayout(row)
        return sl

    def _add_spinbox(self, layout, label_text, min_v, max_v, default):
        row = QHBoxLayout()
        lbl = QLabel(label_text)
        lbl.setObjectName("settingsLabel")
        sp  = QSpinBox()
        sp.setRange(min_v, max_v)
        sp.setValue(default)
        sp.setObjectName("settingsSpinbox")
        row.addWidget(lbl)
        row.addStretch()
        row.addWidget(sp)
        layout.addLayout(row)
        return sp

    def _save(self):
        from core.startup import StartupService
        if self.startup_cb.isChecked():
            StartupService.enable()
        else:
            StartupService.disable()
        # Could persist other settings to JSON here


# ─────────────────────────────────────────────
#  ABOUT PAGE
# ─────────────────────────────────────────────
class AboutPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon_lbl = QLabel("🖐")
        icon_lbl.setFont(QFont("Segoe UI Emoji", 56))
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_lbl)

        name = QLabel("GestureLauncher")
        name.setObjectName("aboutTitle")
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(name)

        ver = QLabel("Version 1.0.0")
        ver.setObjectName("aboutVersion")
        ver.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(ver)

        layout.addSpacing(16)

        desc = QLabel(
            "Control your desktop with natural hand gestures.\n"
            "Powered by MediaPipe · OpenCV · PyQt6"
        )
        desc.setObjectName("aboutDesc")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc.setWordWrap(True)
        layout.addWidget(desc)

        layout.addSpacing(30)

        gestures_info = [
            ("🌊", "Wave",          "Spotify"),
            ("👍", "Thumbs Up",     "Brave Browser"),
            ("🤌", "Snap",          "Chrome"),
            ("🖕", "Middle Finger", "VS Code"),
            ("👏", "Clap",          "ChatGPT + Claude + AntiGravity"),
        ]
        grid = QWidget()
        grid_layout = QVBoxLayout(grid)
        grid_layout.setSpacing(6)
        for emoji, gesture, app in gestures_info:
            row = QHBoxLayout()
            e = QLabel(emoji)
            e.setFont(QFont("Segoe UI Emoji", 16))
            e.setFixedWidth(32)
            g = QLabel(gesture)
            g.setObjectName("aboutGesture")
            g.setFixedWidth(130)
            a = QLabel(app)
            a.setObjectName("aboutApp")
            row.addWidget(e)
            row.addWidget(g)
            row.addWidget(a)
            row.addStretch()
            grid_layout.addLayout(row)
        layout.addWidget(grid, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch()


# ─────────────────────────────────────────────
#  MAIN WINDOW
# ─────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GestureLauncher")
        self.setMinimumSize(900, 600)
        self.resize(960, 640)
        self.setObjectName("mainWindow")

        self.setStyleSheet(APP_STYLESHEET)

        self._build_ui()
        self._build_tray()
        self._start_engine()

    # ── UI BUILD ──────────────────────────────
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Title bar
        titlebar = self._build_titlebar()
        root.addWidget(titlebar)

        # Body
        body = QHBoxLayout()
        body.setSpacing(0)
        body.setContentsMargins(0, 0, 0, 0)

        # Sidebar
        sidebar = self._build_sidebar()
        body.addWidget(sidebar)

        # Separator line
        sep = QFrame()
        sep.setFixedWidth(1)
        sep.setObjectName("sidebarSep")
        body.addWidget(sep)

        # Pages
        self.pages = QStackedWidget()
        self.dash_page     = DashboardPage()
        self.settings_page = SettingsPage()
        self.about_page    = AboutPage()
        self.pages.addWidget(self.dash_page)
        self.pages.addWidget(self.settings_page)
        self.pages.addWidget(self.about_page)
        body.addWidget(self.pages, 1)

        body_widget = QWidget()
        body_widget.setLayout(body)
        root.addWidget(body_widget, 1)

        # Status bar
        self.status_bar = StatusBar()
        root.addWidget(self.status_bar)

    def _build_titlebar(self):
        bar = QFrame()
        bar.setObjectName("titleBar")
        bar.setFixedHeight(48)
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(20, 0, 16, 0)
        layout.setSpacing(12)

        icon = QLabel("🖐")
        icon.setFont(QFont("Segoe UI Emoji", 18))
        title = QLabel("GestureLauncher")
        title.setObjectName("titleBarText")

        layout.addWidget(icon)
        layout.addWidget(title)
        layout.addStretch()

        # Engine toggle
        self.toggle_btn = QPushButton("■  Stop")
        self.toggle_btn.setObjectName("stopButton")
        self.toggle_btn.setFixedSize(90, 30)
        self.toggle_btn.clicked.connect(self._toggle_engine)
        layout.addWidget(self.toggle_btn)

        return bar

    def _build_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(190)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(8, 16, 8, 16)
        layout.setSpacing(4)

        self.nav_dash     = NavButton("⬡", "Dashboard")
        self.nav_settings = NavButton("⚙", "Settings")
        self.nav_about    = NavButton("ℹ", "About")

        self.nav_dash.setChecked(True)
        self.nav_dash.clicked.connect(lambda: self._nav(0))
        self.nav_settings.clicked.connect(lambda: self._nav(1))
        self.nav_about.clicked.connect(lambda: self._nav(2))

        self._nav_buttons = [self.nav_dash, self.nav_settings, self.nav_about]

        layout.addWidget(self.nav_dash)
        layout.addWidget(self.nav_settings)
        layout.addWidget(self.nav_about)
        layout.addStretch()

        # Startup badge
        self.startup_badge = QLabel("⚡ Startup: ON")
        self.startup_badge.setObjectName("startupBadge")
        self.startup_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.startup_badge)

        return sidebar

    def _nav(self, idx):
        self.pages.setCurrentIndex(idx)
        for i, btn in enumerate(self._nav_buttons):
            btn.setChecked(i == idx)

    # ── TRAY ──────────────────────────────────
    def _build_tray(self):
        self.tray = QSystemTrayIcon(self)
        # Use a pixmap as icon
        px = QPixmap(32, 32)
        px.fill(Qt.GlobalColor.transparent)
        p = QPainter(px)
        p.setFont(QFont("Segoe UI Emoji", 20))
        p.drawText(px.rect(), Qt.AlignmentFlag.AlignCenter, "🖐")
        p.end()
        self.tray.setIcon(QIcon(px))
        self.tray.setToolTip("GestureLauncher — Running")

        menu = QMenu()
        menu.setStyleSheet("""
            QMenu { background:#0d1118; color:#ccd6e0; border:1px solid #1e2a38; font-family:'Segoe UI'; }
            QMenu::item:selected { background:#1a2a38; }
        """)
        show_act  = QAction("Show Window", self)
        quit_act  = QAction("Quit", self)
        show_act.triggered.connect(self.show)
        quit_act.triggered.connect(self._quit)
        menu.addAction(show_act)
        menu.addSeparator()
        menu.addAction(quit_act)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._tray_click)
        self.tray.show()

    def _tray_click(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show()
            self.raise_()

    # ── ENGINE ────────────────────────────────
    def _start_engine(self):
        self.engine = GestureEngine()
        self.engine.gesture_detected.connect(self._on_gesture)
        self.engine.frame_ready.connect(self._on_frame)
        self.engine.stats_update.connect(self._on_stats)
        self.engine.start()

    def _toggle_engine(self):
        if self.engine.running:
            self.engine.stop()
            self.toggle_btn.setText("▶  Start")
            self.toggle_btn.setObjectName("startButton")
            self.toggle_btn.setStyleSheet("")
            self.toggle_btn.setStyleSheet(self.styleSheet())
        else:
            self.engine.start()
            self.toggle_btn.setText("■  Stop")
            self.toggle_btn.setObjectName("stopButton")
            self.toggle_btn.setStyleSheet("")

    def _on_gesture(self, gesture: str, app_name: str):
        # Highlight card
        card_map = {
            "wave":          "wave",
            "thumbs_up":     "thumbs_up",
            "snap":          "snap",
            "middle_finger": "middle_finger",
            "clap":          "clap",
        }
        for key, card in self.dash_page.cards.items():
            card.set_active(key == gesture)

        # Log
        from datetime import datetime
        t = datetime.now().strftime("%H:%M:%S")
        self.dash_page.add_log(f"[{t}]  {gesture.replace('_',' ').title()}  →  {app_name}")

        # Tray notification
        self.tray.showMessage(
            "GestureLauncher",
            f"Launched: {app_name}",
            QSystemTrayIcon.MessageIcon.Information,
            2000
        )

        # Reset cards after 2s
        QTimer.singleShot(2000, lambda: [c.set_active(False) for c in self.dash_page.cards.values()])

    def _on_frame(self, pixmap: QPixmap):
        self.dash_page.preview.update_frame(pixmap)

    def _on_stats(self, fps: float, gesture: str, cam_ok: bool):
        self.status_bar.update(gesture, fps, cam_ok)

    # ── WINDOW EVENTS ─────────────────────────
    def closeEvent(self, event):
        event.ignore()
        self.hide()
        self.tray.showMessage(
            "GestureLauncher",
            "Still running in the background. Double-click tray icon to restore.",
            QSystemTrayIcon.MessageIcon.Information,
            2000
        )

    def _quit(self):
        if hasattr(self, 'engine'):
            self.engine.stop()
        QTimer.singleShot(500, lambda: __import__('sys').exit(0))
