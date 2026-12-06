"""Sound for SPARE: cached neural voices (edge-tts), a small soft-synth score by mood, effects, stereo mix."""

from __future__ import annotations

import asyncio
import hashlib
import os
import subprocess
import time
import wave

import numpy as np

SR = 44100
RAW = os.environ.get("SP_RAW", r"D:\spare-raw")
TTS_DIR = os.path.join(RAW, "tts")
os.makedirs(TTS_DIR, exist_ok=True)

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:  # pragma: no cover
    FFMPEG = "ffmpeg"


# ------------------------------------------------------------------ voices
def _decode(path):
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def _trim(x, thr=0.012):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x[: SR // 10]
    return x[max(0, idx[0] - int(SR * 0.02)): min(len(x), idx[-1] + int(SR * 0.08))]


def tts_path(text, v):
    key = hashlib.sha1(f"{v['voice']}|{v['rate']}|{v['pitch']}|{text}".encode()).hexdigest()[:20]
    return os.path.join(TTS_DIR, key + ".mp3")


async def _synth(text, v, path):
    import edge_tts
    await edge_tts.Communicate(text, v["voice"], rate=v["rate"], pitch=v["pitch"]).save(path)


def tts_fetch(text, v, tries=10):
    """Make sure the line is in the cache. The service throttles, so back off and retry."""
    path = tts_path(text, v)
    if os.path.exists(path) and os.path.getsize(path) > 500:
        return path
    last = None
    for attempt in range(tries):
        try:
            asyncio.run(_synth(text, v, path))
            if os.path.getsize(path) > 500:
                return path
        except Exception as e:
            last = e
        time.sleep(2 + attempt * 3)
    raise RuntimeError(f"TTS failed: {text!r}: {last}")


def tts(text, v):
    x = _trim(_decode(tts_fetch(text, v)))
    peak = float(np.max(np.abs(x))) or 1.0
    x = x / peak * 0.85
    if v.get("fx") == "small":                       # Patch: thin, bright, slightly ring-modulated
        t = np.arange(len(x)) / SR
        x = x * (0.8 + 0.2 * np.sin(2 * np.pi * 140 * t))
        x = np.concatenate([[0], np.diff(x)]) * 2.2 + x * 0.55
        x = x / (np.max(np.abs(x)) or 1) * 0.8
    elif v.get("fx") == "jar":                       # Trey: a head in a jar, muffled glass with a little slosh
        k = 9
        lp = np.convolve(x, np.ones(k) / k, mode="same")
        d1, d2 = int(SR * 0.011), int(SR * 0.017)
        y = lp.copy()
        y[d1:] += lp[:-d1] * 0.42
        y[d2:] += lp[:-d2] * 0.28
        t = np.arange(len(y)) / SR
        y = y * (0.9 + 0.1 * np.sin(2 * np.pi * 4.5 * t))
        x = y / (np.max(np.abs(y)) or 1) * 0.85
    elif v.get("fx") == "phone":
        x = np.concatenate([[0], np.diff(x)]) * 3.0
        x = np.tanh(x * 3) * 0.5
    return x


def mouth(x, fps):
    """Mouth shape 0..2 per video frame, from loudness."""
    hop = SR // 12
    n = max(1, len(x) // hop)
    rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(n)])
    rms = rms / (rms.max() or 1.0)
    lv = np.where(rms < 0.16, 0, np.where(rms < 0.52, 1, 2))
    return [int(lv[min(n - 1, int(i / fps * 12))]) for i in range(int(len(x) / SR * fps) + 1)]


# ------------------------------------------------------------------ instruments
def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _t(d):
    return np.arange(int(SR * d)) / SR


def _fade(x, k=220):
    k = min(k, len(x) // 2)
    if k > 0:
        x[-k:] *= np.linspace(1, 0, k)
        x[:min(k, 60)] *= np.linspace(0, 1, min(k, 60))
    return x


def epiano(m, d, vel=1.0):
    t = _t(d)
    f = hz(m)
    mod = np.sin(2 * np.pi * f * 14 * t) * np.exp(-t * 30) * 0.5 + np.sin(2 * np.pi * f * t) * np.exp(-t * 3) * 1.1
    x = np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 2.4)
    x += 0.25 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 5)
    return _fade(x * 0.32 * vel)


def bass(m, d, vel=1.0):
    t = _t(d)
    f = hz(m)
    x = np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 9)) * np.exp(-t * 4.5)
    click = np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 70) * 0.3
    return _fade((x + click) * 0.55 * vel)


def pluck(m, d, vel=1.0):
    t = _t(d)
    f = hz(m)
    x = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (7 + 5 * k)) / k for k in (1, 2, 3, 4))
    return _fade(x * 0.3 * vel)


