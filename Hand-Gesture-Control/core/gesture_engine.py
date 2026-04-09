"""
GestureEngine — Background thread that processes camera frames
and emits Qt signals for detected gestures, frames, and stats.
"""
import cv2
import time
import math
import platform
import subprocess
import numpy as np
from collections import deque

from PyQt6.QtCore import QThread, pyqtSignal, QObject
from PyQt6.QtGui import QPixmap, QImage
import mediapipe as mp

OS = platform.system()

# ─────────────────────────────────────────────
#  DETECT MEDIAPIPE API VERSION
# ─────────────────────────────────────────────
USE_NEW_API = False
mp_hands_legacy = None
mp_draw_util    = None
mp_draw_styles  = None

try:
    from mediapipe.tasks import python as mp_tasks
    from mediapipe.tasks.python import vision as mp_vision
    from mediapipe.tasks.python.vision import HandLandmarker, HandLandmarkerOptions, RunningMode
    import urllib.request, os as _os

    MODEL_PATH = "hand_landmarker.task"
    MODEL_URL  = ("https://storage.googleapis.com/mediapipe-models/"
                  "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task")
    if not _os.path.exists(MODEL_PATH):
        print("[GestureEngine] Downloading hand_landmarker.task (~26 MB)...")
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
        print("[GestureEngine] Model ready.")
    USE_NEW_API = True
except Exception:
    try:
        mp_hands_legacy = mp.solutions.hands
        mp_draw_util    = mp.solutions.drawing_utils
        mp_draw_styles  = mp.solutions.drawing_styles
    except Exception as e:
        print(f"[GestureEngine] MediaPipe init failed: {e}")


# ─────────────────────────────────────────────
#  LANDMARK INDICES
# ─────────────────────────────────────────────
WRIST       = 0
THUMB_TIP   = 4; THUMB_IP  = 3; THUMB_MCP   = 2
INDEX_TIP   = 8; INDEX_PIP = 6
MIDDLE_TIP  = 12; MIDDLE_PIP= 10
RING_TIP    = 16; RING_PIP  = 14
PINKY_TIP   = 20; PINKY_PIP = 18
FINGER_TIPS = [INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP]
FINGER_PIPS = [INDEX_PIP, MIDDLE_PIP, RING_PIP, PINKY_PIP]

HAND_CONNECTIONS = [
    (0,1),(1,2),(2,3),(3,4),
    (0,5),(5,6),(6,7),(7,8),
    (5,9),(9,10),(10,11),(11,12),
    (9,13),(13,14),(14,15),(15,16),
    (13,17),(17,18),(18,19),(19,20),(0,17),
]

# ─────────────────────────────────────────────
#  APP COMMANDS
# ─────────────────────────────────────────────
def _cmd(app):
    table = {
        "Linux": {
            "spotify":     ["spotify"],
            "brave":       ["brave-browser"],
            "chrome":      ["google-chrome"],
            "vscode":      ["code"],
            "chatgpt":     ["xdg-open", "https://chat.openai.com"],
            "claude":      ["xdg-open", "https://claude.ai"],
            "antigravity": ["xdg-open", "https://antigravity.ai"],
        },
        "Darwin": {
            "spotify":     ["open", "-a", "Spotify"],
            "brave":       ["open", "-a", "Brave Browser"],
            "chrome":      ["open", "-a", "Google Chrome"],
            "vscode":      ["open", "-a", "Visual Studio Code"],
            "chatgpt":     ["open", "https://chat.openai.com"],
            "claude":      ["open", "https://claude.ai"],
            "antigravity": ["open", "https://antigravity.ai"],
        },
        "Windows": {
            "spotify":     ["cmd", "/c", "start", "", "spotify:"],
            "brave":       ["cmd", "/c", "start", "", "brave"],
            "chrome":      ["cmd", "/c", "start", "", "chrome"],
            "vscode":      ["cmd", "/c", "start", "", "code"],
            "chatgpt":     ["cmd", "/c", "start", "", "https://chat.openai.com"],
            "claude":      ["cmd", "/c", "start", "", "https://claude.ai"],
            "antigravity": ["cmd", "/c", "start", "", "https://antigravity.ai"],
        },
    }
    return table.get(OS, table["Linux"]).get(app, [app])


APP_COMMANDS = {
    "wave":          (_cmd("spotify"),    "Spotify"),
    "thumbs_up":     (_cmd("brave"),      "Brave Browser"),
    "snap":          (_cmd("chrome"),     "Chrome"),
    "middle_finger": (_cmd("vscode"),     "VS Code"),
    "clap":          (
        [_cmd("chatgpt"), _cmd("claude"), _cmd("antigravity")],
        "ChatGPT + Claude + AntiGravity"
    ),
}


# ─────────────────────────────────────────────
#  LANDMARK WRAPPER
# ─────────────────────────────────────────────
class LM:
    def __init__(self, lm): self._lm = lm
    def __getitem__(self, i): return self._lm[i]


