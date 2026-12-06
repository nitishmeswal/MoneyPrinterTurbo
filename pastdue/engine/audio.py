"""Sound for PAST DUE: cached neural voices (edge-tts), chiptune score by mood, synthesised effects, stereo mix."""

from __future__ import annotations

import asyncio
import hashlib
import os
import subprocess
import wave

import numpy as np

SR = 44100
RAW = os.environ.get("PASTDUE_RAW", r"D:\pastdue-raw")
TTS_DIR = os.path.join(RAW, "tts")
os.makedirs(TTS_DIR, exist_ok=True)


# ------------------------------------------------------------------ voices
def _decode(path: str) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def _trim(x: np.ndarray, thr=0.012) -> np.ndarray:
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x[: SR // 10]
    a = max(0, idx[0] - int(SR * 0.02))
    b = min(len(x), idx[-1] + int(SR * 0.08))
    return x[a:b]


def _fx(x: np.ndarray, kind: str) -> np.ndarray:
    if not kind:
        return x
    t = np.arange(len(x)) / SR
    if kind == "robot":
        car = np.sign(np.sin(2 * np.pi * 62 * t))
        y = x * (0.55 + 0.45 * car)
        q = 28.0
        y = np.round(y * q) / q
        d = int(SR * 0.021)
        y[d:] += y[:-d] * 0.45
        return y * 0.9
    if kind == "small":
        step = 3
        y = np.repeat(x[::step], step)[: len(x)]
        y = np.round(y * 40) / 40
        y = np.concatenate([[0], np.diff(y)]) * 1.6 + y * 0.5       # thin it
        return y
    if kind == "old":
        return x * (0.8 + 0.2 * np.sin(2 * np.pi * 6.5 * t))
    return x


async def _synth(text, voice, rate, pitch, path):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(path)


def tts(text: str, spec) -> np.ndarray:
    key = hashlib.sha1(f"{spec.voice}|{spec.rate}|{spec.pitch}|{text}".encode()).hexdigest()[:20]
    path = os.path.join(TTS_DIR, key + ".mp3")
    if not os.path.exists(path) or os.path.getsize(path) < 500:
        last = None
        import time
        for attempt in range(8):
            try:
                asyncio.run(_synth(text, spec.voice, spec.rate, spec.pitch, path))
                if os.path.getsize(path) > 500:
                    break
            except Exception as e:  # the service drops requests now and then: back off and retry
                last = e
                time.sleep(1.5 + attempt * 2)
        else:
            raise RuntimeError(f"TTS failed for {spec.name}: {text!r}: {last}")
    x = _trim(_decode(path))
    peak = float(np.max(np.abs(x))) or 1.0
    return _fx(x / peak * 0.85, spec.fx)


def mouth(x: np.ndarray, fps: int) -> list[int]:
    """Mouth shape (0..2) per video frame from loudness."""
    hop = SR // 12
    n = max(1, len(x) // hop)
    rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
    rms = rms / (rms.max() or 1.0)
    lv = np.where(rms < 0.14, 0, np.where(rms < 0.5, 1, 2))
    frames = int(len(x) / SR * fps) + 1
    return [int(lv[min(n - 1, int(i / fps * 12))]) for i in range(frames)]


# ------------------------------------------------------------------ oscillators
def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _t(dur):
    return np.arange(int(SR * dur)) / SR


def square(m, dur, duty=0.5, decay=8.0, slide=0.0, attack=0.003):
    t = _t(dur)
    f = hz(m) * (2 ** (slide * t / max(dur, 1e-3) / 12))
    ph = np.cumsum(f) / SR
    x = np.where((ph % 1.0) < duty, 1.0, -1.0)
    env = np.minimum(1.0, t / attack) * np.exp(-t * decay)
    k = min(len(env), int(SR * 0.004))
    env[-k:] *= np.linspace(1, 0, k)
    return x * env * 0.5


def tri(m, dur, decay=5.0, vib=0.0):
    t = _t(dur)
    f = hz(m) * (1 + vib * np.sin(2 * np.pi * 5.5 * t))
    ph = (np.cumsum(f) / SR) % 1.0
    x = np.round((4 * np.abs(ph - 0.5) - 1) * 8) / 8
    env = np.minimum(1.0, t / 0.004) * np.exp(-t * decay)
    k = min(len(env), int(SR * 0.006))
    env[-k:] *= np.linspace(1, 0, k)
    return x * env * 0.6


def noise(dur, decay=10.0, period=1, seed=0):
    n = int(SR * dur)
    rng = np.random.default_rng(seed)
    x = np.repeat(rng.choice([-1.0, 1.0], n // max(1, period) + 1), max(1, period))[:n]
    return x * np.exp(-_t(dur)[:n] * decay) * 0.5


def cat(*p):
    return np.concatenate(p)


# ------------------------------------------------------------------ effects
def sfx(name: str) -> np.ndarray:
    if name == "slap":      # sticker
        return cat(noise(0.05, 60, 1, 1), square(50, 0.12, 0.5, 26, slide=-12)) * 1.3
    if name == "hook":
        return cat(square(84, 0.04, 0.25, 40), square(60, 0.05, 0.5, 30), noise(0.12, 20, 4, 2), square(48, 0.25, 0.5, 8, slide=-5))
    if name == "tow":       # rising hum
        return square(40, 1.6, 0.5, 0.8, slide=14) * 0.7 + noise(1.6, 1.5, 8, 3) * 0.3
    if name == "ding":
        return square(88, 0.5, 0.5, 6) * 0.7 + square(93, 0.5, 0.25, 6) * 0.5
    if name == "knock":
        k = square(45, 0.07, 0.5, 40, slide=-10)
        return cat(k, np.zeros(int(SR * 0.09)), k, np.zeros(int(SR * 0.09)), k)
    if name == "stamp":
        return cat(noise(0.03, 80, 2, 4), square(38, 0.3, 0.5, 12, slide=-8)) * 1.5
    if name == "boom":
        return noise(0.9, 5, 6, 5) + square(36, 0.9, 0.5, 4, slide=-12) * 0.7
    if name == "land":
        return noise(0.5, 7, 5, 6) + square(40, 0.5, 0.5, 9, slide=-10) * 0.6
    if name == "thrust":
        return noise(1.8, 1.2, 10, 7) * 0.6
    if name == "rise":      # things floating up
        return cat(*[square(60 + i * 2, 0.07, 0.25, 9) for i in range(14)]) * 0.7
    if name == "fall":
        return cat(square(84, 0.45, 0.5, 2, slide=-36), noise(0.25, 12, 6, 8) * 1.4, square(34, 0.3, 0.5, 9))
    if name == "splat":
        return cat(noise(0.2, 14, 7, 9) * 1.4, square(32, 0.3, 0.5, 9))
    if name == "calc":
        return cat(*[square(m, 0.05, 0.5, 30) for m in (96, 91, 96, 84, 99, 91)]) * 0.6
    if name == "beam":
        return square(72, 1.4, 0.125, 0.6, slide=12) * 0.5 + square(79, 1.4, 0.125, 0.6, slide=-5) * 0.4
    if name == "doom":
        return tri(28, 2.4, 0.9) * 1.3 + square(34, 2.4, 0.5, 1.2) * 0.4
    if name == "suck":
        return square(50, 0.9, 0.25, 1.5, slide=30) * 0.6 + noise(0.9, 2, 3, 10) * 0.4
    if name == "pop":
        return square(76, 0.08, 0.5, 30, slide=14)
    if name == "age":       # youth leaving
        return cat(*[square(86 - i * 3, 0.08, 0.25, 12) for i in range(12)]) * 0.7
    if name == "gasp":
        return noise(0.35, 6, 2, 11) * 0.5
    if name == "cheer":
        return cat(*[square(m, 0.1, 0.25, 6) + tri(m - 12, 0.1, 4) for m in (72, 76, 79, 84, 79, 84, 88)])
    if name == "beep":
        return square(93, 0.12, 0.5, 14) * 0.7
    if name == "moo":
        return square(46, 0.7, 0.4, 1.6, slide=-3) * 0.9
    if name == "drawer":
        return cat(noise(0.25, 8, 9, 12) * 0.7, square(40, 0.08, 0.5, 30))
    if name == "blip":
        return square(84, 0.05, 0.25, 30) * 0.6
    if name == "crickets":
        out = np.zeros(int(SR * 2.4))
        for i in range(10):
            c = square(100, 0.035, 0.25, 30) * 0.25
            p = int(SR * (0.1 + i * 0.23))
            out[p:p + len(c)] += c
            out[p + 2200:p + 2200 + len(c)] += c
        return out
    raise KeyError(name)


# ------------------------------------------------------------------ score
MINOR = [0, 2, 3, 5, 7, 8, 10]
MAJOR = [0, 2, 4, 5, 7, 9, 11]
PHRYG = [0, 1, 3, 5, 7, 8, 10]
_ = None

MOODS = dict(
    theme=dict(bpm=126, scale=MINOR, root=45, prog=[0, 5, 3, 4], bass=[0, 2, 1, 2, 0, 2, 1, 3], drums="full",
               lead=[7, _, 9, 7, 4, _, _, _, 5, _, 7, 5, 2, _, _, _, 7, _, 9, 11, 9, _, 7, _, 4, 5, 4, 2, 0, _, _, _],
               wave="sq", arp=False, gain=1.0),
    office=dict(bpm=126, scale=MINOR, root=45, prog=[0, 5, 3, 4], bass=[0, 2, 1, 2, 0, 2, 1, 3], drums="tick",
                lead=[], wave="sq", arp=False, gain=0.8),
    cozy=dict(bpm=96, scale=MAJOR, root=48, prog=[0, 3, 4, 0], bass=[0, _, 2, _, 1, _, 2, _], drums="none",
              lead=[4, _, _, 5, 4, _, 2, _, 0, _, _, _, _, _, _, _, 5, _, _, 7, 5, _, 4, _, 2, _, _, _, _, _, _, _],
              wave="tri", arp=True, gain=0.9),
    chaos=dict(bpm=166, scale=MINOR, root=45, prog=[0, 0, 5, 4], bass=[0, 0, 3, 0, 0, 0, 3, 2], drums="full",
               lead=[7, 9, 7, 4, 7, 9, 11, 9], wave="sq", arp=True, gain=0.9),
    tense=dict(bpm=80, scale=PHRYG, root=38, prog=[0, 0, 1, 0], bass=[0, _, _, _, _, _, _, _], drums="tick",
               lead=[_, _, _, _, 7, _, 8, _, _, _, _, _, 7, _, 5, _], wave="sq", arp=False, gain=1.0),
    sad=dict(bpm=63, scale=MINOR, root=45, prog=[0, 5, 2, 4], bass=[0, _, _, _, 2, _, _, _], drums="none",
             lead=[4, _, 2, _, 0, _, _, _, 2, _, 4, _, 7, _, _, _, 5, _, 4, _, 2, _, _, _, 0, _, _, _, _, _, _, _],
             wave="tri", arp=False, gain=1.0),
    sneaky=dict(bpm=108, scale=MINOR, root=43, prog=[0, 3, 0, 4], bass=[0, _, _, 0, _, _, 2, _], drums="tick",
                lead=[_, 7, _, _, 6, _, _, _, _, 4, _, _, 5, _, 4, _], wave="sq", arp=False, gain=0.9),
)

_score_cache = {}


def _deg(scale, d):
    return scale[d % 7] + 12 * (d // 7)


def score(mood: str, dur: float) -> np.ndarray:
    """Mono track of the given mood, loop-safe, at unit gain."""
    c = MOODS[mood]
    s8 = 60.0 / c["bpm"] / 2
    n = int(SR * (dur + 2))
    out = np.zeros(n)

    def put(x, t, g):
        a = int(t * SR)
        if a >= n:
            return
        x = x[: n - a]
        out[a:a + len(x)] += x * g

    k, t = 0, 0.0
    while t < dur:
        bar, pos = divmod(k, 8)
        chord = c["prog"][bar % len(c["prog"])]
        tones = [_deg(c["scale"], chord + j) for j in (0, 2, 4, 7)]
        b = c["bass"][pos]
        if b is not None:
            long = c["bass"].count(None) >= 6
            put(tri(c["root"] + tones[b], s8 * (7.5 if long else 1.8), decay=0.6 if long else 3), t, 0.9)
        if c["arp"]:
            put(square(c["root"] + 24 + tones[pos % 3], s8 * 0.9, 0.125, 14), t, 0.22)
        if c["lead"]:
            ld = c["lead"][k % len(c["lead"])]
            if ld is not None:
                m = c["root"] + 24 + _deg(c["scale"], ld)
                if c["wave"] == "tri":
                    put(tri(m, s8 * 3.2, decay=1.6, vib=0.004), t, 0.75)
                else:
                    put(square(m, s8 * 1.7, 0.25, 5), t, 0.34)
        dr = c["drums"]
        if dr == "full":
            if pos in (0, 4):
                put(square(45, 0.09, 0.5, 30, slide=-24), t, 0.8)
            if pos in (2, 6):
                put(noise(0.12, 22, 2, k), t, 0.5)
            put(noise(0.03, 90, 1, k + 7), t, 0.16)
        elif dr == "tick":
            if pos % 2 == 0:
                put(noise(0.02, 120, 1, k + 3), t, 0.2)
            if pos == 4:
                put(noise(0.08, 30, 3, k), t, 0.25)
        t += s8
        k += 1
    return out[: int(SR * dur)] * c["gain"]


# ------------------------------------------------------------------ mix
class Mix:
    def __init__(self, dur: float):
        self.n = int(SR * (dur + 1))
        self.voice = np.zeros((self.n, 2), dtype=np.float32)
        self.music = np.zeros((self.n, 2), dtype=np.float32)
        self.fx = np.zeros((self.n, 2), dtype=np.float32)

    def _add(self, bus, x, t, gain, pan):
        a = int(t * SR)
        if a >= self.n or len(x) == 0:
            return
        x = x[: self.n - a].astype(np.float32) * gain
        bus[a:a + len(x), 0] += x * (1 - max(0, pan))
        bus[a:a + len(x), 1] += x * (1 + min(0, pan))

    def say(self, x, t, pan=0.0):
        self._add(self.voice, x, t, 1.0, pan)

    def effect(self, x, t, gain=0.5, pan=0.0):
        self._add(self.fx, x, t, gain, pan)

    def song(self, mood, t0, t1, gain=1.0):
        x = score(mood, t1 - t0 + 0.6)
        k = int(SR * 0.5)
        x[:k] *= np.linspace(0, 1, k)
        x[-k:] *= np.linspace(1, 0, k)
        self._add(self.music, x, max(0, t0 - 0.1), gain, 0.0)

    def write(self, path: str):
        env = np.abs(self.voice).max(axis=1)
        win = int(SR * 0.25)
        cs = np.cumsum(np.concatenate([np.zeros(win), env.astype(np.float64), np.zeros(win)]))
        env = ((cs[2 * win:] - cs[:-2 * win]) / (2 * win))[: len(env)]        # moving average, O(n)
        duck = 1.0 - 0.76 * np.clip(env * 9, 0, 1)                  # music drops under speech
        out = self.voice * 1.0 + self.fx + self.music * (0.32 * duck[:, None])
        out = np.tanh(out * 1.1)
        pcm = (np.clip(out, -1, 1) * 32000).astype(np.int16)
        with wave.open(path, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())
