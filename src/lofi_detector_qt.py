#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════╗
║   SampleBetter v2.0 — PySide6 Edition                 ║
║   Real-time Key & BPM Detector — Floating Overlay    ║
║   Brand Guidelines v1.0 — Precise · Minimal          ║
╚══════════════════════════════════════════════════════╝

Copyright (c) 2026 SampleBetter. All rights reserved.
Licensed under proprietary terms. See LICENSE for details.
"""

import sys, os, time, math, threading, queue, json, uuid, datetime
import logging, logging.handlers
import urllib.request, urllib.parse, urllib.error
from collections import deque
from pathlib import Path

import numpy as np
import soundfile as sf

# ─── Optional audio imports ────────────────────────────────────────────────
try:
    import pyaudiowpatch as pyaudio; HAS_WASAPI = True
except ImportError:
    try:
        import pyaudio; HAS_WASAPI = False
    except ImportError:
        pyaudio = None; HAS_WASAPI = False

try:
    import librosa; HAS_LIBROSA = True
except ImportError:
    HAS_LIBROSA = False

try:
    from pydub import AudioSegment; HAS_PYDUB = True
except ImportError:
    HAS_PYDUB = False

try:
    import sounddevice as sd; HAS_SD = True
except ImportError:
    HAS_SD = False

from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QFrame,
    QHBoxLayout, QVBoxLayout, QLineEdit, QSizePolicy,
    QMessageBox, QFileDialog, QGraphicsDropShadowEffect,
    QStackedWidget,
)
from PySide6.QtCore import (
    Qt, QTimer, QPoint, Signal, QObject, QSize,
)
from PySide6.QtGui import (
    QPainter, QColor, QFont, QFontDatabase, QPen, QBrush,
    QIcon, QPixmap, QPainterPath,
)


# ─── Resource path helper ──────────────────────────────────────────────────
def _res(rel: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel)


# ─── Config dir ────────────────────────────────────────────────────────────
def _config_dir() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home())) / "SampleBetter"
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support" / "SampleBetter"
    else:
        base = Path.home() / ".config" / "SampleBetter"
    base.mkdir(parents=True, exist_ok=True)
    return base


# ─── Logging setup ─────────────────────────────────────────────────────────
def _setup_logging() -> logging.Logger:
    log_path = _config_dir() / "samplebetter.log"
    fmt = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    handlers = [
        logging.handlers.RotatingFileHandler(
            log_path, maxBytes=2_000_000, backupCount=2, encoding="utf-8"
        ),
        logging.StreamHandler(sys.stdout),
    ]
    logging.basicConfig(level=logging.DEBUG, format=fmt, handlers=handlers)
    return logging.getLogger("SampleBetter")

log = _setup_logging()


# ─── App version + update constants ────────────────────────────────────────
APP_VERSION      = "2.0.0"
# UPDATE: host a plain text file at this URL containing just the latest version string (e.g. "2.1.0")
UPDATE_CHECK_URL = "https://getsamplebetter.com/latest_version.txt"

# ─── License + freemium constants ──────────────────────────────────────────
GUMROAD_PERMALINK  = "samplebetter"   # https://samplebetter.gumroad.com/l/samplebetter
FREE_TOTAL_LIMIT   = 15   # lifetime free sessions before upgrade required
FREE_WINDOW_HOURS  = 8    # hours between sessions (each session burns one of the 15)


# ═══════════════════════════════════════════════════════════════════════════
#  LICENSE MANAGER  (Gumroad validation + local caching)
# ═══════════════════════════════════════════════════════════════════════════

class LicenseManager:
    TIER_FREE = "free"
    TIER_PRO  = "pro"
    REVALIDATE_DAYS = 7

    def __init__(self):
        self._path = _config_dir() / "license.json"
        self._data = self._load()
        log.info(f"License tier on startup: {self.tier}")

    def _load(self) -> dict:
        try:
            if self._path.exists():
                return json.loads(self._path.read_text(encoding="utf-8"))
        except Exception as e:
            log.warning(f"Could not load license file: {e}")
        return {"tier": self.TIER_FREE, "key": "", "validated_at": 0,
                "machine_id": str(uuid.uuid4())}

    def _save(self):
        try:
            self._path.write_text(json.dumps(self._data, indent=2), encoding="utf-8")
        except Exception as e:
            log.error(f"Could not save license file: {e}")

    @property
    def tier(self) -> str:
        return self._data.get("tier", self.TIER_FREE)

    @property
    def is_pro(self) -> bool:
        return self.tier == self.TIER_PRO

    @property
    def license_key(self) -> str:
        return self._data.get("key", "")

    def activate(self, key: str) -> tuple:
        """Validate key against Gumroad. Returns (success, message)."""
        key = key.strip().upper()
        if not key:
            return False, "Please enter a license key."
        try:
            log.info(f"Activating license: {key[:8]}...")
            data = urllib.parse.urlencode({
                "product_permalink": GUMROAD_PERMALINK,
                "license_key":       key,
                "increment_uses_count": "false",
            }).encode()
            req = urllib.request.Request(
                "https://api.gumroad.com/v2/licenses/verify",
                data=data, method="POST"
            )
            req.add_header("Content-Type", "application/x-www-form-urlencoded")
            with urllib.request.urlopen(req, timeout=10) as resp:
                result = json.loads(resp.read().decode())
            if result.get("success"):
                self._data.update({
                    "tier": self.TIER_PRO,
                    "key":  key,
                    "validated_at": time.time(),
                })
                self._save()
                log.info("License activated successfully.")
                return True, "Pro activated — all features unlocked."
            else:
                msg = result.get("message", "Invalid license key.")
                log.warning(f"Activation failed: {msg}")
                return False, msg
        except urllib.error.URLError as e:
            log.error(f"Network error during activation: {e}")
            return False, "Could not connect. Check your internet and try again."
        except Exception as e:
            log.error(f"Unexpected activation error: {e}")
            return False, f"Activation error: {e}"

    def deactivate(self):
        machine_id = self._data.get("machine_id", str(uuid.uuid4()))
        self._data = {"tier": self.TIER_FREE, "key": "",
                      "validated_at": 0, "machine_id": machine_id}
        self._save()
        log.info("License deactivated.")

    def maybe_revalidate(self):
        """Background re-check if cached validation is older than REVALIDATE_DAYS."""
        if not self.is_pro or not self.license_key:
            return
        age_days = (time.time() - self._data.get("validated_at", 0)) / 86400
        if age_days > self.REVALIDATE_DAYS:
            threading.Thread(target=self._revalidate_bg, daemon=True).start()

    def _revalidate_bg(self):
        ok, msg = self.activate(self.license_key)
        if not ok and ("invalid" in msg.lower() or "not found" in msg.lower()):
            log.warning("Background revalidation: key invalid — downgrading to Free.")
            self.deactivate()


# ═══════════════════════════════════════════════════════════════════════════
#  USAGE LIMITER  (daily detection counter for Free tier)
# ═══════════════════════════════════════════════════════════════════════════

class UsageLimiter:
    """
    Lifetime bank of FREE_TOTAL_LIMIT sessions (default 15).
    Each session opens an 8-hour window — pressing Stop and re-pressing Detect
    within that window does NOT burn another session.
    Once all 15 are used the free tier is exhausted; upgrade required.
    """
    WINDOW_SECS = FREE_WINDOW_HOURS * 3600   # 8 h between sessions

    def __init__(self, license_mgr: LicenseManager):
        self._mgr  = license_mgr
        self._path = _config_dir() / "usage.json"
        self._data = self._load()

    def _load(self) -> dict:
        try:
            if self._path.exists():
                return json.loads(self._path.read_text(encoding="utf-8"))
        except Exception as e:
            log.warning(f"Could not load usage file: {e}")
        return {"detected_at": 0.0, "total_used": 0}

    def _save(self):
        try:
            self._path.write_text(json.dumps(self._data), encoding="utf-8")
        except Exception as e:
            log.error(f"Could not save usage file: {e}")

    def _last_detected_at(self) -> float:
        return float(self._data.get("detected_at", 0.0))

    @property
    def total_used(self) -> int:
        return int(self._data.get("total_used", 0))

    @property
    def sessions_remaining(self) -> int:
        return max(0, FREE_TOTAL_LIMIT - self.total_used)

    @property
    def _window_open(self) -> bool:
        """True if we're still inside the 8-hour window of the last session."""
        return (time.time() - self._last_detected_at()) < self.WINDOW_SECS

    @property
    def can_detect(self) -> bool:
        if self._mgr.is_pro:
            return True
        if self.sessions_remaining <= 0:
            return False          # lifetime bank exhausted
        return True               # window still open OR new session available

    def record_detection(self):
        """Burn one session from the lifetime bank. No-op if window still open."""
        if self._mgr.is_pro:
            return
        if self._window_open:
            return                # same 8-h window — don't double-count
        self._data["detected_at"] = time.time()
        self._data["total_used"]  = self.total_used + 1
        self._save()
        log.debug(f"Free session recorded: {self.total_used}/{FREE_TOTAL_LIMIT} used")

    def hours_until_next(self) -> float:
        """Hours until the current 8-h cooldown expires (0 if window already expired)."""
        elapsed = time.time() - self._last_detected_at()
        return max(0.0, (self.WINDOW_SECS - elapsed) / 3600)


# ═══════════════════════════════════════════════════════════════════════════
#  UPDATE CHECKER  (background, non-blocking)
# ═══════════════════════════════════════════════════════════════════════════

class UpdateChecker(QObject):
    """Checks for a newer version in the background and emits a signal if found."""
    update_available = Signal(str)   # emits the new version string

    def check_async(self):
        threading.Thread(target=self._check, daemon=True).start()

    def _check(self):
        try:
            req = urllib.request.Request(UPDATE_CHECK_URL,
                headers={"User-Agent": f"SampleBetter/{APP_VERSION}"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                latest = resp.read().decode().strip()
            if self._is_newer(latest, APP_VERSION):
                log.info(f"Update available: {latest} (current: {APP_VERSION})")
                self.update_available.emit(latest)
            else:
                log.debug(f"App is up to date ({APP_VERSION})")
        except Exception as e:
            log.debug(f"Update check skipped: {e}")

    @staticmethod
    def _is_newer(remote: str, local: str) -> bool:
        try:
            r = tuple(int(x) for x in remote.split("."))
            l = tuple(int(x) for x in local.split("."))
            return r > l
        except Exception:
            return False


# ─── Audio constants ───────────────────────────────────────────────────────
SAMPLE_RATE   = 44100
CHUNK         = 4096
ANALYSIS_SECS = 20    # larger rolling window = far more accurate key + BPM detection
ANALYSIS_INT  = 2.0   # run analysis every 2 s (same cadence, better data)
MIN_ANALYSIS  = 5     # wait for at least 5 s of audio before first pass

# ─── Music theory ──────────────────────────────────────────────────────────
NOTE_NAMES    = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
MAJOR_PROFILE = np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88])
MINOR_PROFILE = np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])

