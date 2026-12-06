"""The sound-effect kit for the promo films, synthesised (no samples, nothing licensed).

Every animated event in a film has a cue: a card arriving (whoosh-soft), a pop, a click, a key, a tick,
a whip between shots, a riser into a payoff, an impact on it. Short, clean and quiet, so they sit under
the music like a real editor's sound design rather than on top of it.

    python recaphub-promo/audio/sfx.py        # -> recaphub-promo/motion/public/sfx/*.wav
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("song", HERE / "song.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
SR, tt, norm, fade_edges, lowpass, highpass, bandpass, write_wav = S.SR, S.tt, S.norm, S.fade_edges, S.lowpass, S.highpass, S.bandpass, S.write_wav
OUT = HERE.parent / "motion" / "public" / "sfx"
rng = np.random.default_rng(11)


def sweep_noise(dur, f0, f1, width=0.5, shape=1.0):
    """Noise through a moving band (log sweep f0 -> f1), windowed STFT."""
    n = int(dur * SR)
    noise = rng.standard_normal(n + 4096)
    win, hop = 1024, 256
    w = np.sqrt(np.hanning(win))
    out = np.zeros(n + 4096)
    lf = np.log(np.fft.rfftfreq(win, 1 / SR) + 1)
    for i in range(0, n, hop):
        p = (i / n) ** shape
        fc = f0 * (f1 / f0) ** p
        mask = np.exp(-((lf - np.log(fc)) ** 2) / (2 * width ** 2))
        out[i:i + win] += np.fft.irfft(np.fft.rfft(noise[i:i + win] * w) * mask, win) * w
    return out[:n]


def env(n, attack, release, peak=0.5):
    """Swell to `peak` (fraction of length) then fall."""
    x = np.linspace(0, 1, n)
    up = np.clip(x / max(peak, 1e-3), 0, 1) ** attack
    down = np.clip((1 - x) / max(1 - peak, 1e-3), 0, 1) ** release
    return up * down


def stereo(x, width=0.25):
    d = int(0.004 * SR)
    l = x
    r = np.concatenate([np.zeros(d), x[:-d]]) if d else x
    return np.stack([l * (1 - width / 2), r * (1 - width / 2) + l * width / 2])


def whoosh():
    x = sweep_noise(0.62, 300, 2600, 0.6, 0.8) * env(int(0.62 * SR), 1.6, 1.4, 0.55)
    return stereo(norm(lowpass(x, 6000), 0.8))


def whoosh_soft():
    x = sweep_noise(0.5, 250, 1500, 0.55) * env(int(0.5 * SR), 1.5, 1.6, 0.5)
    return stereo(norm(lowpass(x, 3500), 0.55))


def whip():
    n = int(0.26 * SR)
    x = sweep_noise(0.26, 900, 7000, 0.5, 0.6) * env(n, 2.2, 1.0, 0.7)
    t = tt(0.26)
    x += np.sin(2 * np.pi * np.cumsum(180 + 400 * t / 0.26) / SR) * env(n, 1, 3, 0.75) * 0.25
    return stereo(norm(x, 0.8), 0.5)


def swish():
    n = int(0.3 * SR)
    x = highpass(sweep_noise(0.3, 2000, 6000, 0.6), 1500) * env(n, 1.3, 2.0, 0.4)
    return stereo(norm(x, 0.45))


def pop():
    return norm(S.sfx_pop(), 0.7)


def pop_soft():
    t = tt(0.1)
    f = 330 + 360 * (1 - np.exp(-t * 45))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 42)
    return fade_edges(norm(x, 0.55), 0.001, 0.01)


def click():
    t = tt(0.12)
    x = np.zeros_like(t)
    for d, g in ((0.0, 1.0), (0.055, 0.55)):
        tau = np.clip(t - d, 0, None)
        on = t >= d
        x += on * g * (bandpass(rng.standard_normal(len(t)), 2000, 9000) * np.exp(-tau * 900) + 0.6 * np.sin(2 * np.pi * 1900 * tau) * np.exp(-tau * 700))
    return fade_edges(norm(x, 0.8), 0.0002, 0.01)


def tick():
    return norm(S.tick(), 0.5)


def key():
    return norm(S.sfx_key(), 0.5)


def bell(freqs, dur, decay, gains=None):
    t = tt(dur)
    gains = gains or [1] * len(freqs)
    x = sum(g * np.sin(2 * np.pi * f * t) * np.exp(-t * decay * (1 + i * 0.6)) for i, (f, g) in enumerate(zip(freqs, gains)))
    return fade_edges(norm(x), 0.001, 0.05)


def ding():
    f = 1318.5
    return stereo(norm(bell([f, f * 2.76, f * 5.4], 1.2, 3.2, [1, 0.35, 0.12]), 0.5))


def chime():
    a = bell([1318.5, 1318.5 * 2.76], 1.0, 3.5, [1, 0.3])
    b = bell([1975.5, 1975.5 * 2.76], 1.0, 3.5, [1, 0.3])
    d = int(0.09 * SR)
    x = np.zeros(len(a) + d)
    x[: len(a)] += a
    x[d:] += b * 0.8
    return stereo(norm(x, 0.5), 0.4)


def riser():
    return stereo(norm(S.riser(1.6, 300, 7000), 0.6), 0.4)


def impact():
    t = tt(1.1)
    f = 34 + 46 * np.exp(-t * 11)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.4)
    air = lowpass(rng.standard_normal(len(t)), 3000) * np.exp(-t * 14) * 0.45
    x = np.tanh(1.5 * (boom + air))
    return stereo(fade_edges(norm(x, 0.85), 0.0005, 0.2), 0.3)


def thud():
    t = tt(0.28)
    f = 55 + 70 * np.exp(-t * 40)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 16)
    x += lowpass(rng.standard_normal(len(t)), 1200) * np.exp(-t * 80) * 0.3
    return fade_edges(norm(x, 0.7), 0.0005, 0.02)


def shimmer():
    t = tt(1.0)
    x = np.zeros_like(t)
    for k in range(14):
        a = rng.uniform(0, 0.45)
        f = rng.uniform(2600, 7600)
        tau = np.clip(t - a, 0, None)
        x += (t >= a) * np.sin(2 * np.pi * f * tau) * np.exp(-tau * rng.uniform(7, 14)) * rng.uniform(0.3, 1)
    return stereo(fade_edges(norm(x, 0.35), 0.002, 0.1), 0.7)


def snap():
    t = tt(0.07)
    x = bandpass(rng.standard_normal(len(t)), 1800, 5200) * np.exp(-t * 160)
    return fade_edges(norm(x, 0.65), 0.0002, 0.01)


def slide():
    n = int(0.4 * SR)
    x = bandpass(rng.standard_normal(n), 400, 3000) * env(n, 1.2, 1.8, 0.35)
    return stereo(norm(x, 0.4))


def bubble():
    t = tt(0.12)
    f = 500 + 900 * (t / 0.12) ** 1.5
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 26)
    return fade_edges(norm(x, 0.5), 0.002, 0.01)


def page():
    n = int(0.32 * SR)
    x = sweep_noise(0.32, 1200, 4500, 0.7) * env(n, 0.9, 2.5, 0.3)
    return stereo(norm(x, 0.45))


def stamp():
    a = thud()
    b = click()
    x = np.zeros(max(len(a), len(b)))
    x[: len(a)] += a
    x[: len(b)] += b * 0.6
    return norm(x, 0.7)


def glitch():
    """Bit-crushed noise bursts with stutter: digital glitch transitions."""
    n = int(0.42 * SR)
    x = np.zeros(n)
    pos = 0
    while pos < n:
        ln = int(rng.uniform(0.012, 0.05) * SR)
        f = rng.uniform(200, 3000)
        seg = np.sign(np.sin(2 * np.pi * f * np.arange(ln) / SR)) * rng.uniform(0.3, 1)
        seg += rng.standard_normal(ln) * rng.uniform(0, 0.6)
        x[pos:pos + ln] = seg[: n - pos] if rng.random() > 0.25 else 0
        pos += ln
    x = np.round(x * 6) / 6
    return stereo(fade_edges(norm(x, 0.45), 0.001, 0.02), 0.6)


def shutter():
    a = click()
    b = snap()
    x = np.zeros(int(0.2 * SR))
    x[: len(a)] += a * 0.7
    d = int(0.07 * SR)
    x[d:d + len(b)] += b[: len(x) - d]
    return norm(x, 0.6)


def tape_stop():
    t = tt(0.9)
    rate = np.clip(1 - t / 0.9, 0, 1) ** 1.6
    ph = np.cumsum(220 * rate) / SR
    x = (np.sin(2 * np.pi * ph) + 0.5 * np.sin(4 * np.pi * ph) + 0.3 * np.sin(2 * np.pi * ph * 3.01)) * rate
    return stereo(fade_edges(norm(lowpass(x, 3000), 0.6), 0.002, 0.05), 0.2)


def sub_drop():
    t = tt(1.6)
    f = 30 + 90 * np.exp(-t * 2.2)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    return stereo(fade_edges(norm(np.tanh(2 * x), 0.85), 0.002, 0.2), 0.1)


def reverse():
    """A reversed cymbal swell into a hit."""
    n = int(1.2 * SR)
    x = highpass(rng.standard_normal(n), 3500) * np.linspace(0, 1, n) ** 3
    return stereo(fade_edges(norm(x, 0.5), 0.01, 0.005), 0.7)


def zap():
    t = tt(0.22)
    f = 2400 * np.exp(-t * 18) + 120
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 12)
    return stereo(fade_edges(norm(lowpass(x, 7000), 0.4), 0.0005, 0.02), 0.3)


def buzz():
    """A phone vibrating on a table: two short rattles."""
    t = tt(0.5)
    gate = ((t % 0.25) < 0.16).astype(float)
    x = (np.sin(2 * np.pi * 170 * t) + 0.4 * np.sign(np.sin(2 * np.pi * 340 * t))) * gate
    return fade_edges(norm(lowpass(x, 1800), 0.4), 0.002, 0.02)


def scribble():
    """Pen on paper."""
    n = int(0.7 * SR)
    am = 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(rng.uniform(6, 14, n)) / SR)
    x = bandpass(rng.standard_normal(n), 2500, 9000) * am * env(n, 0.6, 0.8, 0.3)
    return stereo(norm(x, 0.3), 0.2)


def boom():
    """A cinematic hit: sub boom + a short noise crack + a long tail."""
    a = impact()
    b = sub_drop()
    n = max(a.shape[1], b.shape[1])
    x = np.zeros((2, n))
    x[:, : a.shape[1]] += a
    x[:, : b.shape[1]] += b * 0.7
    return norm(x, 0.9)


def harp(m: int):
    """Karplus-Strong plucked string at MIDI note m (S23: one per string, A minor pentatonic)."""
    f = 440 * 2 ** ((m - 69) / 12)
    n = int(1.8 * SR)
    p = int(SR / f)
    buf = rng.uniform(-1, 1, p)
    buf = lowpass(buf, 5000) if p > 64 else buf
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.996 * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    t = tt(1.8)
    out *= np.exp(-t * 1.6)
    return stereo(fade_edges(norm(lowpass(out, 6000), 0.5), 0.0005, 0.2), 0.3)


def boing():
    """Jelly landing: a sine whose pitch wobbles down like a spring."""
    t = tt(0.45)
    f = 180 + 120 * np.exp(-t * 6) * (1 + 0.5 * np.sin(2 * np.pi * 14 * t))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    x += lowpass(rng.standard_normal(len(t)), 900) * np.exp(-t * 60) * 0.3
    return fade_edges(norm(x, 0.6), 0.001, 0.03)


def squish():
    """Wet squelch: filtered noise with a fast band sweep down."""
    x = sweep_noise(0.22, 2400, 300, 0.5, 0.6) * env(int(0.22 * SR), 0.6, 1.8, 0.2)
    t = tt(0.22)
    x += np.sin(2 * np.pi * np.cumsum(220 * np.exp(-t * 9) + 70) / SR) * np.exp(-t * 18) * 0.4
    return stereo(norm(x, 0.5), 0.2)


def fold():
    """A paper flap landing: soft slap + paper crackle."""
    t = tt(0.25)
    slap = lowpass(rng.standard_normal(len(t)), 2200) * np.exp(-t * 55)
    crack = bandpass(rng.standard_normal(len(t)), 2500, 8000) * np.exp(-t * 30) * 0.35
    body = np.sin(2 * np.pi * np.cumsum(120 * np.exp(-t * 20) + 60) / SR) * np.exp(-t * 26) * 0.6
    return stereo(fade_edges(norm(slap + crack + body, 0.7), 0.0003, 0.03), 0.25)


def tock():
    """Wood block (the pendulum clock)."""
    t = tt(0.18)
    x = np.sin(2 * np.pi * 820 * t) * np.exp(-t * 45) + 0.5 * np.sin(2 * np.pi * 1630 * t) * np.exp(-t * 70)
    x += bandpass(rng.standard_normal(len(t)), 1500, 5000) * np.exp(-t * 300) * 0.3
    return fade_edges(norm(x, 0.55), 0.0003, 0.02)


HARP = [57, 60, 62, 64, 67, 69, 72]

KIT = {
    **{f"harp-{i}": (lambda m=m: harp(m)) for i, m in enumerate(HARP)},
    "boing": boing, "squish": squish, "fold": fold, "tock": tock,
    "whoosh": whoosh, "whoosh-soft": whoosh_soft, "whip": whip, "swish": swish, "pop": pop, "pop-soft": pop_soft,
    "click": click, "tick": tick, "key": key, "ding": ding, "chime": chime, "riser": riser, "impact": impact,
    "thud": thud, "shimmer": shimmer, "snap": snap, "slide": slide, "bubble": bubble, "page": page, "stamp": stamp,
    "glitch": glitch, "shutter": shutter, "tape-stop": tape_stop, "sub-drop": sub_drop, "reverse": reverse,
    "zap": zap, "buzz": buzz, "scribble": scribble, "boom": boom,
}

if __name__ == "__main__":
    for name, fn in KIT.items():
        write_wav(OUT / f"{name}.wav", fn())
    print(f"{len(KIT)} effects -> {OUT}")