# ─────────────────────────────────────────────
#  GESTURE LOGIC
# ─────────────────────────────────────────────
def fingers_extended(lm):
    return [lm[t].y < lm[p].y for t, p in zip(FINGER_TIPS, FINGER_PIPS)]

def is_thumbs_up(lm):
    tip, mcp = lm[THUMB_TIP], lm[THUMB_MCP]
    return (tip.y < mcp.y - 0.05) and not any(fingers_extended(lm))

def is_middle_finger(lm):
    e = fingers_extended(lm)
    return e[1] and not e[0] and not e[2] and not e[3]

def is_snap_pose(lm):
    d = math.hypot(lm[THUMB_TIP].x - lm[MIDDLE_TIP].x,
                   lm[THUMB_TIP].y - lm[MIDDLE_TIP].y)
    e = fingers_extended(lm)
    return d < 0.06 and not e[2] and not e[3]

def classify_one_hand(lm):
    if is_middle_finger(lm): return "middle_finger"
    if is_thumbs_up(lm):     return "thumbs_up"
    if is_snap_pose(lm):     return "snap"
    return "none"


# ─────────────────────────────────────────────
#  OVERLAY DRAWING
# ─────────────────────────────────────────────
def draw_overlay(frame, gesture, hold_pct):
    h, w = frame.shape[:2]
    COLORS = {
        "wave":          (0, 220, 180),
        "thumbs_up":     (50, 200, 50),
        "snap":          (180, 80, 255),
        "middle_finger": (50, 50, 255),
        "clap":          (30, 165, 255),
        "none":          (60, 80, 100),
    }
    LABELS = {
        "wave":          "Wave  ->  Spotify",
        "thumbs_up":     "Thumbs Up  ->  Brave",
        "snap":          "Snap  ->  Chrome",
        "middle_finger": "Middle Finger  ->  VS Code",
        "clap":          "Clap  ->  ChatGPT / Claude / AntiGravity",
        "none":          "",
    }
    color = COLORS.get(gesture, COLORS["none"])
    label = LABELS.get(gesture, "")

    if label:
        # Bottom bar
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, h - 52), (w, h), (8, 12, 18), -1)
        cv2.addWeighted(overlay, 0.8, frame, 0.2, 0, frame)
        cv2.putText(frame, label, (16, h - 20),
                    cv2.FONT_HERSHEY_DUPLEX, 0.75, color, 2, cv2.LINE_AA)

        # Progress bar
        bw = int((w - 32) * hold_pct)
        cv2.rectangle(frame, (16, h - 48), (w - 16, h - 42), (20, 30, 40), -1)
        if bw > 0:
            cv2.rectangle(frame, (16, h - 48), (16 + bw, h - 42), color, -1)

    return frame

def draw_hand_new(frame, lm_list, h, w):
    pts = [(int(lm.x * w), int(lm.y * h)) for lm in lm_list]
    for a, b in HAND_CONNECTIONS:
        cv2.line(frame, pts[a], pts[b], (0, 180, 140), 2)
    for x, y in pts:
        cv2.circle(frame, (x, y), 5, (220, 255, 250), -1)
        cv2.circle(frame, (x, y), 5, (0, 140, 110), 1)