# ─── SampleBetter brand palette ────────────────────────────────────────────
BG       = "#0C0C0C"
SURF1    = "#141414"
SURF2    = "#1C1C1C"
SURF3    = "#252525"
BORDER   = "#2E2E2E"
BORD_SUB = "#1E1E1E"
TEXT1    = "#FFFFFF"
TEXT2    = "#A0A0A0"
TEXT3    = "#5A5A5A"
TEAL     = "#00D4B1"
TEAL_DIM = "#005044"
TEAL_BG  = "#0A1F1C"
SUCCESS  = "#22C55E"
WARNING  = "#F59E0B"
ERROR    = "#EF4444"
INFO     = "#3B82F6"


# ═══════════════════════════════════════════════════════════════════════════
#  KEY + BPM ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════

def detect_key(y: np.ndarray, sr: int) -> str:
    """
    Krumhansl-Kessler key detection with improved accuracy:
    - High-margin harmonic separation removes percussion/noise
    - Blends chroma_cqt (precise) + chroma_cens (smoothed/noise-resilient)
    - Uses median across frames instead of mean — robust to transient spikes
    """
    if not HAS_LIBROSA or len(y) < sr * 3:
        return "N/A"
    try:
        # Isolate harmonic content aggressively — removes drums and noise
        y_harm = librosa.effects.harmonic(y, margin=8)

        # CQT chroma — fine-grained pitch accuracy
        cqt = librosa.feature.chroma_cqt(y=y_harm, sr=sr, bins_per_octave=36)
        # CENS chroma — energy-normalised, smoothed; very robust to timing noise
        cens = librosa.feature.chroma_cens(y=y_harm, sr=sr, bins_per_octave=36)

        # Median over time (not mean) — ignores outlier frames from transients
        cm_cqt  = np.median(cqt,  axis=1)
        cm_cens = np.median(cens, axis=1)

        # Blend: CQT for pitch accuracy, CENS for noise resilience
        cm = 0.6 * cm_cqt + 0.4 * cm_cens
        cm = cm / (cm.sum() + 1e-9)

        best_r, best_key = -np.inf, "C Major"
        for i, note in enumerate(NOTE_NAMES):
            maj = np.roll(MAJOR_PROFILE, i);  maj = maj / maj.sum()
            r   = float(np.corrcoef(cm, maj)[0, 1])
            if r > best_r: best_r, best_key = r, f"{note} Major"
            mn  = np.roll(MINOR_PROFILE, i);  mn  = mn  / mn.sum()
            r   = float(np.corrcoef(cm, mn)[0, 1])
            if r > best_r: best_r, best_key = r, f"{note} Minor"
        return best_key
    except Exception as e:
        log.debug(f"detect_key error: {e}")
        return "N/A"


def detect_bpm(y: np.ndarray, sr: int) -> float:
    """
    High-accuracy BPM detection:
    - Percussive separation focuses analysis on rhythmic content
    - Two independent methods (beat_track + onset-based tempo)
    - Cross-validates results and resolves half/double-tempo errors
    - Constrains to 60-160 BPM range typical for lofi/hip-hop/electronic
    """
    if not HAS_LIBROSA or len(y) < sr * 4:
        return 0.0
    try:
        # Isolate percussive layer — gives beat tracker a clean signal
        y_perc = librosa.effects.percussive(y, margin=4)

        # Method 1: librosa beat tracker
        t1, _ = librosa.beat.beat_track(y=y_perc, sr=sr, trim=False)
        t1 = float(np.atleast_1d(t1)[0])

        # Method 2: onset-strength autocorrelation (more stable for slower tempos)
        onset_env = librosa.onset.onset_strength(y=y_perc, sr=sr, aggregate=np.median)
        t2 = float(np.atleast_1d(
            librosa.feature.tempo(onset_envelope=onset_env, sr=sr))[0])

        candidates = []
        for t in (t1, t2):
            if t <= 0:
                continue
            candidates.append(t)
            # Include half/double variants to resolve tempo octave errors
            if 20 < t / 2 < 300:
                candidates.append(t / 2)
            if 20 < t * 2 < 300:
                candidates.append(t * 2)

        if not candidates:
            return 0.0

        # If the two methods agree within 5% — high confidence, use their average
        if t1 > 0 and t2 > 0 and abs(t1 - t2) / max(t1, t2) < 0.05:
            best = (t1 + t2) / 2.0
        else:
            # Pick candidate closest to the sweet spot for lofi/hip-hop (70-100 BPM)
            # while still allowing 60-160 range
            SWEET_SPOT = 85.0
            in_range = [c for c in candidates if 60 <= c <= 160]
            pool = in_range if in_range else candidates
            pool.sort(key=lambda x: abs(x - SWEET_SPOT))
            best = pool[0]

        return round(best, 1) if 20 < best < 300 else 0.0
    except Exception as e:
        log.debug(f"detect_bpm error: {e}")
        return 0.0


# ═══════════════════════════════════════════════════════════════════════════
#  AUDIO ENGINE
# ═══════════════════════════════════════════════════════════════════════════

class AudioSignals(QObject):
    """Qt signals — bridges audio thread → UI thread safely."""
    level  = Signal(float)
    result = Signal(str, float)   # key, bpm


class AudioEngine:
    def __init__(self, signals: AudioSignals):
        self.signals      = signals
        self.p            = None
        self.stream       = None
        self.running      = False
        self.sr           = SAMPLE_RATE
        self.channels     = 2
        self._dev_info    = None
        self._dtype       = np.float32
        maxlen            = int(SAMPLE_RATE * ANALYSIS_SECS)
        self.ana_buf      = deque(maxlen=maxlen)
        self._last_ana    = 0.0
        self._ana_running = False
        # Recording
        self.is_recording = False
        self.rec_buf      = []

    def _find_device(self):
        if HAS_WASAPI:
            try:
                wasapi      = self.p.get_host_api_info_by_type(pyaudio.paWASAPI)
                default_spk = self.p.get_device_info_by_index(wasapi["defaultOutputDevice"])
                spk_name    = default_spk.get("name", "")
                first_lb    = None
                for lb in self.p.get_loopback_device_info_generator():
                    if first_lb is None: first_lb = lb
                    if spk_name and spk_name in lb.get("name", ""): return lb
                if first_lb: return first_lb
            except Exception:
                pass
        try:
            return self.p.get_default_input_device_info()
        except Exception:
            return None

    def start(self):
        if pyaudio is None:
            raise RuntimeError("PyAudio not found.\nInstall: pip install pyaudiowpatch")
        if not HAS_LIBROSA:
            raise RuntimeError("librosa not found.\nInstall: pip install librosa")
        self.p  = pyaudio.PyAudio()
        dev     = self._find_device()
        if dev is None:
            raise RuntimeError("No audio device found.")
        self._dev_info = dev
        self.sr        = int(dev.get("defaultSampleRate", SAMPLE_RATE))
        ch             = dev.get("maxInputChannels", 2)
        self.channels  = ch if ch > 0 else 2
        last_err = None
        for pa_fmt, np_dtype in ((pyaudio.paFloat32, np.float32), (pyaudio.paInt16, np.int16)):
            try:
                self.stream = self.p.open(
                    format=pa_fmt, channels=self.channels, rate=self.sr,
                    frames_per_buffer=CHUNK, input=True,
                    input_device_index=dev["index"], stream_callback=self._cb)
                self._dtype  = np_dtype
                self.running = True
                self.stream.start_stream()
                return
            except Exception as e:
                last_err = e
                try: self.stream.close()
                except Exception: pass
                self.stream = None
        raise RuntimeError(f"Couldn't open audio stream.\n{last_err}")

    def stop(self):
        self.running = False
        if self.stream:
            try: self.stream.stop_stream(); self.stream.close()
            except Exception: pass
            self.stream = None
        if self.p:
            try: self.p.terminate()
            except Exception: pass
            self.p = None

    def _cb(self, in_data, frame_count, time_info, status):
        if not self.running:
            return (None, pyaudio.paComplete)
        raw = np.frombuffer(in_data, dtype=self._dtype).copy()
        if self._dtype == np.int16:
            raw = raw.astype(np.float32) / 32768.0
        rms   = float(np.sqrt(np.mean(raw ** 2)))
        level = min(1.0, rms * 12)
        self.signals.level.emit(level)
        if self.channels > 1:
            frames = raw.reshape(-1, self.channels)
            mono   = frames.mean(axis=1)
        else:
            frames = raw.reshape(-1, 1)
            mono   = raw
        self.ana_buf.extend(mono)
        if self.is_recording:
            self.rec_buf.append(frames.copy())
        now = time.time()
        if (not self._ana_running and
                (now - self._last_ana) >= ANALYSIS_INT and
                len(self.ana_buf) >= self.sr * MIN_ANALYSIS):
            self._last_ana    = now
            self._ana_running = True
            buf_copy = np.array(self.ana_buf, dtype=np.float32)
            threading.Thread(target=self._analyse, args=(buf_copy, self.sr), daemon=True).start()
        return (None, pyaudio.paContinue)

    def _analyse(self, audio, sr):
        key = detect_key(audio, sr)
        bpm = detect_bpm(audio, sr)
        self.signals.result.emit(key, bpm)
        self._ana_running = False

    @property
    def device_name(self):
        if self._dev_info:
            return self._dev_info.get("name", "Unknown")[:32]
        return "No device"


# ═══════════════════════════════════════════════════════════════════════════
#  BRAND UI WIDGETS
# ═══════════════════════════════════════════════════════════════════════════

