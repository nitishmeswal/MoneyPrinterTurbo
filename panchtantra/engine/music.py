"""Nostalgic Indian lullaby bed, synthesised (no samples): tanpura drone, bansuri-like flute in a pentatonic
raga (Bhupali: Sa Re Ga Pa Dha), santoor sparkles for scene changes, soft birdsong. Stereo float32 at 44.1 kHz."""

from __future__ import annotations

import numpy as np

SR = 44100
SA = 50                       # D3 is Sa
SCALE = [0, 2, 4, 7, 9]       # Bhupali


def hz(m):
    return 440.0 * 2 ** ((np.asarray(m, dtype=np.float64) - 69) / 12)


def _t(d):
    return np.arange(int(SR * d)) / SR


# ------------------------------------------------------------------ tanpura
def tanpura_pluck(m, dur=4.6, seed=0):
    rng = np.random.default_rng(seed)
    t = _t(dur)
    f0 = float(hz(m)) * (1 + rng.uniform(-0.0015, 0.0015))
    x = np.zeros_like(t)
    for k in range(1, 22):
        amp = 1.0 / k ** 0.85
        dec = 0.55 + 0.05 * k
        env = np.exp(-t * dec)
        if k > 3:                                  # jawari: upper partials bloom after the attack
            env = env * (0.35 + 0.65 * np.sin(np.pi * np.clip(t / (0.5 + 0.03 * k), 0, 1)) ** 2)
        x += amp * env * np.sin(2 * np.pi * f0 * k * t + rng.uniform(0, 6.28))
    atk = np.minimum(1, t / 0.006)
    rel = np.ones_like(t)
    rel[-int(SR * 0.3):] = np.linspace(1, 0, int(SR * 0.3))
    return x * atk * rel * 0.12


def tanpura(dur, seed=0):
    out = np.zeros((int(SR * (dur + 5)), 2))
    strings = [(SA - 5, -0.35), (SA, 0.2), (SA, 0.35), (SA - 12, -0.15)]     # Pa, Sa, Sa, low Sa
    step, t, i = 1.15, 0.0, 0
    while t < dur:
        m, pan = strings[i % 4]
        p = tanpura_pluck(m, seed=seed * 101 + i)
        a = int(t * SR)
        out[a:a + len(p), 0] += p * (1 - max(0, pan))
        out[a:a + len(p), 1] += p * (1 + min(0, pan))
        t += step + (0.25 if i % 4 == 3 else 0)
        i += 1
    return out[: int(SR * dur)]


# ------------------------------------------------------------------ bansuri
PHRASES = [
    [(0, 2), (1, 1), (2, 3), (None, 1), (3, 2), (2, 1), (1, 1), (0, 4)],
    [(2, 1), (3, 1), (4, 2), (5, 3), (4, 1), (3, 2), (2, 4)],
    [(4, 2), (3, 1), (2, 1), (1, 2), (0, 2), (None, 1), (1, 1), (2, 4)],
    [(5, 3), (4, 1), (3, 2), (4, 1), (3, 1), (2, 2), (1, 2), (0, 4)],
    [(0, 1), (2, 1), (3, 2), (2, 1), (3, 1), (4, 4), (3, 2), (2, 4)],
    [(3, 2), (5, 2), (6, 3), (5, 1), (4, 2), (3, 2), (2, 4)],
]


