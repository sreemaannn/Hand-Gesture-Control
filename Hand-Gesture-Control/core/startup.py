"""
StartupService — Register/unregister GestureLauncher to run at system boot.

Windows : HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run
macOS   : ~/Library/LaunchAgents/com.gesturelauncher.plist
Linux   : ~/.config/autostart/gesturelauncher.desktop
"""
import os
import sys
import platform
import subprocess

APP_NAME = "GestureLauncher"
MAIN_PY  = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "main.py"))
PYTHON   = sys.executable
OS       = platform.system()


class StartupService:

    # ── ENABLE ────────────────────────────────
    @staticmethod
    def enable():
        try:
            if OS == "Windows":
                _enable_windows()
            elif OS == "Darwin":
                _enable_macos()
            elif OS == "Linux":
                _enable_linux()
            print(f"[Startup] Enabled for {OS}")
            return True
        except Exception as e:
            print(f"[Startup] Failed to enable: {e}")
            return False

    # ── DISABLE ───────────────────────────────
    @staticmethod
    def disable():
        try:
            if OS == "Windows":
                _disable_windows()
            elif OS == "Darwin":
                _disable_macos()
            elif OS == "Linux":
                _disable_linux()
            print(f"[Startup] Disabled for {OS}")
            return True
        except Exception as e:
            print(f"[Startup] Failed to disable: {e}")
            return False

    # ── STATUS ────────────────────────────────
    @staticmethod
    def is_enabled():
        try:
            if OS == "Windows":
                return _check_windows()
            elif OS == "Darwin":
                return _check_macos()
            elif OS == "Linux":
                return _check_linux()
        except Exception:
            return False
        return False


# ─────────────────────────────────────────────
#  WINDOWS
# ─────────────────────────────────────────────
def _enable_windows():
    import winreg
    key = winreg.OpenKey(
        winreg.HKEY_CURRENT_USER,
        r"Software\Microsoft\Windows\CurrentVersion\Run",
        0, winreg.KEY_SET_VALUE
    )
    value = f'"{PYTHON}" "{MAIN_PY}"'
    winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, value)
    winreg.CloseKey(key)

def _disable_windows():
    import winreg
    key = winreg.OpenKey(
        winreg.HKEY_CURRENT_USER,
        r"Software\Microsoft\Windows\CurrentVersion\Run",
        0, winreg.KEY_SET_VALUE
    )
    try:
        winreg.DeleteValue(key, APP_NAME)
    except FileNotFoundError:
        pass
    winreg.CloseKey(key)

def _check_windows():
    import winreg
    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0, winreg.KEY_READ
        )
        winreg.QueryValueEx(key, APP_NAME)
        winreg.CloseKey(key)
        return True
    except FileNotFoundError:
        return False


# ─────────────────────────────────────────────
#  macOS (LaunchAgent plist)
# ─────────────────────────────────────────────
PLIST_PATH = os.path.expanduser(f"~/Library/LaunchAgents/com.gesturelauncher.plist")

PLIST_CONTENT = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.gesturelauncher</string>
    <key>ProgramArguments</key>
    <array>
        <string>{python}</string>
        <string>{script}</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <false/>
</dict>
</plist>
""".format(python=PYTHON, script=MAIN_PY)

def _enable_macos():
    os.makedirs(os.path.dirname(PLIST_PATH), exist_ok=True)
    with open(PLIST_PATH, "w") as f:
        f.write(PLIST_CONTENT)
    subprocess.run(["launchctl", "load", PLIST_PATH], check=False)

def _disable_macos():
    if os.path.exists(PLIST_PATH):
        subprocess.run(["launchctl", "unload", PLIST_PATH], check=False)
        os.remove(PLIST_PATH)

def _check_macos():
    return os.path.exists(PLIST_PATH)


# ─────────────────────────────────────────────
#  LINUX (XDG autostart .desktop file)
# ─────────────────────────────────────────────
AUTOSTART_DIR  = os.path.expanduser("~/.config/autostart")
DESKTOP_PATH   = os.path.join(AUTOSTART_DIR, "gesturelauncher.desktop")

DESKTOP_CONTENT = f"""[Desktop Entry]
Type=Application
Name={APP_NAME}
Exec={PYTHON} {MAIN_PY}
Hidden=false
NoDisplay=false
X-GNOME-Autostart-enabled=true
Comment=Hand gesture desktop launcher
"""

def _enable_linux():
    os.makedirs(AUTOSTART_DIR, exist_ok=True)
    with open(DESKTOP_PATH, "w") as f:
        f.write(DESKTOP_CONTENT)
    os.chmod(DESKTOP_PATH, 0o755)

def _disable_linux():
    if os.path.exists(DESKTOP_PATH):
        os.remove(DESKTOP_PATH)

def _check_linux():
    return os.path.exists(DESKTOP_PATH)
