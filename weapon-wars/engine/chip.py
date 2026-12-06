"""8-bit arcade sound: square / triangle / noise voices, game blips, jingles and a looping chip track.
All generated in code (no samples), mixed with the instavideos Mix."""

from __future__ import annotations

import math

import numpy as np

from common import A

SR = A.SR


def hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def _t(dur: float) -> np.ndarray:
    return np.arange(int(SR * dur)) / SR


def square(midi, dur, duty=0.5, decay=8.0, attack=0.002, slide=0.0):
    t = _t(dur)
    f = hz(midi) * (2 ** (slide * t / max(dur, 1e-3) / 12))
    ph = np.cumsum(f) / SR
    x = np.where((ph % 1.0) < duty, 1.0, -1.0)
    env = np.minimum(1.0, t / attack) * np.exp(-t * decay)
    env[-int(SR * 0.004):] *= np.linspace(1, 0, int(SR * 0.004))
    return x * env * 0.5


def tri(midi, dur, decay=5.0):
    t = _t(dur)
    ph = (hz(midi) * t) % 1.0
    x = 4 * np.abs(ph - 0.5) - 1
    x = np.round(x * 8) / 8  # 4-bit stepped like an old sound chip
    env = np.minimum(1.0, t / 0.002) * np.exp(-t * decay)
    env[-int(SR * 0.004):] *= np.linspace(1, 0, int(SR * 0.004))
    return x * env * 0.6


def noise(dur, decay=10.0, period=1, seed=0):
    n = int(SR * dur)
    rng = np.random.default_rng(seed)
    step = max(1, period)
    x = np.repeat(rng.choice([-1.0, 1.0], n // step + 1), step)[:n]
    t = _t(dur)
    return x * np.exp(-t * decay) * 0.5


def cat(*parts):
    return np.concatenate(parts)


# ------------------------------------------------------------------ game sounds
def brick(row: int):
    scale = [0, 3, 5, 7, 10, 12, 15, 17]
    return square(72 + scale[row % 8], 0.07, duty=0.25, decay=28)


def silver():
    return square(91, 0.05, duty=0.5, decay=40) + square(96, 0.05, duty=0.125, decay=40) * 0.5


def paddle():
    return square(57, 0.06, duty=0.5, decay=30)


def wall():
    return square(81, 0.025, duty=0.5, decay=60) * 0.6


def power():
    return cat(*[square(m, 0.045, duty=0.25, decay=10) for m in (72, 76, 79, 84, 88)])


def lost():
    return square(76, 0.55, duty=0.5, decay=3, slide=-30)


def boom(big=False):
    d = 0.9 if big else 0.4
    x = noise(d, decay=5 if big else 9, period=6 if big else 3)
    if big:
        x = x + square(40, d, duty=0.5, decay=4, slide=-12) * 0.6
    return x


def gate_in():
    return cat(square(79, 0.06, 0.25, 12), square(84, 0.06, 0.25, 12), square(91, 0.16, 0.25, 6))


def tick():
    return square(96, 0.05, duty=0.5, decay=40)


def jingle_ready():
    notes = [(72, 0.1), (76, 0.1), (79, 0.1), (84, 0.3)]
    return cat(*[square(m, d, 0.5, 4) + tri(m - 12, d, 3) for m, d in notes])


def jingle_clear():
    notes = [(72, .1), (76, .1), (79, .1), (84, .1), (79, .1), (84, .1), (88, .1), (91, .5)]
    return cat(*[square(m, d, 0.25, 3) + tri(m - 24, d, 2) for m, d in notes])


def jingle_over():
    notes = [(76, .18), (75, .18), (74, .18), (73, .6)]
    return cat(*[square(m, d, 0.5, 2.5) + tri(m - 24, d, 2) for m, d in notes])


# ------------------------------------------------------------------ chip track
PROG = [[0, 3, 7], [-4, 0, 3], [-9, -5, -2], [-2, 2, 5]]  # i VI III VII


def track(mix, t0: float, t1: float, bpm: float = 150, root: int = 45, seed: int = 0, gain: float = 0.22, intense_from: float | None = None):
    """Bass (triangle), 16th arpeggio (12.5% square), lead hook, noise drums. Fills t0..t1."""
    beat = 60.0 / bpm
    s16 = beat / 4
    rng = np.random.default_rng(seed)
    hook = [0, 3, 7, 10, 7, 3, 5, 7]
    rng.shuffle(hook[2:6])
    k = 0
    t = t0
    while t < t1 - 1e-6:
        bar = int((t - t0) / (beat * 4))
        chord = PROG[bar % 4]
        pos = k % 16
        hot = intense_from is not None and t >= intense_from
        # bass on 8ths, octave bounce
        if pos % 2 == 0:
            m = root + chord[0] + (12 if pos % 4 == 2 else 0)
            mix.add(tri(m, s16 * 1.9, decay=3), t, gain * 0.9, limit=False)
        # arpeggio
        m = root + 24 + chord[pos % 3] + (12 if pos >= 8 and hot else 0)
        mix.add(square(m, s16 * 0.9, duty=0.125, decay=14), t, gain * 0.32, pan=0.3, limit=False)
        # lead hook every other bar
        if bar % 2 == 1 and pos % 2 == 0:
            m = root + 24 + chord[0] + hook[(pos // 2) % 8]
            mix.add(square(m, s16 * 1.8, duty=0.25, decay=5), t, gain * 0.38, pan=-0.25, limit=False)
        # drums
        if pos in (0, 8) or (hot and pos in (6, 14)):
            mix.add(square(45, 0.09, 0.5, 30, slide=-24), t, gain * 0.9, limit=False)
        if pos in (4, 12):
            mix.add(noise(0.12, decay=22, period=2, seed=k), t, gain * 0.55, limit=False)
        if pos % 2 == 1 or hot:
            mix.add(noise(0.03, decay=90, period=1, seed=k + 7), t, gain * 0.22, pan=0.2, limit=False)
        t += s16
        k += 1