class WaveformWidget(QWidget):
    """Animated spectrum bars — QPainter, anti-aliased, brand teal. Centered symmetric style.
    Bars react to real audio level: fast attack, gradual per-bar decay (spectrum-analyzer feel).
    """
    BARS = 38

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(48)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._active = False
        self._rec    = False
        self._level  = 0.0
        n = self.BARS
        # Per-bar smoothed levels — each bar decays independently
        self._bar_lvl = [0.0] * n
        # Fixed per-bar sensitivity (sine-based variation + center emphasis)
        # so bars move differently even from the same RMS level, simulating bands
        self._bar_sens = [
            (0.65 + 0.35 * math.sin(i * 1.7 + 0.5)) *
            (1.0 - 0.20 * abs(i - n / 2) / (n / 2))
            for i in range(n)
        ]

    def set_state(self, active: bool, recording: bool, level: float = 0.0):
        self._active = active
        self._rec    = recording
        self._level  = level
        if active and level > 0.003:
            for i in range(self.BARS):
                target = level * self._bar_sens[i]
                # Fast attack — bar jumps up immediately if audio is louder
                if target > self._bar_lvl[i]:
                    self._bar_lvl[i] = target

    def tick(self):
        # Decay: bars fall back smoothly each animation frame (33 ms)
        decay = 0.78 if self._active else 0.85
        for i in range(self.BARS):
            self._bar_lvl[i] *= decay
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        # Always draw background first — even on early return
        p.fillRect(0, 0, w, h, QColor(SURF1))

        n   = self.BARS
        gap = 2
        # Float bar width so bars fill the full widget width — no trailing gap
        bw  = max(3.0, (w - (n - 1) * gap) / n)
        cy  = h // 2   # center line for symmetric bars

        col = QColor(ERROR if self._rec else (TEAL if self._active else BORDER))

        for i in range(n):
            x0 = i * (bw + gap)
            # Minimum idle floor so bars are always visible
            ht = max(0.05 if self._active else 0.08, min(1.0, self._bar_lvl[i]))
            bar_h = max(3, int(ht * (h - 6)))
            y0    = cy - bar_h // 2
            path  = QPainterPath()
            path.addRoundedRect(x0, y0, bw, bar_h, 1, 1)
            # Taper opacity toward edges for a natural look
            opacity = 0.45 + 0.55 * (1.0 - abs(i - n / 2) / (n / 2))
            c = QColor(col)
            c.setAlphaF(opacity)
            p.fillPath(path, c)


