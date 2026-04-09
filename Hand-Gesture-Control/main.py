"""
GestureLauncher — Main Entry Point
"""
import sys
import os

# ── CRITICAL: add the app folder to sys.path BEFORE any local imports ──
APP_DIR = os.path.dirname(os.path.abspath(__file__))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

# Ensure sub-package __init__.py files exist (safety net)
for sub in ("ui", "core"):
    pkg_dir = os.path.join(APP_DIR, sub)
    os.makedirs(pkg_dir, exist_ok=True)
    init_file = os.path.join(pkg_dir, "__init__.py")
    if not os.path.exists(init_file):
        open(init_file, "w").close()

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon

from ui.splash import SplashScreen
from ui.mainwindow import MainWindow
from core.startup import StartupService


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("GestureLauncher")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("GestureLauncher")
    app.setQuitOnLastWindowClosed(False)  # Stay alive in system tray

    # Show splash
    splash = SplashScreen()
    splash.show()
    app.processEvents()

    # Boot sequence with progress
    def boot():
        steps = [
            (20,  "Initialising core services..."),
            (40,  "Loading gesture models..."),
            (60,  "Connecting to camera..."),
            (80,  "Configuring app launcher..."),
            (100, "Ready."),
        ]
        for i, (pct, msg) in enumerate(steps):
            QTimer.singleShot(i * 500, lambda p=pct, m=msg: splash.set_progress(p, m))

        def launch_main():
            window = MainWindow()
            splash.finish(window)
            window.show()

        QTimer.singleShot(len(steps) * 500 + 200, launch_main)

    QTimer.singleShot(300, boot)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
