"""
App Stylesheet — Dark industrial theme with teal accents
"""

APP_STYLESHEET = """
/* ══ BASE ══════════════════════════════════ */
* {
    font-family: 'Segoe UI', 'SF Pro Display', 'Helvetica Neue', sans-serif;
    font-size: 13px;
    color: #ccd6e0;
}

QMainWindow, QWidget {
    background: #080c12;
}

/* ══ TITLE BAR ═════════════════════════════ */
#titleBar {
    background: #0a0e16;
    border-bottom: 1px solid #111c28;
}
#titleBarText {
    font-size: 15px;
    font-weight: 700;
    color: #e0eaf4;
    letter-spacing: 0.5px;
}

/* ══ SIDEBAR ═══════════════════════════════ */
#sidebar {
    background: #080c12;
}
#sidebarSep {
    background: #111c28;
}

QPushButton#navButton {
    background: transparent;
    border: none;
    border-radius: 8px;
    text-align: left;
    padding: 0 12px;
    color: #5a7a8a;
    font-size: 13px;
}
QPushButton#navButton:hover {
    background: #0e1620;
    color: #8aaabb;
}
QPushButton#navButton:checked {
    background: #0d1e2e;
    color: #00dcc0;
    border-left: 2px solid #00dcc0;
}
#navLabel {
    font-size: 13px;
}

/* ══ STARTUP BADGE ═════════════════════════ */
#startupBadge {
    background: #001a14;
    color: #00dcc0;
    border: 1px solid #00dcc044;
    border-radius: 8px;
    padding: 5px 10px;
    font-size: 11px;
    font-weight: 600;
}

/* ══ SECTION TITLES ════════════════════════ */
#sectionTitle {
    font-size: 11px;
    font-weight: 700;
    color: #3a5a6a;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    padding-bottom: 4px;
}
#pageTitle {
    font-size: 20px;
    font-weight: 700;
    color: #d0dde8;
}

/* ══ GESTURE CARDS ═════════════════════════ */
#gestureCard {
    background: #0d1118;
    border: 1px solid #1e2a38;
    border-radius: 10px;
}
#gestureCard:hover {
    border: 1px solid #2e3e52;
    background: #111820;
}
#gestureBadge {
    background: #111820;
    border-radius: 8px;
    font-size: 20px;
}
#gestureName {
    font-size: 14px;
    font-weight: 600;
    color: #c8d8e4;
}
#gestureApp {
    font-size: 12px;
    color: #4a6a7a;
}
#statusDot {
    font-size: 14px;
    color: #1e2a38;
}

/* ══ CAMERA PREVIEW ════════════════════════ */
#cameraPreview {
    background: #090d12;
    border: 1px solid #1a2430;
    border-radius: 10px;
    min-height: 200px;
}

/* ══ LOG ════════════════════════════════════ */
#logContainer {
    background: #090d12;
    border: 1px solid #1a2430;
    border-radius: 8px;
    padding: 8px;
    min-height: 80px;
}
#logEntry {
    font-size: 11px;
    color: #4a7a6a;
    font-family: 'Cascadia Code', 'Consolas', monospace;
    padding: 2px 0;
}

/* ══ BUTTONS ════════════════════════════════ */
QPushButton#stopButton {
    background: #1a0a0a;
    color: #e05050;
    border: 1px solid #4a1a1a;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
}
QPushButton#stopButton:hover {
    background: #2a1010;
    border-color: #7a2020;
}
QPushButton#startButton {
    background: #001a14;
    color: #00dcc0;
    border: 1px solid #004a3a;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
}
QPushButton#startButton:hover {
    background: #00251c;
}
QPushButton#primaryButton {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #005a4a, stop:1 #004a3c);
    color: #00ffdd;
    border: 1px solid #007a60;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 700;
}
QPushButton#primaryButton:hover {
    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
        stop:0 #006a58, stop:1 #005a4a);
}
QPushButton#primaryButton:pressed {
    background: #003a2e;
}

/* ══ STATUS BAR ════════════════════════════ */
#appStatusBar {
    background: #060a0f;
    border-top: 1px solid #111c28;
}
#statusGreenDot {
    color: #2ecc71;
    font-size: 10px;
}
#statusBarText {
    font-size: 12px;
    color: #6a8a9a;
}
#statusBarMeta {
    font-size: 11px;
    color: #2a4a5a;
}

/* ══ SETTINGS ══════════════════════════════ */
#settingsSection {
    font-size: 12px;
    font-weight: 700;
    color: #00dcc0;
    letter-spacing: 0.5px;
    padding-top: 4px;
    border-bottom: 1px solid #0d2020;
    padding-bottom: 6px;
}
#settingsLabel {
    font-size: 13px;
    color: #8aaabb;
}
QCheckBox#toggleSwitch {
    spacing: 6px;
}
QCheckBox#toggleSwitch::indicator {
    width: 36px;
    height: 20px;
    border-radius: 10px;
    background: #1a2a38;
    border: 1px solid #2a3a4a;
}
QCheckBox#toggleSwitch::indicator:checked {
    background: #004a3a;
    border: 1px solid #00dcc0;
}
QSlider#settingsSlider::groove:horizontal {
    height: 4px;
    background: #1a2a38;
    border-radius: 2px;
}
QSlider#settingsSlider::handle:horizontal {
    width: 14px;
    height: 14px;
    margin: -5px 0;
    border-radius: 7px;
    background: #00dcc0;
}
QSlider#settingsSlider::sub-page:horizontal {
    background: #00dcc0;
    border-radius: 2px;
}
#sliderValue {
    font-size: 12px;
    color: #00dcc0;
    font-weight: 700;
}
QSpinBox#settingsSpinbox {
    background: #0d1118;
    border: 1px solid #1e2a38;
    border-radius: 6px;
    padding: 4px 8px;
    color: #8aaabb;
    min-width: 60px;
}
QSpinBox#settingsSpinbox:focus {
    border-color: #00dcc066;
}

/* ══ ABOUT PAGE ════════════════════════════ */
#aboutTitle {
    font-size: 26px;
    font-weight: 800;
    color: #d8e8f0;
    letter-spacing: 0.5px;
}
#aboutVersion {
    font-size: 13px;
    color: #3a6a7a;
}
#aboutDesc {
    font-size: 13px;
    color: #4a7a8a;
    line-height: 1.6;
}
#aboutGesture {
    font-size: 13px;
    font-weight: 600;
    color: #8aaabb;
}
#aboutApp {
    font-size: 13px;
    color: #4a7a6a;
}

/* ══ SCROLLBAR ═════════════════════════════ */
QScrollBar:vertical {
    background: #080c12;
    width: 6px;
    margin: 0;
}
QScrollBar::handle:vertical {
    background: #1e2a38;
    border-radius: 3px;
    min-height: 20px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
"""
