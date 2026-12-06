"""Audio for realdrama: cached edge-tts dialogue (reuses knownissues' cache/retry code), a synthesized cinematic score
(string pads, sub hits, risers, all through a convolution reverb) and drama sound effects. 44.1 kHz stereo."""

from __future__ import annotations

import os
import sys
import wave

import numpy as np

RAW = r"C:\AI\realdrama-raw"
os.environ["KI_RAW"] = RAW                      # knownissues.sound caches TTS under KI_RAW\tts
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "knownissues", "engine"))
import sound as _ki  # noqa: E402

SR = _ki.SR
rng = np.random.default_rng(7)


def voice(text, v):
    x = _ki.tts(text, v)
    if v.get("fx") == "scream":
        x = np.tanh(x * 4) * 0.7
    return x


# ------------------------------------------------------------------ dsp helpers
def t_(d):
    return np.arange(int(d * SR)) / SR


def lp(x, a):
    """One-pole low-pass, a in (0,1): smaller = darker."""
    from scipy.signal import lfilter
    return lfilter([a], [1, a - 1], x)


def hp(x, a):
    return x - lp(x, a)


def env(n, att=0.01, rel=0.2):
    e = np.ones(n)
    a, r = int(att * SR), int(rel * SR)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


_IR = None


def reverb(x, wet=0.35, secs=2.6):
    global _IR
    from scipy.signal import fftconvolve
    if _IR is None:
        n = int(secs * SR)
        ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 7, n))
        _IR = lp(ir, 0.25)
        _IR /= np.abs(_IR).sum() ** 0.5 * 12
    y = fftconvolve(x, _IR)[: len(x)]
    return x * (1 - wet) + y * wet * 3


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def saw(f, d, detune=0.0):
    t = t_(d)
    out = 0
    for k, dt in enumerate((-detune, 0, detune)):
        ph = (f * (1 + dt) * t + k * 0.31) % 1
        out = out + (2 * ph - 1)
    return out / 3


# ------------------------------------------------------------------ score
def strings(notes, d, vol=0.18, dark=0.04):
    x = sum(saw(hz(m), d, 0.004) for m in notes) / len(notes)
    x = lp(lp(x, dark), dark * 1.5)
    n = len(x)
    trem = 1 + 0.06 * np.sin(2 * np.pi * 5.2 * t_(d))
    return x * env(n, 0.8, min(1.2, d / 2)) * trem * vol * 6


def sub_hit(vol=0.9):
    d = 2.5
    t = t_(d)
    f = 55 * np.exp(-t * 1.2) + 30
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    n = lp(rng.standard_normal(len(t)), 0.08) * np.exp(-t * 6) * 0.6
    return (x + n) * vol


def riser(d=3.0, vol=0.5):
    t = t_(d)
    nz = rng.standard_normal(len(t))
    a = np.linspace(0.02, 0.5, len(t))
    y = np.zeros_like(nz)
    acc = 0.0
    for i in range(0, len(t), 512):                       # sweeping low-pass, block-wise
        seg = nz[i:i + 512]
        y[i:i + 512] = lp(seg, a[i]) if i == 0 else lp(np.concatenate([[acc], seg]), a[i])[1:]
        acc = y[min(i + 511, len(y) - 1)]
    tone = np.sin(2 * np.pi * np.cumsum(np.linspace(110, 880, len(t))) / SR) * 0.25
    return (y + tone) * (t / d) ** 2 * vol


def piano(m, d=2.5, vol=0.35):
    t = t_(d)
    f = hz(m)
    x = sum(np.sin(2 * np.pi * f * k * t) * (0.6 ** k) for k in range(1, 6))
    return x * np.exp(-t * 2.2) * env(len(t), 0.003, 0.3) * vol


def taiko(vol=0.9):
    t = t_(1.2)
    x = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 8) + 50) / SR) * np.exp(-t * 7)
    x += lp(rng.standard_normal(len(t)), 0.2) * np.exp(-t * 30) * 0.5
    return x * vol