# ─────────────────────────────────────────────
#  ENGINE THREAD
# ─────────────────────────────────────────────
class GestureEngine(QThread):
    gesture_detected = pyqtSignal(str, str)     # gesture_key, app_name
    frame_ready      = pyqtSignal(QPixmap)
    stats_update     = pyqtSignal(float, str, bool)  # fps, gesture, cam_ok

    HOLD_FRAMES = 15
    COOLDOWN    = 3.0
    WAVE_THRESH = 3
    CLAP_THRESH = 0.15

    def __init__(self, parent=None):
        super().__init__(parent)
        self.running          = False
        self._last_launch     = {}
        self._last_gesture    = "none"
        self._hold_frames     = 0
        self._wrist_history   = deque(maxlen=20)
        self._clap_history    = deque(maxlen=30)

    # ── WAVE ──────────────────────────────────
    def _detect_wave(self, wx):
        self._wrist_history.append(wx)
        if len(self._wrist_history) < 5:
            return False
        recent, changes, prev = list(self._wrist_history)[-10:], 0, None
        for i in range(1, len(recent)):
            d = recent[i] - recent[i - 1]
            if abs(d) > 0.005:
                cur = "r" if d > 0 else "l"
                if prev and cur != prev: changes += 1
                prev = cur
        return changes >= self.WAVE_THRESH

    # ── CLAP ──────────────────────────────────
    def _detect_clap(self, wx1, wx2):
        self._clap_history.append(abs(wx1 - wx2))
        if len(self._clap_history) >= 10:
            r = list(self._clap_history)
            return max(r[:5]) > 0.35 and min(r[-5:]) < self.CLAP_THRESH
        return False

    # ── LAUNCH ────────────────────────────────
    def _launch(self, gesture):
        now = time.time()
        if now - self._last_launch.get(gesture, 0) < self.COOLDOWN:
            return
        self._last_launch[gesture] = now
        cmd, app_name = APP_COMMANDS.get(gesture, (None, ""))
        if not cmd:
            return
        use_shell = (OS == "Windows")
        if gesture == "clap":
            for c in cmd:
                try:
                    subprocess.Popen(c, shell=use_shell)
                    time.sleep(0.3)
                except Exception as e:
                    print(f"[Engine] Launch error: {e}")
        else:
            try:
                subprocess.Popen(cmd, shell=use_shell)
            except Exception as e:
                print(f"[Engine] Launch error: {e}")
        self.gesture_detected.emit(gesture, app_name)

    # ── FRAME TO PIXMAP ───────────────────────
    @staticmethod
    def _to_pixmap(frame):
        h, w, ch = frame.shape
        img = QImage(frame.data, w, h, ch * w, QImage.Format.Format_BGR888)
        return QPixmap.fromImage(img)

    # ── MAIN LOOP — NEW API ───────────────────
    def _run_new_api(self):
        options = HandLandmarkerOptions(
            base_options=mp_tasks.BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=0.6,
            min_hand_presence_confidence=0.6,
            min_tracking_confidence=0.5,
        )
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            self.stats_update.emit(0, "none", False)
            return
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        prev_time = time.time()

        with HandLandmarker.create_from_options(options) as detector:
            while self.running:
                ret, frame = cap.read()
                if not ret:
                    self.stats_update.emit(0, "none", False)
                    time.sleep(0.1)
                    continue

                frame   = cv2.flip(frame, 1)
                h, w    = frame.shape[:2]
                now_ms  = int(time.time() * 1000)
                rgb     = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_img  = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                result  = detector.detect_for_video(mp_img, now_ms)
                hands   = result.hand_landmarks

                current = "none"
                if hands:
                    if len(hands) == 2:
                        if self._detect_clap(hands[0][WRIST].x, hands[1][WRIST].x):
                            current = "clap"
                    else:
                        self._clap_history.clear()

                    if current == "none":
                        for lm_list in hands:
                            lm = LM(lm_list)
                            if self._detect_wave(lm[WRIST].x):
                                current = "wave"; break
                            g = classify_one_hand(lm)
                            if g != "none":
                                current = g; break

                    for lm_list in hands:
                        draw_hand_new(frame, lm_list, h, w)
                else:
                    self._clap_history.clear()

                self._update_hold(current, frame, h, w)

                now = time.time()
                fps = 1.0 / max(now - prev_time, 1e-5)
                prev_time = now
                self.stats_update.emit(fps, current, True)
                self.frame_ready.emit(self._to_pixmap(frame))

        cap.release()

    # ── MAIN LOOP — LEGACY API ────────────────
    def _run_legacy_api(self):
        hands_det = mp_hands_legacy.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.6,
        )
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            self.stats_update.emit(0, "none", False)
            return
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        prev_time = time.time()

        while self.running:
            ret, frame = cap.read()
            if not ret:
                self.stats_update.emit(0, "none", False)
                time.sleep(0.1)
                continue

            frame = cv2.flip(frame, 1)
            h, w  = frame.shape[:2]
            rgb   = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            res   = hands_det.process(rgb)

            current = "none"
            if res.multi_hand_landmarks:
                if len(res.multi_hand_landmarks) == 2:
                    wx1 = res.multi_hand_landmarks[0].landmark[WRIST].x
                    wx2 = res.multi_hand_landmarks[1].landmark[WRIST].x
                    if self._detect_clap(wx1, wx2):
                        current = "clap"
                else:
                    self._clap_history.clear()

                if current == "none":
                    for hand_lm in res.multi_hand_landmarks:
                        lm = LM(hand_lm.landmark)
                        if self._detect_wave(lm[WRIST].x):
                            current = "wave"; break
                        g = classify_one_hand(lm)
                        if g != "none":
                            current = g; break

                for hand_lm in res.multi_hand_landmarks:
                    mp_draw_util.draw_landmarks(
                        frame, hand_lm,
                        mp_hands_legacy.HAND_CONNECTIONS,
                        mp_draw_styles.get_default_hand_landmarks_style(),
                        mp_draw_styles.get_default_hand_connections_style(),
                    )
            else:
                self._clap_history.clear()

            self._update_hold(current, frame, h, w)

            now = time.time()
            fps = 1.0 / max(now - prev_time, 1e-5)
            prev_time = now
            self.stats_update.emit(fps, current, True)
            self.frame_ready.emit(self._to_pixmap(frame))

        cap.release()
        hands_det.close()

    def _update_hold(self, current, frame, h, w):
        if current == self._last_gesture and current != "none":
            self._hold_frames += 1
        else:
            self._hold_frames = 0
            self._last_gesture = current

        hold_pct = min(self._hold_frames / self.HOLD_FRAMES, 1.0)
        draw_overlay(frame, current, hold_pct)

        if self._hold_frames >= self.HOLD_FRAMES:
            self._launch(current)
            self._hold_frames = 0

    def run(self):
        self.running = True
        if USE_NEW_API:
            self._run_new_api()
        else:
            self._run_legacy_api()

    def stop(self):
        self.running = False
        self.wait(2000)
