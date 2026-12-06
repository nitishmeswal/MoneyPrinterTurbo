"""1000 Rings: a ball escapes 1000 nested rings that all share ONE opening (a common gap that slowly
rotates). Every escape plays a meme-style sound (all synthesised here, originals) with a comic word.

The sim runs in "current ring" units: the ring the ball is inside always has radius 1 and the next ring
is G times bigger. When the ball's centre passes radius 1 inside the gap, the count goes up and the
world is rescaled by 1/G, so the camera seems to zoom out forever. Because every gap is aligned, a ball
flying out through the opening can chain through dozens of rings in one rush.

    python viral-shorts/engine/rings.py r01-meme-rings-d1
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import AUDIO, FPS, A, load_spec, write_data  # noqa: E402

SR = A.SR
N_RINGS = 1000
G = 1.012
RB = 0.04
SUB = 4


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def sim(seed, gap, omega, speed, grav, max_s=70.0, e=0.8):
    rng = random.Random(seed)
    a0 = rng.uniform(0, 2 * math.pi)
    p = [0.0, -0.2]
    v = [speed * math.cos(a0), speed * math.sin(a0)]
    phi = math.pi / 2 - omega * rng.uniform(0.35, 0.6)  # the opening reaches the bottom in the first second (hook)
    dt = 1.0 / (FPS * SUB)
    om0 = omega
    count, f = 0, 0
    frames, escapes, bounces = [], [], []
    half = gap / 2
    while f < max_s * FPS:
        for _ in range(SUB):
            v[1] += grav * dt
            p[0] += v[0] * dt
            p[1] += v[1] * dt
            omega = om0 * (1 + 0.45 * min(1.0, f / (50 * FPS)))  # the opening spins up: rushes come faster
            phi = (phi + omega * dt) % (2 * math.pi)
            r = math.hypot(p[0], p[1])
            if r + RB >= 1.0 and count < N_RINGS:
                ang = math.atan2(p[1], p[0])
                if abs(wrap(ang - phi)) < half - RB:
                    if r >= 1.0:  # through the opening
                        count += 1
                        escapes.append((f, round(ang, 4)))
                        p[0] /= G
                        p[1] /= G
                else:
                    nx, ny = p[0] / r, p[1] / r
                    vn = v[0] * nx + v[1] * ny
                    if vn > 0:
                        v[0] -= (1 + e) * vn * nx
                        v[1] -= (1 + e) * vn * ny
                        if vn > 0.4:
                            bounces.append((f, round(vn, 3)))
                        sp = math.hypot(*v)
                        if sp < speed:  # keep it lively: the wall gives a little kick back
                            k = min(1.15, speed / max(sp, 1e-6))
                            v[0] *= k
                            v[1] *= k
                    p[0], p[1] = nx * (1 - RB), ny * (1 - RB)
            elif count >= N_RINGS:
                pass
        frames.append([round(p[0], 4), round(p[1], 4), count, round(phi, 4)])
        f += 1
        if count >= N_RINGS and len(frames) > escapes[-1][0] + 2.2 * FPS:  # hold the "1000/1000" moment
            break
    return frames, escapes, bounces


def score(frames, escapes):
    if not escapes or escapes[-1:] and len(escapes) < N_RINGS:
        return -1e9
    first = escapes[0][0] / FPS
    end = escapes[-1][0] / FPS
    if first > 1.2 or not 40 <= end <= 58:
        return -1e6
    # rhythm: no dead stretch over 3.5 s, and the rushes should get bigger over time
    ts = [e[0] / FPS for e in escapes]
    gaps = max(b - a for a, b in zip(ts, ts[1:]))
    halves = sum(1 for t in ts if t < end / 2)
    return 10 - max(0, gaps - 3.5) * 4 - abs(end - 50) * 0.2 + (0.5 - halves / len(ts)) * 6


# ------------------------------------------------------------------ meme-style sound bank (all original synthesis)
def _t(d):
    return np.arange(int(SR * d)) / SR


def env(t, a=0.004, d=8.0):
    return np.minimum(1, t / a) * np.exp(-t * d)


def saw(ph, n=12):
    return sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, n))


def s_boom():
    t = _t(1.3)
    f = 38 + 60 * np.exp(-t * 18)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.002, 2.4)
    x += np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * env(t, 0.002, 6) * 0.3
    for dly, g in ((0.09, 0.35), (0.19, 0.2), (0.31, 0.1)):  # cheap room
        k = int(SR * dly)
        x[k:] += x[:-k] * g
    return x * 0.9


def s_bonk():
    t = _t(0.35)
    f = 900 * np.exp(-t * 6) + 380
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.001, 18) + np.sin(2 * np.pi * 2310 * t) * env(t, 0.001, 45) * 0.4) * 0.8


def s_boing():
    t = _t(0.7)
    f = 190 * (1 + 0.6 * t) * (1 + 0.35 * np.sin(2 * np.pi * 16 * t) * np.exp(-t * 4))
    ph = np.cumsum(f) / SR
    return (np.sin(2 * np.pi * ph) + 0.3 * np.sin(4 * np.pi * ph)) * env(t, 0.003, 3.5) * 0.8


def s_honk():
    t = _t(0.45)
    x = sum(saw(ff * t, 10) for ff in (440, 443.5, 659, 662))
    e = np.minimum(1, t / 0.01) * np.minimum(1, (0.45 - t) / 0.04)
    return np.tanh(x * 0.6) * e * 0.55


def s_quack():
    t = _t(0.2)
    f = 520 - 180 * t / 0.2
    ph = np.cumsum(f) / SR
    x = sum(np.sin(2 * np.pi * k * ph) * w for k, w in ((1, 0.3), (2, 1.0), (3, 0.8), (4, 0.5), (5, 0.25)))
    return np.tanh(x) * env(t, 0.004, 6) * 0.6


def s_slide_up():
    t = _t(0.55)
    f = 380 * (4 ** (t / 0.55))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.02) * np.minimum(1, (0.55 - t) / 0.05) * 0.5


def s_slide_down():
    t = _t(0.7)
    f = 1600 * (0.2 ** (t / 0.7)) * (1 + 0.02 * np.sin(2 * np.pi * 9 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.02) * np.minimum(1, (0.7 - t) / 0.06) * 0.5


def s_pop():
    t = _t(0.12)
    f = 1500 * np.exp(-t * 40) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, 0.001, 30) * 0.8


def s_pew():
    t = _t(0.28)
    f = 2400 * np.exp(-t * 14) + 180
    ph = np.cumsum(f) / SR
    return (np.sin(2 * np.pi * ph) + 0.4 * np.sign(np.sin(2 * np.pi * ph))) * env(t, 0.002, 9) * 0.45


def s_ding():
    t = _t(0.9)
    return sum(np.sin(2 * np.pi * ff * t) * a for ff, a in ((1318, 0.6), (2637, 0.25), (3951, 0.12), (1975, 0.2))) * env(t, 0.001, 4) * 0.7


def s_scratch():
    t = _t(0.32)
    rng = np.random.default_rng(3)
    n = rng.standard_normal(len(t))
    sweep = np.sin(2 * np.pi * np.cumsum(300 + 2600 * np.abs(np.sin(2 * np.pi * 3.1 * t))) / SR)
    return n * sweep * env(t, 0.003, 5) * 0.5


def s_buzz():
    t = _t(0.42)
    x = np.sign(np.sin(2 * np.pi * 110 * t)) + np.sign(np.sin(2 * np.pi * 116.5 * t))
    return x * np.minimum(1, (0.42 - t) / 0.03) * np.minimum(1, t / 0.005) * 0.28


def s_clank():
    t = _t(0.4)
    x = np.sign(np.sin(2 * np.pi * 562 * t)) + np.sign(np.sin(2 * np.pi * 845 * t))
    return x * env(t, 0.001, 11) * 0.3


def s_wahwah():
    out = []
    for i, (m, d) in enumerate(((58, 0.32), (57, 0.32), (56, 0.32), (55, 0.9))):
        t = _t(d)
        f = 440 * 2 ** ((m - 69) / 12) * (1 + (0.025 * np.sin(2 * np.pi * 6 * t) if i == 3 else 0))
        x = saw(np.cumsum(f) / SR, 8) * np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.05)
        out.append(x * 0.35)
    return np.concatenate(out)


def s_yeet():
    t = _t(0.4)
    rng = np.random.default_rng(5)
    n = np.convolve(rng.standard_normal(len(t)), np.ones(6) / 6, mode="same")
    tone = np.sin(2 * np.pi * np.cumsum(300 + 1400 * t / 0.4) / SR)
    return (n * 0.6 + tone * 0.4) * np.sin(np.pi * t / 0.4) * 0.7


BANK = [("BOOM", s_boom), ("BONK", s_bonk), ("BOING", s_boing), ("HONK", s_honk), ("QUACK", s_quack), ("WHEEE", s_slide_up),
        ("WOOO", s_slide_down), ("POP", s_pop), ("PEW", s_pew), ("DING", s_ding), ("SKRRT", s_scratch), ("BZZT", s_buzz),
        ("CLANK", s_clank), ("WAH WAH", s_wahwah), ("YEET", s_yeet)]


def build(spec: dict) -> dict:
    best = None
    for k in range(spec.get("seeds", 60)):
        seed = spec["seed0"] + k
        fr, es, bo = sim(seed, spec.get("gap", 0.95), spec.get("omega", 2.9), spec.get("speed", 1.2), spec.get("grav", 22), e=spec.get("e", 0.75))
        sc = score(fr, es)
        if best is None or sc > best[0]:
            best = (sc, seed, fr, es, bo)
    sc, seed, frames, escapes, bounces = best
    if sc < -1e5:
        raise SystemExit(f"{spec['id']}: no seed finished 1000 rings in 40-58 s (best end {escapes[-1][0] / FPS if escapes else None})")
    rng = random.Random(seed)
    # one meme per escape, never the same twice in a row
    memes, last = [], -1
    for _ in escapes:
        k = rng.randrange(len(BANK))
        while k == last:
            k = rng.randrange(len(BANK))
        memes.append(k)
        last = k
    end_f = escapes[-1][0]
    total_f = len(frames)
    data = {"id": spec["id"], "engine": "rings", "format": "rings", "spec": spec, "fps": FPS, "frames": total_f, "g": G, "rb": RB,
            "gap": spec.get("gap", 0.95), "n": N_RINGS, "pos": frames, "escapes": [[f, a, m] for (f, a), m in zip(escapes, memes)],
            "words": [b[0] for b in BANK], "payoffAt": round(end_f / FPS, 3), "seed": seed}
    write_data(spec["id"], data)
    # ---- sound: monophonic meme voice (each escape cuts the previous one: rushes become a meme machine-gun)
    total = total_f / FPS + 0.5
    n = int(SR * total) + SR
    voice = np.zeros(n)
    sounds = [fn().astype(np.float64) for _, fn in BANK]
    starts = [int(f / FPS * SR) for f, _ in escapes]
    for i, (st, m) in enumerate(zip(starts, memes)):
        x = sounds[m]
        stop = starts[i + 1] if i + 1 < len(starts) else st + len(x)
        L = min(len(x), stop - st + int(0.012 * SR), n - st)
        if L <= 0:
            continue
        seg = x[:L].copy()
        if L < len(x):  # short fade where the next meme cuts in
            fl = min(L, int(0.012 * SR))
            seg[-fl:] *= np.linspace(1, 0, fl)
        # in a rush, pitch the voice gain a touch lower so it doesn't clip
        voice[st:st + L] += seg * (0.85 if i == 0 or st - starts[i - 1] > 0.15 * SR else 0.6)
    mix = A.Mix(total)
    A.music_bed(mix, total, bpm=110, root=45, mode="minor", hit=end_f / FPS, gain=0.12, style="soft", seed=seed % 97)
    mix.add(voice.astype(np.float32), 0.0, 0.8, limit=False)
    for f, vn in bounces:
        mix.add(A.fx("tick", f % 3), f / FPS, min(0.25, 0.05 + vn * 0.08))
    t_end = end_f / FPS
    for k in range(3):
        mix.add(s_honk().astype(np.float32), t_end + 0.05 + k * 0.5, 0.7)
    mix.add(s_boom().astype(np.float32), t_end + 0.05, 0.8)
    mix.add(A.sparkle(9), t_end + 0.2, 0.5)
    mix.write(AUDIO / f"{spec['id']}.wav", total)
    ts = [e[0] / FPS for e in escapes]
    print(f"{spec['id']}: seed {seed}, 1000 rings by {t_end:.1f}s, first escape {ts[0]:.2f}s, longest quiet {max(b - a for a, b in zip(ts, ts[1:])):.2f}s, video {total_f / FPS:.1f}s")
    return data


if __name__ == "__main__":
    for vid in sys.argv[1:]:
        build(load_spec(vid))
