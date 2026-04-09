# 🖐️ GestureLauncher — Desktop App

A real desktop application to control your PC with hand gestures.

---

## Quick Start

### 1. Install
```bash
python install.py
```
This installs all dependencies (PyQt6, OpenCV, MediaPipe) and registers startup-on-boot.

### 2. Run
```bash
python main.py
```

---

## What You Get

| Feature | Details |
|---|---|
| 🖥️ Desktop UI | Full PyQt6 window with sidebar navigation |
| 💫 Splash screen | Animated boot sequence with progress bar |
| 🔔 System tray | Minimizes to tray, always running |
| ⚡ Launch at startup | Auto-registers to Windows/macOS/Linux boot |
| 📷 Live preview | Camera feed embedded in the app |
| 📋 Activity log | Shows recent gesture launches |
| ⚙️ Settings panel | Sensitivity, cooldown, camera index, etc. |

---

## Gestures

| Gesture | Launches |
|---|---|
| 🌊 Wave hand left-right | Spotify |
| 👍 Thumbs Up | Brave Browser |
| 🤌 Snap (thumb + middle finger) | Chrome |
| 🖕 Middle Finger | VS Code |
| 👏 Clap (both hands) | ChatGPT + Claude + AntiGravity |

Hold any gesture for ~0.5 seconds to trigger. A progress bar confirms detection.

---

## Customise App Paths

Edit `core/gesture_engine.py` → `_cmd()` function for your platform.

Example — custom VS Code path on Windows:
```python
"vscode": ["C:\\Users\\YOU\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe"],
```

---

## Startup Behavior

- **Windows**: Adds entry to `HKCU\...\Run` registry key
- **macOS**: Installs a LaunchAgent plist in `~/Library/LaunchAgents/`
- **Linux**: Creates `~/.config/autostart/gesturelauncher.desktop`

To toggle, go to **Settings → Launch at startup** in the app.

---

## Requirements

- Python 3.9+
- Webcam
- `PyQt6`, `opencv-python`, `mediapipe`, `numpy`