def _deg(d):
    return SA + 12 + SCALE[d % 5] + 12 * (d // 5)


def flute_phrase(notes, beat):
    total = sum(b for _, b in notes) * beat
    n = int(SR * (total + 0.8))
    pitch = np.full(n, np.nan)
    amp = np.zeros(n)
    t = 0.0
    for d, b in notes:
        a, z = int(t * SR), int((t + b * beat) * SR)
        if d is not None:
            pitch[a:z] = _deg(d)
            seg = np.arange(z - a) / SR
            L = (z - a) / SR
            env = np.minimum(1, seg / 0.09) * (0.85 + 0.15 * np.sin(np.pi * np.clip(seg / L, 0, 1)))
            env *= np.clip((L - seg) / 0.12, 0, 1) * 0.6 + 0.4
            amp[a:z] = np.maximum(amp[a:z], env)
        t += b * beat
    # fill rests with the previous pitch so the glide (meend) is smooth, then smooth the curve
    last = _deg(0)
    for i in range(n):
        if np.isnan(pitch[i]):
            pitch[i] = last
        else:
            last = pitch[i]
    k = int(SR * 0.07)
    kern = np.ones(k) / k
    pitch = np.convolve(np.pad(pitch, (k, k), mode="edge"), kern, mode="same")[k:-k]
    amp = np.convolve(amp, np.ones(int(SR * 0.04)) / int(SR * 0.04), mode="same")
    tt = np.arange(n) / SR
    vib = 0.11 * np.sin(2 * np.pi * 5.1 * tt) * np.clip((amp - 0.5) * 2, 0, 1)
    f = hz(pitch + vib)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    rng = np.random.default_rng(len(notes))
    breath = rng.standard_normal(n)
    breath = np.convolve(breath, np.ones(6) / 6, mode="same")          # soft, airy
    x = (tone * 0.85 + breath * 0.12) * amp
    return x * 0.16


# ------------------------------------------------------------------ santoor + birds
def santoor(m, dur=1.6, seed=0):
    t = _t(dur)
    f0 = float(hz(m))
    rng = np.random.default_rng(seed)
    x = sum(a * np.sin(2 * np.pi * f0 * r * t + rng.uniform(0, 6)) * np.exp(-t * d)
            for r, a, d in ((1, 1, 2.4), (2.003, 0.45, 3.5), (3.01, 0.22, 5), (4.02, 0.1, 7)))
    x += rng.standard_normal(len(t)) * np.exp(-t * 90) * 0.15
    return x * np.minimum(1, t / 0.002) * 0.1


def sparkle(seed=0):
    """A quick santoor tremolo run for scene changes."""
    rng = np.random.default_rng(seed)
    degs = [5, 6, 7, 8, 9] if seed % 2 else [9, 8, 7, 6, 5]
    out = np.zeros(int(SR * 2.6))
    for i, d in enumerate(degs):
        for r in range(2):
            p = santoor(_deg(d) + 12, seed=seed + i * 7 + r) * (0.75 if r else 1)
            a = int(SR * (i * 0.11 + r * 0.055 + rng.uniform(0, 0.01)))
            out[a:a + len(p)] += p[: len(out) - a]
    return out


def chirp(seed):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(rng.integers(2, 5)):
        d = rng.uniform(0.05, 0.11)
        t = _t(d)
        f = rng.uniform(2600, 4200) * (1 + rng.choice([-0.3, 0.35]) * t / d)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2
        out += [x, np.zeros(int(SR * rng.uniform(0.04, 0.12)))]
    return np.concatenate(out) * 0.035


# ------------------------------------------------------------------ the bed
def bed(dur: float, seed: int = 0, marks=(), flute=True, birds=True):
    """Stereo music bed. marks = scene-change times (seconds) that get a santoor sparkle."""
    rng = np.random.default_rng(seed)
    out = tanpura(dur, seed) * 0.85
    n = len(out)
    if flute:
        beat = 0.42
        t = rng.uniform(2.0, 4.0)
        order = rng.permutation(len(PHRASES))
        i = 0
        while t < dur - 3:
            ph = flute_phrase(PHRASES[order[i % len(order)]], beat)
            a = int(t * SR)
            seg = ph[: n - a]
            out[a:a + len(seg), 0] += seg * 0.9
            out[a:a + len(seg), 1] += seg * 1.0
            t += len(ph) / SR + rng.uniform(2.5, 6.0)
            i += 1
    for j, m in enumerate(marks):
        s = sparkle(seed + j)
        a = int(m * SR)
        if a < n:
            seg = s[: n - a]
            out[a:a + len(seg), 0] += seg * 1.0
            out[a:a + len(seg), 1] += seg * 0.8
    if birds:
        t = rng.uniform(1, 5)
        while t < dur - 1:
            c = chirp(int(t * 1000) + seed)
            a = int(t * SR)
            pan = rng.uniform(-0.8, 0.8)
            seg = c[: n - a]
            out[a:a + len(seg), 0] += seg * (1 - max(0, pan))
            out[a:a + len(seg), 1] += seg * (1 + min(0, pan))
            t += rng.uniform(5, 13)
    fade = int(SR * 2.5)
    out[:int(SR * 1.2)] *= np.linspace(0, 1, int(SR * 1.2))[:, None]
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    # gentle room: two short reflections
    for d, g in ((0.031, 0.25), (0.067, 0.15)):
        k = int(SR * d)
        out[k:] += out[:-k][:, ::-1] * g
    return out.astype(np.float32)