class VUMeter(QWidget):
    """Segmented level meter — teal / warning / error gradient."""
    BARS = 20

    def __init__(self, orient: str = "horizontal", parent=None):
        super().__init__(parent)
        self._orient = orient
        self._level  = 0.0
        if orient == "horizontal":
            self.setFixedHeight(8)
        else:
            self.setFixedWidth(20)

    def set_level(self, v: float):
        self._level = max(0.0, min(1.0, v))
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        w, h = self.width(), self.height()
        n   = self.BARS
        gap = 2
        act = int(self._level * n)

        if self._orient == "vertical":
            bh = max(2, (h - n * gap) // n)
            for i in range(n):
                y1 = h - i * (bh + gap)
                y0 = y1 - bh
                pct = i / n
                col = QColor(TEAL if pct < 0.70 else (WARNING if pct < 0.85 else ERROR)) if i < act else QColor(BORDER)
                p.fillRect(1, y0, w - 2, bh, col)
        else:
            bw = max(3, (w - n * gap) // n)
            for i in range(n):
                x0  = i * (bw + gap)
                pct = i / n
                col = QColor(TEAL if pct < 0.70 else (WARNING if pct < 0.85 else ERROR)) if i < act else QColor(BORDER)
                p.fillRect(x0, 1, bw, h - 2, col)


class BrandButton(QPushButton):
    """
    SampleBetter brand button — CSS-only hover/active states.
    No QGraphicsDropShadowEffect: drop shadows bleed outside the translucent
    window bounds on Windows and show as visible shadows on the desktop.
    Hover feedback is achieved through border brightness + background shift.
    Variants: primary | default | danger | ghost
    """
    _V = {
        "primary": dict(
            idle  =f"background:{TEAL};color:{BG};border:2px solid {TEAL};",
            hover =f"background:#26D9BB;color:{BG};border:2px solid #80FFE8;",
            active=f"background:{TEAL_BG};color:{TEAL};border:2px solid {TEAL};",
        ),
        "default": dict(
            idle  =f"background:{SURF2};color:{TEXT2};border:1px solid {BORDER};",
            hover =f"background:{SURF3};color:{TEXT1};border:1px solid #686868;",
            active=f"background:{SURF2};color:{TEXT1};border:1px solid {TEAL};",
        ),
        "danger": dict(
            idle  =f"background:{SURF2};color:{ERROR};border:1px solid {ERROR};",
            hover =f"background:#2A1010;color:#FF8080;border:1px solid #FF8080;",
            active=f"background:#7F1D1D;color:{TEXT1};border:1px solid {ERROR};",
        ),
        "ghost": dict(
            idle  =f"background:transparent;color:{TEXT2};border:1px solid {BORDER};",
            hover =f"background:{SURF2};color:{TEAL};border:1px solid {TEAL};",
            active=f"background:{TEAL_BG};color:{TEAL};border:1px solid {TEAL};",
        ),
    }
    _BASE = (
        "QPushButton{{"
        "border-radius:5px;"
        "font-family:'Space Grotesk','Segoe UI';"
        "font-weight:bold;font-size:9pt;"
        "padding:{pad}px 14px;"
        "{css}"
        "}}"
    )

    def __init__(self, text: str, variant: str = "default", pad: int = 6, parent=None):
        super().__init__(text, parent)
        self._variant = variant
        self._pad     = pad
        self._active  = False
        v = self._V.get(variant, self._V["default"])
        self._css_idle   = v["idle"]
        self._css_hover  = v["hover"]
        self._css_active = v["active"]
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._refresh("idle")

    def _refresh(self, state: str):
        css = getattr(self, f"_css_{state}", self._css_idle)
        self.setStyleSheet(self._BASE.format(pad=self._pad, css=css))

    def enterEvent(self, e):
        if not self._active:
            self._refresh("hover")
        super().enterEvent(e)

    def leaveEvent(self, e):
        if not self._active:
            self._refresh("idle")
        super().leaveEvent(e)

    def set_active(self, on: bool):
        self._active = on
        self._refresh("active" if on else "idle")

    def set_text(self, text: str):
        self.setText(text)


class WaveformTrimmer(QWidget):
    """
    Recorded audio waveform preview with draggable trim handles + playback.
    Drag the left/right teal handles to set in/out points before saving.
    PLAY button plays only the trim region; moving playhead shows position.
    """
    HANDLE_W   = 6
    HANDLE_HIT = 14

    playback_ended   = Signal()
    playback_started = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(86)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMouseTracking(True)
        self._peaks      = np.array([])
        self._total_secs = 0.0
        self._trim_l     = 0.0
        self._trim_r     = 1.0
        self._dragging   = None
        # Playback state
        self._audio           = None   # raw np array (N, channels)
        self._audio_sr        = 44100
        self._playhead        = -1.0   # 0-1 ratio; negative = not playing
        self._play_start      = 0.0
        self._play_dur        = 0.0
        self._play_start_ratio = 0.0   # snapshot: where playback began (ratio)
        self._play_end_ratio   = 1.0   # snapshot: where playback ends (ratio)
        self._play_timer      = QTimer(self)
        self._play_timer.timeout.connect(self._update_playhead)
        # Scrubbing state
        self._scrubbing      = False
        self._scrub_ratio    = 0.0
        # Loop state
        self._loop           = False

    # ── public API ──────────────────────────────────────────────────────────

    def load(self, rec_buf: list, sr: int, channels: int):
        if not rec_buf:
            self._peaks = np.array([])
            self.update()
            return
        try:
            audio = np.vstack(rec_buf)
            if channels > 1:
                mono = audio.mean(axis=1)
            else:
                mono = audio[:, 0] if audio.ndim == 2 else audio.ravel()
            self._total_secs = len(mono) / sr
            # Use widget width to decide bin count — avoids sub-pixel bars
            N   = max(200, min(900, self.width() or 800))
            hop = max(1, len(mono) // N)
            raw = np.array([
                float(np.max(np.abs(mono[i:i + hop])))
                for i in range(0, len(mono) - hop + 1, hop)
            ])
            # Normalize 0→1 so waveform fills the widget regardless of volume
            mx = float(raw.max()) if len(raw) and raw.max() > 1e-9 else 1.0
            self._peaks = raw / mx
            self._trim_l = 0.0
            self._trim_r = 1.0
        except Exception as exc:
            log.error(f"WaveformTrimmer.load error: {exc}")
            self._peaks = np.array([])
        self.update()

    @property
    def trim_l(self): return self._trim_l

    @property
    def trim_r(self): return self._trim_r

    @property
    def total_secs(self): return self._total_secs

    @property
    def is_playing(self): return self._playhead >= 0.0

    # ── playback ─────────────────────────────────────────────────────────────

    def set_audio(self, audio: np.ndarray, sr: int):
        """Store the raw multi-channel audio so play_trim() can slice it."""
        self._audio    = audio
        self._audio_sr = sr

    def set_loop(self, on: bool):
        """
        Enable or disable looping. If currently playing, restarts playback so
        sounddevice picks up the loop flag immediately — no Python-level gap.
        """
        self._loop = on
        if self.is_playing:
            self.play_trim(from_ratio=self._playhead)

    def play_trim(self, from_ratio: float = None) -> bool:
        """
        Start playing the trim region, optionally from a specific position.
        from_ratio — 0-1 waveform position; defaults to trim_l (start of trim).
        Returns False if playback unavailable.
        """
        if not HAS_SD or self._audio is None or len(self._audio) == 0:
            return False
        if from_ratio is None:
            from_ratio = self._trim_l
        from_ratio = max(self._trim_l, min(self._trim_r, from_ratio))
        total = len(self._audio)
        s = int(total * from_ratio)
        e = int(total * self._trim_r)
        if e <= s:
            return False
        chunk = self._audio[s:e]
        if chunk.dtype != np.float32:
            chunk = chunk.astype(np.float32)
        try:
            sd.play(chunk, self._audio_sr, loop=self._loop)
        except Exception as exc:
            log.error(f"WaveformTrimmer.play_trim: {exc}")
            return False
        self._play_start       = time.time()
        self._play_dur         = len(chunk) / max(1, self._audio_sr)
        self._play_start_ratio = from_ratio
        self._play_end_ratio   = self._trim_r   # frozen — immune to handle drags
        self._playhead         = from_ratio
        self._play_timer.start(16)   # ~60fps for smooth scrub line
        self.playback_started.emit()
        return True

    def stop_playback(self):
        """Stop any active playback and reset the playhead."""
        self._play_timer.stop()
        if HAS_SD:
            try: sd.stop()
            except Exception: pass
        self._playhead = -1.0
        self.update()
        self.playback_ended.emit()

    def _update_playhead(self):
        elapsed  = time.time() - self._play_start
        dur      = max(1e-9, self._play_dur)
        if self._loop:
            loop_elapsed = elapsed % dur
            progress     = loop_elapsed / dur
        else:
            if elapsed >= dur:
                self.stop_playback()
                return
            progress = elapsed / dur

        # Position within the originally-played chunk (frozen ratios = immune
        # to handle drags skewing the calculation)
        self._playhead = (self._play_start_ratio +
                          progress * (self._play_end_ratio - self._play_start_ratio))

        # ── Live trim boundary checks — honour handle moves during playback ──
        # Right handle dragged left past playhead → stop / loop from new trim_l
        if self._playhead >= self._trim_r:
            if self._loop:
                self.play_trim(from_ratio=self._trim_l)   # restart with new range
            else:
                self.stop_playback()
            return
        # Left handle dragged right past playhead → same treatment
        if self._playhead < self._trim_l:
            if self._loop:
                self.play_trim(from_ratio=self._trim_l)
            else:
                self.stop_playback()
            return

        self.update()

    # ── painting ─────────────────────────────────────────────────────────────

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h    = self.width(), self.height()
        LABEL_H = 18
        plot_h  = h - LABEL_H

        # ── Backgrounds — always drawn so widget is never invisible ──────────
        p.fillRect(0, 0, w, plot_h, QColor(SURF2))
        p.fillRect(0, plot_h, w, LABEL_H, QColor(SURF1))

        # ── Empty state ──────────────────────────────────────────────────────
        if not len(self._peaks):
            p.setPen(QColor(TEXT3))
            p.setFont(QFont("Segoe UI,Inter", 8))
            p.drawText(0, 0, w, plot_h,
                       Qt.AlignmentFlag.AlignCenter, "No audio captured")
            return

        # ── Waveform bars ────────────────────────────────────────────────────
        n     = len(self._peaks)
        bar_w = max(1.0, w / n)
        mid   = plot_h // 2
        max_h = plot_h - 8   # leave 4px margin top + bottom

        for i, peak in enumerate(self._peaks):
            ratio = i / n
            x     = ratio * w
            # peak is already 0→1 (normalized in load()); min bar height = 3px
            bh    = max(3, int(peak * max_h))
            in_trim = self._trim_l <= ratio <= self._trim_r
            col   = QColor(TEAL) if in_trim else QColor(TEXT3)
            col.setAlpha(210 if in_trim else 60)
            p.fillRect(int(x), mid - bh // 2, max(1, int(bar_w)), bh, col)

        # ── Dimmed overlay outside trim region ───────────────────────────────
        ov = QColor(BG)
        ov.setAlpha(160)
        lx = int(self._trim_l * w)
        rx = int(self._trim_r * w)
        if lx > 0: p.fillRect(0,  0, lx,     plot_h, ov)
        if rx < w: p.fillRect(rx, 0, w - rx, plot_h, ov)

        # ── Trim handles ─────────────────────────────────────────────────────
        for ratio in (self._trim_l, self._trim_r):
            hx = int(ratio * w) - self.HANDLE_W // 2
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(TEAL))
            p.drawRect(hx, 0, self.HANDLE_W, plot_h)
            # grip notch
            p.setBrush(QColor(BG))
            cy = plot_h // 2
            p.drawEllipse(hx + self.HANDLE_W // 2 - 3, cy - 3, 6, 6)

        # ── Playhead line ────────────────────────────────────────────────────
        if 0.0 <= self._playhead <= 1.0:
            px = int(self._playhead * w)
            ph_pen = QPen(QColor(TEXT1))
            ph_pen.setWidth(2)
            p.setPen(ph_pen)
            p.drawLine(px, 0, px, plot_h - 1)
            # Small triangle marker at top
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(TEXT1))
            tri = QPainterPath()
            tri.moveTo(px - 5, 0)
            tri.lineTo(px + 5, 0)
            tri.lineTo(px,     7)
            tri.closeSubpath()
            p.fillPath(tri, QColor(TEXT1))

        # ── Time label strip ─────────────────────────────────────────────────
        tf = QFont("JetBrains Mono,Consolas", 7)
        p.setFont(tf)

        def fmt(s):
            m = int(s // 60); sec = s % 60
            return f"{m}:{sec:04.1f}"

        sel = self._total_secs * (self._trim_r - self._trim_l)
        p.setPen(QColor(TEXT3))
        p.drawText(6, plot_h, w // 3, LABEL_H,
                   Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                   fmt(self._total_secs * self._trim_l))
        p.setPen(QColor(TEAL))
        p.drawText(0, plot_h, w, LABEL_H,
                   Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignHCenter,
                   f"{sel:.1f}s selected")
        p.setPen(QColor(TEXT3))
        p.drawText(0, plot_h, w - 6, LABEL_H,
                   Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight,
                   fmt(self._total_secs * self._trim_r))

    # ── mouse interaction ────────────────────────────────────────────────────

    def _x_ratio(self, x): return max(0.0, min(1.0, x / max(1, self.width())))

    def _near(self, x):
        lx = self._trim_l * self.width()
        rx = self._trim_r * self.width()
        if abs(x - lx) <= self.HANDLE_HIT: return "left"
        if abs(x - rx) <= self.HANDLE_HIT: return "right"
        return None

    def _scrub_to(self, x: float):
        """Move the playhead to cursor position, clamped to trim region."""
        ratio = max(self._trim_l, min(self._trim_r, self._x_ratio(x)))
        self._scrub_ratio = ratio
        self._playhead    = ratio
        # Halt active playback while dragging so audio doesn't stutter
        if self.is_playing:
            self._play_timer.stop()
            if HAS_SD:
                try: sd.stop()
                except Exception: pass
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            near = self._near(e.position().x())
            if near:
                self._dragging = near           # trim handle drag
            else:
                self._scrubbing = True          # waveform scrub
                self._scrub_to(e.position().x())

    def mouseMoveEvent(self, e):
        x    = e.position().x()
        near = self._near(x)
        if self._dragging or near:
            self.setCursor(Qt.CursorShape.SizeHorCursor)
        elif self._scrubbing:
            self.setCursor(Qt.CursorShape.SizeHorCursor)
        else:
            self.setCursor(Qt.CursorShape.ArrowCursor)

        if self._dragging:
            r = self._x_ratio(x)
            if self._dragging == "left":
                self._trim_l = min(r, self._trim_r - 0.02)
            else:
                self._trim_r = max(r, self._trim_l + 0.02)
            self.update()
        elif self._scrubbing:
            self._scrub_to(x)

    def mouseReleaseEvent(self, e):
        if self._dragging:
            was_playing = self.is_playing
            ph          = self._playhead          # capture before clearing drag
            self._dragging = None
            if was_playing:
                # Restart playback so the new trim boundaries (expanded or
                # contracted) are picked up immediately.  Clamp ph to the
                # current trim range so we never start outside it.
                restart_from = max(self._trim_l, min(self._trim_r, ph))
                self.play_trim(from_ratio=restart_from)
        elif self._scrubbing:
            self._scrubbing = False
            # Start (or resume) playback from scrub position
            if self._audio is not None and HAS_SD:
                self.play_trim(from_ratio=self._scrub_ratio)


class DisplayCard(QFrame):
    """KEY or BPM card — dark surface, teal readout, clickable lock."""
    clicked = Signal()

    def __init__(self, label: str, parent=None):
        super().__init__(parent)
        self.setObjectName("DisplayCard")
        self._locked = False
        self._border_col = BORDER
        self._update_style()
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(90)   # prevent Qt from squeezing card until text clips

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(0)

        head = QHBoxLayout()
        head.setContentsMargins(0, 0, 0, 0)
        self._lbl_tag = QLabel(label)
        self._lbl_tag.setStyleSheet(
            f"color:{TEXT3};font-size:7pt;font-weight:bold;"
            f"font-family:'JetBrains Mono','Consolas';letter-spacing:2px;")
        head.addWidget(self._lbl_tag)
        head.addStretch()
        self._lock_lbl = QLabel("LOCK")
        self._lock_lbl.setStyleSheet(f"color:{TEXT3};font-size:7pt;font-family:'Inter','Segoe UI';letter-spacing:1px;")
        self._lock_lbl.hide()
        head.addWidget(self._lock_lbl)
        layout.addLayout(head)

        self._value_lbl = QLabel("--")
        self._value_lbl.setStyleSheet(
            f"color:{TEXT3};font-size:26pt;font-weight:bold;"
            f"font-family:'Space Grotesk','Segoe UI','Arial';letter-spacing:-1px;")
        self._value_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(self._value_lbl)

        self._sub_lbl = QLabel("")
        self._sub_lbl.setStyleSheet(
            f"color:{TEXT3};font-size:8pt;"
            f"font-family:'Space Grotesk','Segoe UI','Arial';letter-spacing:1px;")
        layout.addWidget(self._sub_lbl)

    def _update_style(self):
        self.setStyleSheet(
            f"#DisplayCard{{background:{SURF1};"
            f"border:1px solid {self._border_col};"
            f"border-radius:6px;}}"
            f"#DisplayCard QLabel{{background:transparent;}}")

    def set_value(self, text: str):
        self._value_lbl.setText(text)

    def set_subtitle(self, text: str):
        self._sub_lbl.setText(text)

    def set_value_color(self, color: str):
        self._value_lbl.setStyleSheet(
            f"color:{color};font-size:26pt;font-weight:bold;"
            f"font-family:'Space Grotesk','Segoe UI','Arial';letter-spacing:-1px;")

    def set_border(self, color: str):
        self._border_col = color
        self._update_style()

    def set_locked(self, locked: bool):
        self._locked = locked
        col = TEAL if locked else TEXT3
        self._lbl_tag.setStyleSheet(f"color:{col};font-size:7pt;font-weight:bold;font-family:'Inter','Segoe UI';letter-spacing:2px;")
        if locked:
            self._lock_lbl.setStyleSheet(f"color:{TEAL};font-size:7pt;font-family:'Inter','Segoe UI';letter-spacing:1px;")
            self._lock_lbl.show()
        else:
            self._lock_lbl.hide()
        self.set_border(TEAL_DIM if locked else BORDER)

    def mousePressEvent(self, e):
        self.clicked.emit()
        super().mousePressEvent(e)


# ═══════════════════════════════════════════════════════════════════════════
#  ACTIVATION DIALOG
# ═══════════════════════════════════════════════════════════════════════════

class ActivationDialog(QWidget):
    """Gumroad license key entry dialog."""
    activated = Signal()

    def __init__(self, license_mgr: LicenseManager, parent=None):
        super().__init__(parent,
            Qt.WindowType.Dialog | Qt.WindowType.WindowStaysOnTopHint)
        self._mgr = license_mgr
        self.setWindowTitle("Activate SampleBetter Pro")
        self.setFixedSize(420, 240)
        self.setStyleSheet(f"background:{BG};color:{TEXT1};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(10)

        title = QLabel("Activate Pro License")
        title.setStyleSheet(
            f"color:{TEXT1};font-size:13pt;font-weight:bold;"
            f"font-family:'Space Grotesk','Segoe UI';background:transparent;")
        layout.addWidget(title)

        sub = QLabel("Enter your Gumroad license key to unlock unlimited detections, "
                     "recording, waveform trimmer, and the mini-bar.")
        sub.setStyleSheet(f"color:{TEXT2};font-size:9pt;font-family:'Inter','Segoe UI';"
                          f"background:transparent;")
        sub.setWordWrap(True)
        layout.addWidget(sub)

        self._key_input = QLineEdit()
        self._key_input.setPlaceholderText("XXXXXXXX-XXXXXXXX-XXXXXXXX-XXXXXXXX")
        self._key_input.setStyleSheet(
            f"background:{SURF2};color:{TEXT1};border:1px solid {BORDER};"
            f"border-radius:4px;font-family:'JetBrains Mono','Consolas';font-size:9pt;"
            f"padding:6px 10px;")
        self._key_input.returnPressed.connect(self._do_activate)
        layout.addWidget(self._key_input)

        self._status_lbl = QLabel("")
        self._status_lbl.setStyleSheet(
            f"color:{TEXT3};font-size:8pt;font-family:'Inter','Segoe UI';"
            f"background:transparent;")
        self._status_lbl.setWordWrap(True)
        layout.addWidget(self._status_lbl)

        btn_row = QHBoxLayout()
        self._activate_btn = BrandButton("Activate", variant="primary")
        self._activate_btn.clicked.connect(self._do_activate)
        cancel_btn = BrandButton("Cancel", variant="default")
        cancel_btn.clicked.connect(self.close)
        btn_row.addWidget(self._activate_btn)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

        buy_lbl = QLabel(
            f'<a href="https://samplebetter.gumroad.com/l/samplebetter" '
            f'style="color:{TEAL};">Don\'t have a key? Buy Pro →</a>')
        buy_lbl.setOpenExternalLinks(True)
        buy_lbl.setStyleSheet(
            f"font-size:8pt;font-family:'Inter','Segoe UI';background:transparent;")
        buy_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(buy_lbl)

    def _do_activate(self):
        key = self._key_input.text().strip()
        self._activate_btn.setEnabled(False)
        self._status_lbl.setText("Checking license...")
        self._status_lbl.setStyleSheet(
            f"color:{TEXT2};font-size:8pt;font-family:'Inter','Segoe UI';"
            f"background:transparent;")
        QApplication.processEvents()
        ok, msg = self._mgr.activate(key)
        self._activate_btn.setEnabled(True)
        if ok:
            self._status_lbl.setStyleSheet(
                f"color:{SUCCESS};font-size:8pt;font-family:'Inter','Segoe UI';"
                f"background:transparent;")
            self._status_lbl.setText(msg)
            self.activated.emit()
            QTimer.singleShot(1500, self.close)
        else:
            self._status_lbl.setStyleSheet(
                f"color:{ERROR};font-size:8pt;font-family:'Inter','Segoe UI';"
                f"background:transparent;")
            self._status_lbl.setText(msg)


# ═══════════════════════════════════════════════════════════════════════════
#  MAIN APPLICATION WINDOW
# ═══════════════════════════════════════════════════════════════════════════

class SampleBetterApp(QWidget):

    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)
        self.setStyleSheet("background:transparent;")

        # ── State ──────────────────────────────────────────────────────────
        self.is_listening  = False
        self.is_recording  = False
        self.current_key   = "--"
        self.current_bpm   = "--"
        self._bpm_float    = 0.0
        self._key_fade     = 0
        self._key_locked   = False
        self._bpm_locked   = False
        self._drag_pos     = None
        self._anim_frame   = 0
        self._status_override_until = 0.0   # protect temp status msgs from _animate
        # Rolling history for vote-based stabilisation (last 7 passes)
        self._key_history  = deque(maxlen=7)
        self._bpm_history  = deque(maxlen=7)
        self._halve_mode   = False   # persistent ÷2 toggle

        # ── License + usage ────────────────────────────────────────────────
        self._license = LicenseManager()
        self._usage   = UsageLimiter(self._license)
        self._license.maybe_revalidate()   # background re-check if stale

        # ── Update checker ─────────────────────────────────────────────────
        self._updater = UpdateChecker()
        self._updater.update_available.connect(self._on_update_available)
        QTimer.singleShot(3000, self._updater.check_async)  # check 3s after launch

        # ── Signals + Engine ───────────────────────────────────────────────
        self._signals = AudioSignals()
        self._signals.level.connect(self._on_level)
        self._signals.result.connect(self._on_analysis)
        self.engine = AudioEngine(self._signals)

        # ── Build UI ───────────────────────────────────────────────────────
        self._build_ui()
        self._setup_window()

        # ── Apply tier-based UI visibility ──────────────────────────────────
        self._update_pro_ui()

        # ── Mini bar ───────────────────────────────────────────────────────
        self._minibar = MiniBar()
        self._minibar.restore_requested.connect(self._restore_from_minibar)

        # ── Animation timer ────────────────────────────────────────────────
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._animate)
        self._timer.start(33)   # ~30 fps — smooth enough for cosine glow curves

    # ═══════════════════════════════════════════════════════════════════════
    #  WINDOW SETUP
    # ═══════════════════════════════════════════════════════════════════════

    # ── Window size constants ───────────────────────────────────────────────
    WIN_W        = 310
    WIN_H_FREE   = 345   # title + cards + waveform + detect btn + status
    WIN_H_PRO    = 450   # + pro buttons + session row
    WIN_H_TRIM   = 130   # added when trim panel is open

    def _setup_window(self):
        self.setWindowTitle("SampleBetter")
        ico = _res("samplebetter_icon.ico")
        if os.path.exists(ico):
            self.setWindowIcon(QIcon(ico))
        screen = QApplication.primaryScreen().geometry()
        h = self.WIN_H_PRO if self._license.is_pro else self.WIN_H_FREE
        self.setFixedSize(self.WIN_W, h)
        self.move(screen.width() - self.WIN_W - 24, screen.height() - h - 48)

    # ═══════════════════════════════════════════════════════════════════════
    #  UI CONSTRUCTION
    # ═══════════════════════════════════════════════════════════════════════

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Title bar ──────────────────────────────────────────────────────
        tbar = QFrame()
        tbar.setFixedHeight(34)
        tbar.setStyleSheet(
            f"background:transparent;border-bottom:1px solid {BORD_SUB};")
        tbar_l = QHBoxLayout(tbar)
        tbar_l.setContentsMargins(12, 0, 10, 0)
        tbar_l.setSpacing(0)

        tbar_l.addSpacing(2)
        wordmark = QLabel("SampleBetter")
        wordmark.setStyleSheet(
            f"color:{TEXT1};font-size:9pt;font-weight:600;"
            f"font-family:'Space Grotesk','Segoe UI';background:transparent;")
        tbar_l.addWidget(wordmark)
        tbar_l.addSpacing(6)
        ver_lbl = QLabel("2.0")
        ver_lbl.setStyleSheet(
            f"color:{TEXT3};font-size:8pt;font-weight:400;"
            f"font-family:'JetBrains Mono','Consolas';background:transparent;")
        tbar_l.addWidget(ver_lbl)
        tbar_l.addStretch()

        # Tier badge
        self._tier_btn = QLabel()
        self._tier_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._tier_btn.setFixedHeight(18)
        self._tier_btn.setContentsMargins(7, 2, 7, 2)
        self._tier_btn.mousePressEvent = lambda e: self._open_activation()
        tbar_l.addWidget(self._tier_btn)
        tbar_l.addSpacing(8)
        self._refresh_tier_badge()

        self._min_btn = self._ctrl_button("─", TEXT2, self._minimize)
        self._cls_btn = self._ctrl_button("✕", ERROR, self._quit)
        tbar_l.addWidget(self._min_btn)
        tbar_l.addSpacing(4)
        tbar_l.addWidget(self._cls_btn)

        root.addWidget(tbar)

        # ── Body ───────────────────────────────────────────────────────────
        body = QWidget()
        body.setStyleSheet("background:transparent;")
        body_l = QVBoxLayout(body)
        body_l.setContentsMargins(14, 14, 14, 12)
        body_l.setSpacing(10)

        # Cards row — equal width, perfectly symmetric
        cards_row = QHBoxLayout()
        cards_row.setSpacing(10)
        self._key_card = DisplayCard("KEY")
        self._key_card.clicked.connect(self._toggle_key_lock)
        cards_row.addWidget(self._key_card)
        self._bpm_card = DisplayCard("BPM")
        self._bpm_card.clicked.connect(self._toggle_bpm_lock)
        cards_row.addWidget(self._bpm_card)
        body_l.addLayout(cards_row)

        # Half-tempo toggle — right under the cards, full-width
        self._halve_btn = QPushButton("÷ 2  half tempo")
        self._halve_btn.setFixedHeight(20)
        self._halve_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._halve_btn.clicked.connect(self._halve_bpm)
        self._refresh_halve_btn()
        body_l.addWidget(self._halve_btn)

        # Waveform
        self._waveform = WaveformWidget()
        body_l.addWidget(self._waveform)

        # VU meter (thin, under waveform)
        self._vu = VUMeter(orient="horizontal")
        body_l.addWidget(self._vu)

        # Detect button
        self.listen_btn = BrandButton("DETECT KEY + BPM", variant="primary", pad=10)
        self.listen_btn.clicked.connect(self._toggle_listen)
        body_l.addWidget(self.listen_btn)

        # ── Tip below detect button ─────────────────────────────────────────
        self._tip_lbl = QLabel("Tip: switch songs anytime — detection updates live")
        self._tip_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._tip_lbl.setStyleSheet(
            f"color:{TEXT3};font-size:7pt;"
            f"font-family:'JetBrains Mono','Consolas';background:transparent;")
        body_l.addWidget(self._tip_lbl)

        # ── Pro section (hidden on free tier) ──────────────────────────────
        self._pro_section = QWidget()
        self._pro_section.setStyleSheet(f"background:{BG};")
        pro_l = QVBoxLayout(self._pro_section)
        pro_l.setContentsMargins(0, 2, 0, 0)
        pro_l.setSpacing(8)

        pro_div = QFrame()
        pro_div.setFixedHeight(1)
        pro_div.setStyleSheet(f"background:{BORD_SUB};")
        pro_l.addWidget(pro_div)

        # Pro action buttons row
        pro_btns = QHBoxLayout()
        pro_btns.setSpacing(8)
        self.rec_btn = BrandButton("RECORD", variant="danger", pad=7)
        self.rec_btn.clicked.connect(self._toggle_record)
        pro_btns.addWidget(self.rec_btn)
        self._pill_btn = BrandButton("MINI-BAR", variant="ghost", pad=7)
        self._pill_btn.clicked.connect(self._toggle_minibar)
        pro_btns.addWidget(self._pill_btn)
        self.save_btn = BrandButton("SAVE", variant="primary", pad=7)
        self.save_btn.clicked.connect(self._save_recording)
        pro_btns.addWidget(self.save_btn)
        pro_l.addLayout(pro_btns)

        # Session row: filename + format
        sess_row = QHBoxLayout()
        sess_row.setSpacing(6)
        self._name_entry = QLineEdit("my_track")
        self._name_entry.setStyleSheet(
            f"background:{SURF2};color:{TEXT1};"
            f"border:1px solid {BORDER};border-radius:4px;"
            f"font-family:'JetBrains Mono','Consolas';font-size:8pt;"
            f"padding:4px 8px;"
            f"selection-background-color:{TEAL};selection-color:{BG};")
        sess_row.addWidget(self._name_entry)
        self._fmt = "WAV"
        self._mp3_btn = BrandButton("MP3", variant="ghost", pad=3)
        self._wav_btn = BrandButton("WAV", variant="ghost", pad=3)
        self._mp3_btn.setFixedWidth(44)
        self._wav_btn.setFixedWidth(44)
        self._wav_btn.set_active(True)
        self._mp3_btn.clicked.connect(lambda: self._set_format("MP3"))
        self._wav_btn.clicked.connect(lambda: self._set_format("WAV"))
        sess_row.addWidget(self._mp3_btn)
        sess_row.addWidget(self._wav_btn)
        pro_l.addLayout(sess_row)

        body_l.addWidget(self._pro_section)

        # ── Trim panel (hidden until recording stops) ───────────────────────
        self._trim_panel = QWidget()
        self._trim_panel.setStyleSheet(f"background:{BG};")
        self._trim_panel.hide()
        tp_l = QVBoxLayout(self._trim_panel)
        tp_l.setContentsMargins(0, 4, 0, 0)
        tp_l.setSpacing(4)

        tp_head = QHBoxLayout()
        tp_lbl = QLabel("TRIM RECORDING")
        tp_lbl.setStyleSheet(
            f"color:{TEXT3};font-size:7pt;font-weight:bold;"
            f"font-family:'Inter','Segoe UI';letter-spacing:2px;background:transparent;")
        tp_head.addWidget(tp_lbl)
        tp_head.addStretch()
        self._loop_btn = BrandButton("LOOP", variant="ghost", pad=3)
        self._loop_btn.setFixedWidth(56)
        self._loop_btn.clicked.connect(self._toggle_loop)
        tp_head.addWidget(self._loop_btn)
        tp_head.addSpacing(4)
        self._play_btn = BrandButton("PLAY", variant="ghost", pad=3)
        self._play_btn.setFixedWidth(64)
        self._play_btn.clicked.connect(self._toggle_playback)
        tp_head.addWidget(self._play_btn)
        tp_head.addSpacing(4)
        self._discard_btn = BrandButton("DISCARD", variant="ghost", pad=3)
        self._discard_btn.setFixedWidth(76)
        self._discard_btn.clicked.connect(self._hide_trimmer)
        tp_head.addWidget(self._discard_btn)
        tp_l.addLayout(tp_head)

        self._trimmer = WaveformTrimmer()
        self._trimmer.playback_ended.connect(self._on_playback_ended)
        self._trimmer.playback_started.connect(self._on_playback_started)
        tp_l.addWidget(self._trimmer)

        body_l.addWidget(self._trim_panel)

        # ── Bottom status bar ───────────────────────────────────────────────
        self._status_lbl = QLabel("STANDBY")
        self._status_lbl.setStyleSheet(
            f"color:{TEXT3};font-size:7pt;"
            f"font-family:'JetBrains Mono','Consolas';background:transparent;")
        self._status_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        body_l.addWidget(self._status_lbl)

        root.addWidget(body)

    def _ctrl_button(self, symbol: str, hover_col: str, slot,
                     w: int = 26, fs: str = "10pt") -> QLabel:
        btn = QLabel(symbol)
        btn.setFixedSize(w, 26)
        btn.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn._default_style = (f"color:{TEXT2};font-size:{fs};"
                              f"background:transparent;border-radius:4px;")
        btn._hover_style   = (f"color:{hover_col};font-size:{fs};"
                              f"background:{SURF3};border-radius:4px;")
        btn.setStyleSheet(btn._default_style)

        def enter(e): btn.setStyleSheet(btn._hover_style)
        def leave(e): btn.setStyleSheet(btn._default_style)
        def press(e): slot()

        btn.enterEvent      = enter
        btn.leaveEvent      = leave
        btn.mousePressEvent = press
        return btn

    # ═══════════════════════════════════════════════════════════════════════
    #  ROUNDED WINDOW PAINTING
    # ═══════════════════════════════════════════════════════════════════════

    CORNER_R = 12   # rounded corner radius in pixels

    def paintEvent(self, _):
        """Draw the rounded window background — required for WA_TranslucentBackground."""
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(BG))
        p.drawRoundedRect(self.rect(), self.CORNER_R, self.CORNER_R)
        # Subtle border
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(QColor(BORD_SUB), 1))
        p.drawRoundedRect(self.rect().adjusted(0, 0, -1, -1), self.CORNER_R, self.CORNER_R)

    # ═══════════════════════════════════════════════════════════════════════
    #  DRAG
    # ═══════════════════════════════════════════════════════════════════════

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if self._drag_pos and e.buttons() == Qt.MouseButton.LeftButton:
            self.move(e.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, e):
        self._drag_pos = None

    # ═══════════════════════════════════════════════════════════════════════
    #  AUDIO SIGNALS
    # ═══════════════════════════════════════════════════════════════════════

    def _on_level(self, level: float):
        self._vu.set_level(level)
        self._waveform.set_state(self.is_listening, self.is_recording, level)

    def _on_analysis(self, key: str, bpm: float):
        # Detection already counted when the session started — no per-result counting

        # ── KEY — vote across last 7 passes, show the most common result ────
        if not self._key_locked:
            if key not in ("N/A", "--"):
                self._key_history.append(key)
            # Need at least 2 valid results before committing to a key
            voted_key = key
            if len(self._key_history) >= 2:
                from collections import Counter
                voted_key = Counter(self._key_history).most_common(1)[0][0]

            if voted_key != self.current_key and voted_key not in ("N/A", "--"):
                self._key_fade = 5
            self.current_key = voted_key

            parts = voted_key.split()
            if len(parts) == 2 and voted_key not in ("N/A", "--"):
                note = parts[0]          # e.g. "F#"
                mode = parts[1].lower()  # "major" or "minor"
                self._key_card.set_value(note)
                self._key_card.set_subtitle(mode)
                self._key_card.set_value_color(TEAL)
            else:
                self._key_card.set_value("--")
                self._key_card.set_subtitle("")
                self._key_card.set_value_color(TEXT3)

        # ── BPM — median of last 7 valid passes for a rock-solid number ─────
        if not self._bpm_locked:
            if bpm > 20:
                self._bpm_history.append(bpm)

            if len(self._bpm_history) >= 2:
                voted_bpm = float(np.median(list(self._bpm_history)))
            elif bpm > 20:
                voted_bpm = bpm
            else:
                voted_bpm = 0.0

            self._bpm_float  = voted_bpm
            self.current_bpm = f"{int(round(voted_bpm))}" if voted_bpm > 20 else "--"
            if voted_bpm <= 20:
                self._bpm_card.set_value("--")
                self._bpm_card.set_subtitle("")
                self._bpm_card.set_value_color(TEXT3)
            else:
                # Apply halve mode: divide display value by 2 if toggle is on
                display_bpm = voted_bpm / 2.0 if self._halve_mode else voted_bpm
                self.current_bpm = f"{int(round(display_bpm))}"
                self._bpm_card.set_value(self.current_bpm)
                self._bpm_card.set_subtitle("beats/min")
                self._bpm_card.set_value_color(TEAL)

    def _halve_bpm(self):
        """Toggle persistent half-tempo mode on/off. When on, every incoming
        BPM reading is displayed at ÷2 — button stays teal until toggled off."""
        self._halve_mode = not self._halve_mode
        self._refresh_halve_btn()
        # Immediately update the card to reflect the new mode
        if self._bpm_float > 0:
            display = self._bpm_float / 2.0 if self._halve_mode else self._bpm_float
            self.current_bpm = f"{int(round(display))}"
            self._bpm_card.set_value(self.current_bpm)
            self._bpm_card.set_subtitle("beats/min")
            self._bpm_card.set_value_color(TEAL)

    def _refresh_halve_btn(self):
        """Style the ÷2 button to reflect its current toggle state."""
        if self._halve_mode:
            self._halve_btn.setStyleSheet(
                f"QPushButton{{background:{TEAL_BG};color:{TEAL};"
                f"font-size:7pt;font-family:'JetBrains Mono','Consolas';"
                f"border:1px solid {TEAL};border-radius:3px;padding:0 6px;}}"
                f"QPushButton:hover{{background:{TEAL_DIM};}}"
            )
        else:
            self._halve_btn.setStyleSheet(
                f"QPushButton{{background:transparent;color:{TEXT3};"
                f"font-size:7pt;font-family:'JetBrains Mono','Consolas';"
                f"border:1px solid {BORDER};border-radius:3px;padding:0 6px;}}"
                f"QPushButton:hover{{color:{TEAL};border-color:{TEAL};}}"
            )

    # ═══════════════════════════════════════════════════════════════════════
    #  ANIMATION
    # ═══════════════════════════════════════════════════════════════════════

    def _animate(self):
        self._anim_frame += 1
        f = self._anim_frame
        t = time.time()

        self._waveform.tick()

        # Keep mini bar in sync when it's visible
        if self._minibar.isVisible():
            self._minibar.update_values(self._key_txt(), self._bpm_txt(), self._bpm_float)
            self._minibar.set_state(self.is_listening, self.is_recording)
            self._minibar.tick(f)

        # Bottom status bar — only update when no temp message is active
        if time.time() > self._status_override_until:
            if self.is_recording and f % 8 < 4:
                self._status_lbl.setText("● RECORDING")
                self._status_lbl.setStyleSheet(
                    f"color:{ERROR};font-size:7pt;"
                    f"font-family:'JetBrains Mono','Consolas';background:transparent;")
            elif self.is_listening:
                if self._license.is_pro:
                    det_str = "Unlimited"
                else:
                    det_str = "Free session active"
                dot_col = TEAL if f % 20 < 10 else TEAL_DIM
                self._status_lbl.setText(f"● LIVE  ·  {det_str}")
                self._status_lbl.setStyleSheet(
                    f"color:{dot_col};font-size:7pt;"
                    f"font-family:'JetBrains Mono','Consolas';background:transparent;")
            else:
                self._status_lbl.setText("STANDBY")
                self._status_lbl.setStyleSheet(
                    f"color:{TEXT3};font-size:7pt;"
                    f"font-family:'JetBrains Mono','Consolas';background:transparent;")

        # BPM border pulse
        if self.is_listening and self._bpm_float > 20:
            beat_s = 60.0 / self._bpm_float
            phase  = (t % beat_s) / beat_s
            glow   = phase < 0.12
            self._bpm_card.set_border(TEAL if glow else BORDER)

        # Key change fade
        if self._key_fade > 0:
            self._key_fade -= 1
            alpha = 1.0 - (self._key_fade / 5.0)
            r1, g1, b1 = 0x5A, 0x5A, 0x5A
            r2, g2, b2 = 0x00, 0xD4, 0xB1
            col = "#{:02x}{:02x}{:02x}".format(
                int(r1 + (r2 - r1) * alpha),
                int(g1 + (g2 - g1) * alpha),
                int(b1 + (b2 - b1) * alpha),
            )
            self._key_card.set_value_color(col)
        elif self.is_listening:
            self._key_card.set_value_color(TEAL)

    # ═══════════════════════════════════════════════════════════════════════
    #  BUTTON COMMANDS
    # ═══════════════════════════════════════════════════════════════════════

    # ═══════════════════════════════════════════════════════════════════════
    #  LICENSE / TIER HELPERS
    # ═══════════════════════════════════════════════════════════════════════

    def _set_status_temp(self, msg: str, color: str = None, duration_ms: int = 3000):
        """Show a status message that won't be overwritten by _animate for duration_ms."""
        self._status_override_until = time.time() + duration_ms / 1000
        self._status_lbl.setText(msg)
        col = color or TEXT2
        self._status_lbl.setStyleSheet(
            f"color:{col};font-size:7pt;"
            f"font-family:'JetBrains Mono','Consolas';background:transparent;")

    def _on_update_available(self, new_version: str):
        """Show a subtle clickable update notice in the status bar (teal, no popup)."""
        self._status_override_until = time.time() + 86400   # hold until next session
        self._status_lbl.setText(f"UPDATE {new_version} — CLICK TO DOWNLOAD")
        self._status_lbl.setStyleSheet(
            f"color:{TEAL};font-size:7pt;font-family:'JetBrains Mono','Consolas';"
            f"background:transparent;")
        self._status_lbl.setCursor(Qt.CursorShape.PointingHandCursor)
        self._status_lbl.setToolTip(
            f"SampleBetter {new_version} is available — click to download")
        self._status_lbl.mousePressEvent = lambda e: __import__('webbrowser').open(
            f"https://getsamplebetter.com/download")
        log.info(f"Update banner shown for version {new_version}")

    def _refresh_tier_badge(self):
        if self._license.is_pro:
            self._tier_btn.setText("PRO")
            self._tier_btn.setStyleSheet(
                f"color:{BG};background:{TEAL};font-size:7pt;font-weight:bold;"
                f"font-family:'Space Grotesk','Segoe UI';border-radius:3px;")
            self._tier_btn.setToolTip("Pro — click to manage license")
        else:
            rem = self._usage.sessions_remaining
            if rem <= 0:
                label   = "FREE  0"
                tooltip = "All 15 free sessions used — click to upgrade to Pro"
            else:
                hrs = self._usage.hours_until_next()
                if hrs > 0:
                    # Inside an 8-h cooldown window
                    if hrs >= 1:
                        wait = f"{int(hrs)}h"
                    else:
                        wait = f"{max(1, int(hrs * 60))}m"
                    label   = f"FREE  {rem}  ({wait})"
                    tooltip = (f"{rem} of {FREE_TOTAL_LIMIT} sessions left · "
                               f"next available in ~{hrs:.1f} h")
                else:
                    label   = f"FREE  {rem}"
                    tooltip = (f"{rem} of {FREE_TOTAL_LIMIT} free sessions remaining — "
                               "click to activate Pro for unlimited")
            self._tier_btn.setText(label)
            self._tier_btn.setStyleSheet(
                f"color:{TEXT2};background:{SURF3};font-size:7pt;font-weight:bold;"
                f"font-family:'Space Grotesk','Segoe UI';border-radius:3px;")
            self._tier_btn.setToolTip(tooltip)

    def _open_activation(self):
        dlg = ActivationDialog(self._license, self)
        dlg.activated.connect(self._on_activated)
        dlg.show()

    def _on_activated(self):
        """Called when activation dialog reports success."""
        self._refresh_tier_badge()
        self._update_pro_ui()
        QMessageBox.information(self, "SampleBetter Pro",
            "Welcome to Pro! Recording, BPM, mini-bar, and unlimited "
            "detections are now unlocked.")

    def _update_pro_ui(self):
        """Show/hide Pro-only section and resize window based on tier."""
        is_pro = self._license.is_pro
        self._pro_section.setVisible(is_pro)
        h = self.WIN_H_PRO if is_pro else self.WIN_H_FREE
        self.setFixedSize(self.WIN_W, h)

    def _check_free_limit(self) -> bool:
        """Returns True if detection is allowed. Shows upgrade prompt if not."""
        if self._usage.can_detect:
            return True
        msg = QMessageBox(self)
        msg.setWindowTitle("Session limit reached")
        rem = self._usage.sessions_remaining
        hrs = self._usage.hours_until_next()
        if rem <= 0:
            body = ("You've used all 15 free sessions.\n\n"
                    "Upgrade to Pro for unlimited detecting, recording, "
                    "mini-bar, and session saving.")
        else:
            if hrs >= 1:
                wait_str = f"~{int(math.ceil(hrs))} hour{'s' if hrs >= 2 else ''}"
            else:
                wait_str = f"~{max(1, int(hrs * 60))} minutes"
            body = (f"Next session available in {wait_str} "
                    f"({rem} of {FREE_TOTAL_LIMIT} remaining).\n\n"
                    "Upgrade to Pro for unlimited sessions.")
        msg.setText(body)
        msg.addButton("Activate Pro", QMessageBox.ButtonRole.AcceptRole)
        msg.addButton("Maybe later", QMessageBox.ButtonRole.RejectRole)
        if msg.exec() == 0:
            self._open_activation()
        return False

    def _toggle_key_lock(self):
        self._key_locked = not self._key_locked
        self._key_card.set_locked(self._key_locked)

    def _toggle_bpm_lock(self):
        self._bpm_locked = not self._bpm_locked
        self._bpm_card.set_locked(self._bpm_locked)

    def _toggle_listen(self):
        if not self.is_listening:
            # Check free limit before starting a session
            if not self._license.is_pro and not self._usage.can_detect:
                self._check_free_limit()
                return
            try:
                # Clear vote history so a new song starts fresh
                self._key_history.clear()
                self._bpm_history.clear()
                self.engine.start()
                self.is_listening = True
                # Record 1 session now — runs free until stopped, no per-result counting
                if not self._license.is_pro:
                    self._usage.record_detection()
                    self._refresh_tier_badge()
                self.listen_btn.set_active(True)
                self.listen_btn.set_text("STOP DETECTING")
            except Exception as exc:
                QMessageBox.critical(self, "Audio Error",
                    f"Couldn't start audio.\n\n{exc}")
        else:
            if self.is_recording:
                self._toggle_record()
            self.engine.stop()
            self.is_listening = False
            self._bpm_float   = 0.0
            self.listen_btn.set_active(False)
            self.listen_btn.set_text("DETECT KEY + BPM")
            self._key_card.set_value("--")
            self._key_card.set_subtitle("")
            self._key_card.set_value_color(TEXT3)
            self._bpm_card.set_value("--")
            self._bpm_card.set_subtitle("")
            self._bpm_card.set_value_color(TEXT3)
            self._bpm_card.set_border(BORDER)
            self._vu.set_level(0)

    def _toggle_record(self):
        if not self._license.is_pro:
            self._open_activation()
            return
        if not self.is_listening:
            QMessageBox.warning(self, "Not Listening", "Hit LISTEN first, then RECORD.")
            return
        if not self.is_recording:
            self.engine.rec_buf      = []
            self.engine.is_recording = True
            self.is_recording        = True
            self.rec_btn.set_active(True)
            self.rec_btn.set_text("STOP REC")
            self._hide_trimmer()
        else:
            self.engine.is_recording = False
            self.is_recording        = False
            self.rec_btn.set_active(False)
            self.rec_btn.set_text("RECORD")
            dur = len(self.engine.rec_buf) * CHUNK / self.engine.sr
            self._set_status_temp(f"CAPTURED  {dur:.1f}s  — trim & save", TEXT2, 6000)
            self._show_trimmer()

    def _save_recording(self):
        rec_buf = self.engine.rec_buf
        if not rec_buf:
            QMessageBox.warning(self, "Nothing to save",
                "No audio captured.\nLISTEN → RECORD → RECORD again to stop → SAVE.")
            return
        name   = self._name_entry.text().strip() or "recording"
        fmt    = self._fmt.lower()
        key_s  = self.current_key.replace(" ", "").replace("#", "sharp").replace("/", "_")
        bpm_s  = (self.current_bpm.replace(".", "_") + "bpm") if self.current_bpm != "--" else "0bpm"
        suggested = f"{key_s}_{bpm_s}_{name}.{fmt}"
        filepath = QFileDialog.getSaveFileName(
            self, "Save Recording", suggested,
            f"{fmt.upper()} audio (*.{fmt});;All files (*.*)"
        )[0]
        if not filepath:
            return
        try:
            self._set_status_temp("SAVING...", TEXT2, 10000)
            audio = np.vstack(rec_buf)
            # Apply trim if trimmer is visible
            if self._trim_panel.isVisible() and len(audio):
                total = len(audio)
                s = int(total * self._trimmer.trim_l)
                e = int(total * self._trimmer.trim_r)
                audio = audio[s:e]
            sr    = self.engine.sr
            if fmt == "wav":
                sf.write(filepath, audio, sr, subtype="PCM_16")
            elif fmt == "mp3":
                if HAS_PYDUB:
                    tmp = filepath + "._tmp_.wav"
                    sf.write(tmp, audio, sr, subtype="PCM_16")
                    AudioSegment.from_wav(tmp).export(filepath, format="mp3", bitrate="192k")
                    os.remove(tmp)
                else:
                    filepath = filepath.rsplit(".", 1)[0] + ".wav"
                    sf.write(filepath, audio, sr, subtype="PCM_16")
                    QMessageBox.information(self, "Saved as WAV",
                        "MP3 needs ffmpeg. Saved as WAV instead.")
            self._set_status_temp("SAVED  ✓", SUCCESS, 4000)
            self._hide_trimmer()
            QMessageBox.information(self, "Saved",
                f"Recording saved:\n{os.path.basename(filepath)}")
        except Exception as exc:
            self._set_status_temp("SAVE FAILED", ERROR, 5000)
            QMessageBox.critical(self, "Save Error", f"Could not save:\n{exc}")

    def _set_format(self, fmt: str):
        self._fmt = fmt
        self._mp3_btn.set_active(fmt == "MP3")
        self._wav_btn.set_active(fmt == "WAV")

    def _toggle_loop(self):
        on = not self._trimmer._loop
        self._trimmer.set_loop(on)
        self._loop_btn.set_active(on)

    def _toggle_playback(self):
        if self._trimmer.is_playing:
            self._trimmer.stop_playback()   # signal will reset button
        else:
            if not HAS_SD:
                QMessageBox.information(self, "Playback unavailable",
                    "Install sounddevice for trim preview:\n"
                    "pip install sounddevice")
                return
            ok = self._trimmer.play_trim()
            if ok:
                self._play_btn.set_text("STOP")
                self._play_btn.set_active(True)

    def _on_playback_started(self):
        self._play_btn.set_text("STOP")
        self._play_btn.set_active(True)

    def _on_playback_ended(self):
        self._play_btn.set_text("PLAY")
        self._play_btn.set_active(False)

    def _show_trimmer(self):
        buf = self.engine.rec_buf
        base_h = self.WIN_H_PRO if self._license.is_pro else self.WIN_H_FREE
        if not buf:
            self._trim_panel.show()
            self.setFixedSize(self.WIN_W, base_h + self.WIN_H_TRIM)
            return
        self._trimmer.load(buf, self.engine.sr, self.engine.channels)
        # Pass raw audio so playback can slice it correctly
        try:
            raw = np.vstack(buf)
            if raw.dtype != np.float32:
                raw = raw.astype(np.float32)
            self._trimmer.set_audio(raw, self.engine.sr)
        except Exception as exc:
            log.error(f"_show_trimmer set_audio failed: {exc}")
        self._trim_panel.show()
        self.setFixedSize(self.WIN_W, base_h + self.WIN_H_TRIM)

    def _hide_trimmer(self):
        self._trimmer.stop_playback()
        self._trimmer.set_loop(False)
        self._loop_btn.set_active(False)
        self._play_btn.set_text("PLAY")
        self._play_btn.set_active(False)
        self._trim_panel.hide()
        h = self.WIN_H_PRO if self._license.is_pro else self.WIN_H_FREE
        self.setFixedSize(self.WIN_W, h)

    def _toggle_minibar(self):
        """Collapse to the tiny pill — hides the main window. Pro only."""
        if not self._license.is_pro:
            self._open_activation()
            return
        self._minibar.update_values(self._key_txt(), self._bpm_txt(), self._bpm_float)
        self._minibar.set_state(self.is_listening, self.is_recording)
        self._minibar.show()
        self.hide()

    def _restore_from_minibar(self):
        """Double-clicked mini bar — restore the main window."""
        self._minibar.hide()
        self.show()
        self.activateWindow()

    def _key_txt(self) -> str:
        return self._key_card._value_lbl.text()

    def _bpm_txt(self) -> str:
        return self._bpm_card._value_lbl.text()

    def _minimize(self):
        self.showMinimized()

    def _quit(self):
        if self.is_listening:
            try: self.engine.stop()
            except Exception: pass
        QApplication.quit()


# ═══════════════════════════════════════════════════════════════════════════
#  MINI BAR — tiny always-on-top pill: KEY · BPM + rec dot
# ═══════════════════════════════════════════════════════════════════════════

class MiniBar(QWidget):
    """
    Minimal floating pill — shows KEY and BPM only.
    Double-click anywhere to restore the main window.
    Drag anywhere to reposition.
    """
    restore_requested = Signal()

    # Palette shorthand for readability inside paintEvent
    _BG     = QColor(SURF1)
    _BORDER = QColor(BORDER)
    _TEAL   = QColor(TEAL)
    _DIM    = QColor(TEXT3)
    _ERR    = QColor(ERROR)

    # Glow padding — transparent margin around the pill so painted glow has room
    _PAD = 10

    def __init__(self, parent=None):
        super().__init__(parent,
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        # Widget is pill size + padding on all sides so glow never clips
        pad = self._PAD
        self._pill_w = 230
        self._pill_h = 38
        self.setFixedSize(self._pill_w + pad * 2, self._pill_h + pad * 2)
        self._drag_pos  = None
        self._key_txt   = "--"
        self._bpm_txt   = "--"
        self._recording = False
        self._listening = False
        self._bpm_float = 0.0
        self._anim      = 0

        screen = QApplication.primaryScreen().geometry()
        self.move(screen.width() - (self._pill_w + pad * 2 + 25),
                  screen.height() - (self._pill_h + pad * 2 + 32))

    # ── public update API ──────────────────────────────────────────────────

    def update_values(self, key: str, bpm: str, bpm_float: float = 0.0):
        self._key_txt   = key
        self._bpm_txt   = bpm
        self._bpm_float = bpm_float
        self.update()

    def set_state(self, listening: bool, recording: bool):
        self._listening = listening
        self._recording = recording
        self.update()

    def tick(self, frame: int):
        """Called from the main app's QTimer — drives the rec dot blink."""
        self._anim = frame
        self.update()

    # ── painting ──────────────────────────────────────────────────────────

    def _glow_intensity(self) -> float:
        """
        Returns 0.0–1.0 glow strength — always smooth, no sharp edges:
          • BPM detected  → cosine pulse synced to beat (peaks on downbeat)
          • Listening, no BPM yet → slow sine breathe ~0.6 Hz
          • Not listening → 0 (off)
        """
        if not self._listening:
            return 0.0
        t = time.time()
        if self._bpm_float > 20:
            beat_s = 60.0 / self._bpm_float
            phase  = (t % beat_s) / beat_s          # 0 → 1 per beat
            return (math.cos(phase * 2 * math.pi) * 0.5 + 0.5)  # 1→0→1 smoothly
        else:
            return (math.sin(t * math.pi * 1.2) * 0.5 + 0.5) * 0.6

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        pad  = self._PAD
        pw   = self._pill_w
        ph   = self._pill_h
        r    = ph / 2   # pill corner radius

        # ── Glow — animated, beat-synced concentric pill strokes
        intensity = self._glow_intensity()
        if intensity > 0.02:
            glow_base = QColor(ERROR if self._recording else TEAL)
            p.setBrush(Qt.BrushStyle.NoBrush)
            for i in range(pad, 0, -1):
                ring_alpha = int(180 * intensity * (i / pad) ** 1.4)
                if ring_alpha < 2:
                    continue
                gc = QColor(glow_base)
                gc.setAlpha(ring_alpha)
                p.setPen(QPen(gc, 1.5))
                inset = pad - i
                gp = QPainterPath()
                gp.addRoundedRect(
                    inset, inset,
                    pw + (pad - inset) * 2,
                    ph + (pad - inset) * 2,
                    r + (pad - inset), r + (pad - inset)
                )
                p.drawPath(gp)

        # ── Pill body
        pill = QPainterPath()
        pill.addRoundedRect(pad, pad, pw, ph, r, r)
        p.fillPath(pill, self._BG)
        p.setPen(QPen(self._BORDER, 1))
        p.drawPath(pill)

        # ── Brand plus mark
        cx = pad + 18
        cy = pad + ph // 2
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(self._TEAL)
        p.drawRect(cx - 1, cy - 4, 2, 8)
        p.drawRect(cx - 4, cy - 1, 8, 2)

        # ── Recording dot (blinks ~2 Hz)
        if self._recording and self._anim % 8 < 4:
            p.setBrush(self._ERR)
            p.drawEllipse(pad + 32, pad + ph // 2 - 3, 6, 6)
            dot_x = pad + 44
        else:
            dot_x = pad + 34

        # ── KEY value
        key_col = self._TEAL if self._listening and self._key_txt != "--" else self._DIM
        p.setPen(key_col)
        f = QFont("JetBrains Mono,Consolas", 11)
        f.setBold(True)
        p.setFont(f)
        p.drawText(dot_x, pad, 86, ph, Qt.AlignmentFlag.AlignCenter, self._key_txt)

        # ── Separator dot
        p.setPen(QPen(self._DIM, 1))
        p.setFont(QFont("JetBrains Mono,Consolas", 7))
        p.drawText(dot_x + 84, pad, 14, ph, Qt.AlignmentFlag.AlignCenter, "·")

        # ── BPM value
        bpm_col = self._TEAL if self._listening and self._bpm_txt != "--" else self._DIM
        p.setPen(bpm_col)
        p.setFont(f)
        p.drawText(dot_x + 96, pad, 86, ph, Qt.AlignmentFlag.AlignCenter, self._bpm_txt)

    # ── interaction ───────────────────────────────────────────────────────

    def mouseDoubleClickEvent(self, e):
        self.restore_requested.emit()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = e.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if self._drag_pos and e.buttons() == Qt.MouseButton.LeftButton:
            self.move(e.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, e):
        self._drag_pos = None


# ═══════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")   # consistent cross-platform base
    window = SampleBetterApp()
    window.show()
    sys.exit(app.exec())