def pad(m, d, vel=1.0):
    t = _t(d)
    f = hz(m)
    x = sum(np.sin(2 * np.pi * f * dt * t + ph) for dt, ph in ((1.0, 0), (1.006, 1.3), (0.995, 2.1), (2.001, 0.5)))
    env = np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.6).clip(0, 1)
    return x * env * 0.07 * vel


def kick(vel=1.0):
    t = _t(0.22)
    return np.sin(2 * np.pi * (48 + 90 * np.exp(-t * 32)) * t) * np.exp(-t * 16) * 0.8 * vel


def _noise(d, seed):
    return np.random.default_rng(seed).uniform(-1, 1, int(SR * d))


def snare(vel=1.0, seed=1):
    t = _t(0.16)
    n = _noise(0.16, seed)
    n = n - np.concatenate([[0], n[:-1]]) * 0.6
    return (n * np.exp(-t * 26) * 0.32 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 34) * 0.25) * vel


def hat(vel=1.0, seed=2, d=0.04):
    n = _noise(d, seed)
    n = np.diff(np.concatenate([[0], n]))
    return n * np.exp(-_t(d) * 90) * 0.16 * vel


def rim(vel=1.0):
    t = _t(0.05)
    return (np.sin(2 * np.pi * 1700 * t) + np.sin(2 * np.pi * 820 * t)) * np.exp(-t * 90) * 0.16 * vel


# ------------------------------------------------------------------ effects
def sfx(name):
    if name == "beep":          # the Console
        return np.concatenate([_fade(np.sin(2 * np.pi * 1320 * _t(0.07)) * 0.3),
                               _fade(np.sin(2 * np.pi * 1760 * _t(0.12)) * 0.3)])
    if name == "pop":
        t = _t(0.09)
        return np.sin(2 * np.pi * (500 + 2600 * t / 0.09) * t) * np.exp(-t * 28) * 0.5
    if name == "thud":
        t = _t(0.5)
        return np.sin(2 * np.pi * (40 + 70 * np.exp(-t * 20)) * t) * np.exp(-t * 7) * 0.9 + _noise(0.5, 3) * np.exp(-t * 30) * 0.2
    if name == "drip":
        t = _t(0.12)
        one = np.sin(2 * np.pi * (900 + 3200 * t) * t) * np.exp(-t * 34) * 0.4
        return np.concatenate([one, np.zeros(int(SR * 0.35)), one * 0.7])
    if name == "splash":
        t = _t(0.7)
        n = _noise(0.7, 5)
        return n * np.exp(-t * 6) * np.minimum(1, t / 0.03) * 0.4
    if name == "ding":
        t = _t(0.9)
        return (np.sin(2 * np.pi * 1568 * t) + 0.5 * np.sin(2 * np.pi * 3136 * t)) * np.exp(-t * 5) * 0.3
    if name == "whoosh":
        t = _t(0.5)
        n = np.cumsum(_noise(0.5, 6))
        n = n - np.linspace(n[0], n[-1], len(n))
        n = np.diff(np.concatenate([[0], n]))
        return n * np.sin(np.pi * t / 0.5) ** 2 * 0.35
    if name == "boom":
        t = _t(1.2)
        return np.sin(2 * np.pi * (34 + 50 * np.exp(-t * 9)) * t) * np.exp(-t * 3) * 0.9 + _noise(1.2, 7) * np.exp(-t * 5) * 0.3
    if name == "buzz":
        t = _t(0.4)
        return np.sign(np.sin(2 * np.pi * 110 * t)) * 0.22 * np.minimum(1, (0.4 - t) / 0.05)
    if name == "sting":         # scene button
        return np.concatenate([pluck(72, 0.12), pluck(67, 0.3)])
    if name == "ring":
        t = _t(0.5)
        x = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * 0.18 * (np.sin(2 * np.pi * 22 * t) > 0)
        return np.concatenate([x, np.zeros(int(SR * 0.2)), x])
    if name == "zap":
        t = _t(0.3)
        return np.sign(np.sin(2 * np.pi * (1800 - 4500 * t) * t)) * np.exp(-t * 9) * 0.25
    if name == "gasp":
        t = _t(0.4)
        return _noise(0.4, 9) * np.sin(np.pi * t / 0.4) * 0.12
    if name == "honk":
        t = _t(0.42)
        f = 330 + 90 * np.sin(np.pi * t / 0.42)
        ph = np.cumsum(f) / SR
        x = ((ph % 1.0) * 2 - 1) * 0.5 + np.sin(2 * np.pi * ph * 2) * 0.3
        return np.tanh(x * 2.5) * np.sin(np.pi * t / 0.42) ** 0.5 * 0.38
    if name == "stamp":
        t = _t(0.3)
        return np.sin(2 * np.pi * 70 * t) * np.exp(-t * 20) * 0.9 + _noise(0.3, 4) * np.exp(-t * 60) * 0.4
    if name == "applause":
        d = 1.6
        t = _t(d)
        out = np.zeros(len(t))
        rng = np.random.default_rng(11)
        for c in rng.uniform(0, d - 0.05, 260):
            a = int(c * SR)
            clap = rng.uniform(-1, 1, int(SR * 0.02)) * np.exp(-np.arange(int(SR * 0.02)) / SR * 220)
            out[a:a + len(clap)] += clap[: len(out) - a] * rng.uniform(0.3, 1.0)
        return out * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.5) * 0.22
    if name == "slam":          # zine slam: a heavy hit plus paper
        t = _t(0.6)
        return (np.sin(2 * np.pi * (45 + 120 * np.exp(-t * 30)) * t) * np.exp(-t * 9) * 0.9
                + _noise(0.6, 12) * np.exp(-t * 22) * 0.35)
    if name == "snip":          # scissors
        t = _t(0.08)
        one = _noise(0.08, 13) * np.exp(-t * 60) * 0.5 + np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 80) * 0.2
        return np.concatenate([one, np.zeros(int(SR * 0.06)), one * 0.8])
    if name == "scratch":       # record scratch
        t = _t(0.45)
        f = 300 + 900 * np.abs(np.sin(2 * np.pi * 3.3 * t))
        ph = np.cumsum(f) / SR
        return np.tanh(np.sin(2 * np.pi * ph) * 3 + _noise(0.45, 14) * 1.5) * np.exp(-t * 4) * 0.3
    if name == "tape":          # tape rip
        t = _t(0.35)
        return _noise(0.35, 15) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 70 * t))) * np.exp(-t * 7) * 0.35
    if name == "heartbeat":
        return np.concatenate([kick(0.9), np.zeros(int(SR * 0.08)), kick(0.6), np.zeros(int(SR * 0.4))])
    if name == "flatline":
        t = _t(2.0)
        return np.sin(2 * np.pi * 1000 * t) * 0.18 * np.minimum(1, (2.0 - t) / 0.2)
    return sfx("pop")