def place(buf, x, t):
    a = int(t * SR)
    if a >= len(buf):
        return
    x = x[: len(buf) - a]
    buf[a:a + len(x)] += x


def cue(name, d):
    """A music bed of length d seconds."""
    out = np.zeros(int(d * SR) + SR)
    if name == "rain":           # D minor, sparse piano over dark pad
        place(out, strings([50, 57, 62], d, 0.12), 0)
        for i, m in enumerate([74, 72, 69, 65, 69, 72, 74, 77, 74, 72, 69, 67]):
            if 1.0 + i * 1.6 < d:
                place(out, piano(m), 1.0 + i * 1.6)
    elif name == "sting":        # betrayal: sub hit + tense cluster
        place(out, sub_hit(0.8), 0)
        place(out, strings([49, 50, 56, 62], d, 0.16, 0.03), 0.1)
        for i in range(int(d / 0.75)):
            place(out, piano(38, 1.0, 0.22), 0.3 + i * 0.75)            # heartbeat-ish low note
    elif name == "mystery":
        place(out, strings([54, 61, 66, 69], d, 0.12, 0.06), 0)
        for i, m in enumerate([85, 81, 78, 85, 90, 85]):
            place(out, piano(m, 3.0, 0.18), 0.2 + i * 0.9)
    elif name == "rise":         # power-up build
        place(out, strings([38, 45, 50], d, 0.2, 0.03), 0)
        place(out, riser(min(d, 9.0), 0.45), max(0, d - 9.0))
        bpm_t = 0.0
        gap = 0.9
        while bpm_t < d:
            place(out, taiko(0.7), bpm_t)
            bpm_t += gap
            gap = max(0.18, gap * 0.9)
    elif name == "hero":         # golden: D major lift
        place(out, sub_hit(1.0), 0)
        for i, ch in enumerate([[50, 57, 62, 66], [55, 59, 62, 67], [52, 57, 61, 64], [50, 57, 62, 66]]):
            if i * 3.0 < d:
                place(out, strings(ch, min(3.6, d - i * 3.0 + 0.5), 0.22, 0.07), i * 3.0)
        for i in range(int(d / 1.5)):
            place(out, taiko(0.5), i * 1.5)
    elif name == "epic":         # dragon
        place(out, sub_hit(1.0), 0)
        place(out, strings([38, 45, 50, 53, 57], d, 0.26, 0.05), 0)
        for i in range(int(d / 0.5)):
            place(out, taiko(0.8 if i % 4 == 0 else 0.45), i * 0.5)
    elif name == "sad":          # heartbreak: slow A-minor piano, long gaps, soft strings underneath
        place(out, strings([45, 52, 57, 60], d, 0.10, 0.04), 0)
        mel = [76, 74, 72, 71, 72, 69, 67, 69, 72, 71, 69, 64]
        for i, m in enumerate(mel * 3):
            if 0.8 + i * 2.1 < d:
                place(out, piano(m, 3.2, 0.26), 0.8 + i * 2.1)
                if i % 4 == 0:
                    place(out, piano(m - 24, 3.5, 0.18), 0.8 + i * 2.1)
    elif name == "tension":      # low heartbeat pulse + thin high drone
        place(out, strings([40, 41, 76], d, 0.13, 0.02), 0)
        for i in range(int(d / 0.86)):
            place(out, sub_hit(0.35), i * 0.86)
            place(out, sub_hit(0.22), i * 0.86 + 0.22)
    elif name == "flash":        # 1974: warm nostalgic F-major piano waltz
        place(out, strings([53, 60, 65, 69], d, 0.09, 0.05), 0)
        for i, m in enumerate([77, 81, 84, 81, 79, 77, 76, 77, 72, 74, 76, 77] * 3):
            if 0.5 + i * 0.7 < d:
                place(out, piano(m, 2.2, 0.20 if i % 3 else 0.28), 0.5 + i * 0.7)
            if i % 3 == 0 and 0.5 + i * 0.7 < d:
                place(out, piano(53 if (i // 3) % 2 == 0 else 48, 2.2, 0.16), 0.5 + i * 0.7)
    elif name == "office":       # mockumentary bed: light bouncy staccato piano in D major, soft and sparse
        prog = [[62, 66, 69], [57, 61, 64], [59, 62, 66], [55, 59, 62]]
        i = 0
        while 0.3 + i * 0.42 < d:
            ch = prog[(i // 8) % 4]
            m = ch[[0, 1, 2, 1][i % 4]] + 12
            place(out, piano(m, 0.35, 0.16 if i % 2 else 0.22), 0.3 + i * 0.42)
            if i % 4 == 0:
                place(out, piano(ch[0] - 12, 0.9, 0.16), 0.3 + i * 0.42)
            i += 1
    elif name == "dark":         # Dexter's inner voice: playful-creepy pizzicato in A minor over a low drone
        place(out, strings([45, 52], d, 0.08, 0.03), 0)
        mel = [69, 72, 76, 72, 69, 68, 71, 74, 71, 68, 69, 72, 76, 81, 76, 72]
        i = 0
        while 0.2 + i * 0.36 < d:
            place(out, piano(mel[i % len(mel)] + 12, 0.4, 0.2), 0.2 + i * 0.36)
            if i % 4 == 0:
                place(out, piano(45, 0.4, 0.16), 0.2 + i * 0.36)
            i += 1
    elif name == "bumper":       # multi-cam scene bumper: slap-bass riff + snare, then nothing (the laughs carry it)
        for j, (m, at) in enumerate([(40, 0.0), (40, 0.18), (47, 0.36), (45, 0.54), (43, 0.72), (40, 0.95)]):
            place(out, lp(saw(hz(m), 0.16), 0.12) * env(int(0.16 * SR), 0.003, 0.06) * 0.5, at)
            place(out, piano(m + 24, 0.4, 0.12), at)
        place(out, taiko(0.35), 0.95)
    elif name == "assemble":     # superhero spoof: big brass-ish strings + taiko pulse in D minor
        place(out, sub_hit(0.9), 0)
        place(out, strings([38, 45, 50, 53], d, 0.2, 0.06), 0)
        for i in range(int(d / 0.75)):
            place(out, taiko(0.6 if i % 2 == 0 else 0.35), i * 0.75)
    elif name == "silence":      # dead air for a dramatic beat (the room tone of the clip carries it)
        pass
    out = reverb(out, 0.4)
    return out


# ------------------------------------------------------------------ effects
def sfx(name):
    if name == "thunder":
        t = t_(4.0)
        x = lp(rng.standard_normal(len(t)), 0.03) * (np.exp(-t * 1.0) + 0.6 * np.exp(-((t - 0.25) ** 2) * 40))
        x += lp(rng.standard_normal(len(t)), 0.4) * np.exp(-t * 18) * 0.6
        return reverb(x * 3.0, 0.5)
    if name == "doorbell":
        x = piano(88, 1.6, 0.4)
        x[int(0.18 * SR):] += piano(84, 1.6 - 0.18, 0.4)[: len(x) - int(0.18 * SR)]
        return reverb(x, 0.3)
    if name == "scan":
        t = t_(1.0)
        return np.sin(2 * np.pi * np.cumsum(np.linspace(600, 2400, len(t))) / SR) * env(len(t), 0.02, 0.3) * 0.25
    if name == "beep":
        t = t_(0.12)
        return np.sign(np.sin(2 * np.pi * 1800 * t)) * env(len(t), 0.002, 0.03) * 0.12
    if name == "whoosh":
        t = t_(0.7)
        return hp(rng.standard_normal(len(t)), 0.3) * np.sin(np.pi * t / 0.7) ** 2 * 0.5
    if name == "chime":
        return reverb(sum(piano(m, 3.0, 0.2) for m in (84, 88, 91, 96)), 0.5)
    if name == "rumble":
        t = t_(5.0)
        return lp(rng.standard_normal(len(t)), 0.01) * 6 * env(len(t), 1.0, 1.5)
    if name == "crackle":
        t = t_(3.0)
        x = np.zeros(len(t))
        for _ in range(140):
            i = rng.integers(0, len(t) - 400)
            x[i:i + 400] += hp(rng.standard_normal(400), 0.5) * np.exp(-np.arange(400) / 60) * rng.uniform(0.2, 0.8)
        return x * 0.6
    if name == "sizzle":
        t = t_(3.0)
        return hp(rng.standard_normal(len(t)), 0.6) * (0.6 + 0.4 * rng.random(len(t))) * env(len(t), 0.1, 0.5) * 0.3
    if name in ("scream", "scream_far"):
        far = name == "scream_far"
        d = 5.0
        t = t_(d)
        f0 = 170 + 40 * (t / d) + 6 * np.sin(2 * np.pi * 5 * t)
        ph = 2 * np.pi * np.cumsum(f0) / SR
        x = sum(np.sin(k * ph) / k for k in range(1, 18))
        for fm in (700, 1150, 2600):                                       # crude "AH" formants
            x = x + 0.5 * lp(x * np.sin(2 * np.pi * fm * t), 0.3)
        x = np.tanh(x * 2.5) + hp(rng.standard_normal(len(t)), 0.5) * 0.25
        x = x * env(len(t), 0.25, 0.6) * 0.5
        if far:
            x = lp(x, 0.12) * 0.35
        return reverb(x, 0.45)
    if name == "pop":
        t = t_(0.6)
        return (hp(rng.standard_normal(len(t)), 0.4) * np.exp(-t * 25) + np.sin(2 * np.pi * 90 * t) * np.exp(-t * 12)) * 0.8
    if name == "aura":
        t = t_(5.0)
        x = lp(rng.standard_normal(len(t)), 0.05) * 4 * (1 + 0.3 * np.sin(2 * np.pi * 3 * t))
        x += np.sin(2 * np.pi * 55 * t) * 0.3 + np.sin(2 * np.pi * 110.5 * t) * 0.15
        return x * env(len(t), 0.4, 1.0) * 0.5
    if name == "roar":
        d = 3.5
        t = t_(d)
        f0 = 70 + 30 * np.sin(np.pi * t / d)
        ph = 2 * np.pi * np.cumsum(f0) / SR
        x = np.tanh(sum(np.sin(k * ph) / k for k in range(1, 30)) * 3)
        x = lp(x + lp(rng.standard_normal(len(t)), 0.1) * 2, 0.15) * env(len(t), 0.3, 1.2)
        return reverb(x * 1.4, 0.5)
    if name == "hit":
        x = sub_hit(1.0)
        x[: int(1.2 * SR)] += taiko(1.0)
        return reverb(x, 0.4)
    raise KeyError(name)


def rain_bed(d):
    t = t_(d)
    x = lp(rng.standard_normal(len(t)), 0.35) * 0.06
    for _ in range(int(d * 25)):
        i = rng.integers(0, len(t) - 200)
        x[i:i + 200] += hp(rng.standard_normal(200), 0.7) * np.exp(-np.arange(200) / 30) * rng.uniform(0.02, 0.08)
    return x


# ------------------------------------------------------------------ mix
class Mix:
    def __init__(self, dur):
        self.n = int(SR * (dur + 2))
        self.v = np.zeros(self.n)
        self.m = np.zeros(self.n)
        self.f = np.zeros(self.n)

    def add(self, bus, x, t, gain=1.0):
        place(getattr(self, bus), np.asarray(x, dtype=np.float64) * gain, t)

    def write(self, path, dur):
        e = np.abs(self.v)
        win = int(SR * 0.3)
        cs = np.cumsum(np.concatenate([np.zeros(win), e, np.zeros(win)]))
        e = ((cs[2 * win:] - cs[:-2 * win]) / (2 * win))[: self.n]
        duck = 1.0 - 0.6 * np.clip(e * 10, 0, 1)
        out = self.v * 1.0 + self.f * 0.8 + self.m * 0.55 * duck
        out = out[: int(SR * dur)]
        out = np.tanh(out * 1.2) * 0.95
        st = np.stack([out, out], 1)
        pcm = (np.clip(st, -1, 1) * 32000).astype(np.int16)
        with wave.open(path, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm.tobytes())