# ------------------------------------------------------------------ score
MAJ = [0, 2, 4, 5, 7, 9, 11]
MIN = [0, 2, 3, 5, 7, 8, 10]
DOR = [0, 2, 3, 5, 7, 9, 10]
_ = None

# patterns are on an eighth-note grid, one bar = 8 steps; chord tones are indexes 0..3 (root, third, fifth, seventh)
MOODS = dict(
    office=dict(bpm=112, scale=DOR, root=38, prog=[0, 3, 0, 4], bass=[0, _, 2, 3, 0, _, 1, 2], comp=[_, _, 1, _, _, 1, _, _],
                drums="brush", lead=[], gain=0.9),
    theme=dict(bpm=152, scale=MIN, root=40, prog=[0, 5, 3, 4], bass=[0, 0, 0, 0, 0, 0, 2, 1], comp=[1, _, 1, _, 1, _, 1, 1],
               drums="full", lead=[7, _, 7, 9, 10, 9, 7, _, 4, _, 4, 5, 7, _, _, _, 7, _, 7, 9, 10, 12, 10, 9, 7, _, 5, 4, 2, _, _, _],
               gain=1.0),
    cozy=dict(bpm=84, scale=MAJ, root=41, prog=[0, 5, 3, 4], bass=[0, _, _, _, 2, _, _, _], comp=[1, _, _, 1, _, _, 1, _],
              drums="none", lead=[], gain=0.9),
    happy=dict(bpm=132, scale=MAJ, root=43, prog=[0, 3, 4, 0], bass=[0, 2, 0, 2, 0, 2, 1, 2], comp=[_, 1, _, 1, _, 1, _, 1],
               drums="full", lead=[4, 4, 5, 7, _, 7, 5, 4, 2, 2, 4, 5, _, _, _, _], gain=0.9),
    sneaky=dict(bpm=104, scale=MIN, root=40, prog=[0, 0, 3, 4], bass=[0, _, _, 0, _, 2, _, 1], comp=[_, _, 1, _, _, _, 1, _],
                drums="rim", lead=[_, 7, _, _, 6, _, _, _, _, 4, _, _, 5, _, 4, _], gain=0.9),
    tense=dict(bpm=76, scale=MIN, root=36, prog=[0, 0, 5, 0], bass=[0, _, _, _, _, _, 0, _], comp=[], drums="heart",
               lead=[], gain=1.0, pad=True),
    chaos=dict(bpm=164, scale=MIN, root=40, prog=[0, 0, 5, 4], bass=[0, 0, 2, 0, 0, 3, 2, 1], comp=[1, _, 1, _, 1, _, 1, 1],
               drums="full", lead=[7, 9, 7, 4, 7, 9, 11, 9], gain=0.95),
    sad=dict(bpm=62, scale=MIN, root=41, prog=[0, 5, 2, 4], bass=[0, _, _, _, _, _, _, _], comp=[1, _, _, _, 1, _, _, _],
             drums="none", lead=[4, _, 2, _, 0, _, _, _, 2, _, 4, _, 7, _, _, _, 5, _, 4, _, 2, _, _, _, 0, _, _, _, _, _, _, _],
             gain=1.0, pad=True),
    wonder=dict(bpm=92, scale=MAJ, root=38, prog=[0, 4, 5, 3], bass=[0, _, _, _, _, _, _, _], comp=[0, 1, 2, 3, 2, 1, 2, 3],
                drums="none", lead=[], gain=0.9, pad=True),
)
_cache = {}


def _deg(scale, d):
    return scale[d % 7] + 12 * (d // 7)


def score(mood, dur):
    c = MOODS.get(mood) or MOODS["office"]
    s8 = 60.0 / c["bpm"] / 2
    n = int(SR * (dur + 3))
    out = np.zeros(n)

    def put(x, t, g=1.0):
        a = int(t * SR)
        if a < n:
            x = x[: n - a]
            out[a:a + len(x)] += x * g

    k, t = 0, 0.0
    while t < dur:
        bar, pos = divmod(k, 8)
        ch = c["prog"][bar % len(c["prog"])]
        tones = [_deg(c["scale"], ch + j) for j in (0, 2, 4, 6)]
        swing = s8 * 0.14 if (pos % 2 and c["drums"] in ("brush", "rim")) else 0.0
        tt = t + swing
        b = c["bass"][pos] if c["bass"] else None
        if b is not None:
            long = c["bass"].count(None) >= 6
            put(bass(c["root"] + tones[b], s8 * (7 if long else 1.7)), tt, 0.9)
        cp = c["comp"][pos] if c["comp"] else None
        if cp is not None:
            if mood == "wonder":
                put(pluck(c["root"] + 24 + tones[cp], s8 * 3), tt, 0.5)
            else:
                for j in (1, 2, 3):
                    put(epiano(c["root"] + 24 + tones[j], s8 * (3.5 if c["drums"] == "none" else 1.3)), tt, 0.33)
        if c.get("pad") and pos == 0:
            for j in (0, 2):
                put(pad(c["root"] + 12 + tones[j], s8 * 8.4), t, 1.0)
        if c["lead"]:
            ld = c["lead"][k % len(c["lead"])]
            if ld is not None:
                m = c["root"] + 36 + _deg(c["scale"], ld)
                put(epiano(m, s8 * 3.2) if mood == "sad" else pluck(m, s8 * 2.2), tt, 0.7)
        dr = c["drums"]
        if dr == "full":
            if pos in (0, 5):
                put(kick(), t, 0.8)
            if pos in (2, 6):
                put(snare(seed=k), t, 0.8)
            put(hat(seed=k, vel=1.0 if pos % 2 == 0 else 0.6), tt, 1.0)
        elif dr == "brush":
            if pos in (0, 4):
                put(kick(0.5), t, 0.6)
            if pos in (2, 6):
                put(rim(), tt, 0.8)
            put(hat(seed=k, vel=0.55), tt, 1.0)
        elif dr == "rim":
            if pos in (2, 7):
                put(rim(), tt, 0.9)
            if pos % 2 == 0:
                put(hat(seed=k, vel=0.4), tt, 1.0)
        elif dr == "heart":
            if pos in (0, 1):
                put(kick(0.7 if pos == 0 else 0.45), t, 0.8)
        t += s8
        k += 1
    return out[: int(SR * dur)] * c["gain"]


# ------------------------------------------------------------------ mix
class Mix:
    def __init__(self, dur):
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

    def effect(self, x, t, gain=0.6, pan=0.0):
        self._add(self.fx, x, t, gain, pan)

    def song(self, mood, t0, t1, gain=1.0):
        if t1 - t0 < 0.3:
            return
        x = score(mood, t1 - t0 + 0.8)
        k = int(SR * 0.35)
        x[:k] *= np.linspace(0, 1, k)
        k2 = int(SR * 0.8)
        x[-k2:] *= np.linspace(1, 0, k2)
        self._add(self.music, x, t0, gain, 0.0)

    def write(self, path):
        env = np.abs(self.voice).max(axis=1)
        win = int(SR * 0.25)
        cs = np.cumsum(np.concatenate([np.zeros(win), env.astype(np.float64), np.zeros(win)]))
        env = ((cs[2 * win:] - cs[:-2 * win]) / (2 * win))[: len(env)]
        duck = 1.0 - 0.72 * np.clip(env * 9, 0, 1)
        out = self.voice + self.fx + self.music * (0.5 * duck[:, None])
        out = np.tanh(out * 1.1)
        pcm = (np.clip(out, -1, 1) * 32000).astype(np.int16)
        with wave.open(path, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())
