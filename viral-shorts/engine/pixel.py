"""Pixel Perfect: an original 32 x 32 pixel-art picture whose 1024 pixels drift out of place in slow
spiral waves and float back. Every 5 seconds the speed goes up (SPEED 1..6). Inside each level there
is exactly ONE frame where every pixel is back home and the picture is whole; the viewer pauses on it.

Each pixel i circles an orbit that passes through its home: offset = A_i * R(psi_i) . (1 - cos t, s sin t)
(psi_i = its direction from the picture centre, so pixels bloom outward and swirl, s = swirl direction).
Per level we pick a secret frame F*, then each pixel's speed w_i = (2 pi n_i - t0_i) / T with whole n_i
near a smooth spiral speed field, so at F* every phase is a whole turn. Every other frame is checked on
the rounded screen pixels the renderer draws: a frame next to F* must still have a pixel out of place,
and the rest must have one at least MIN_OFF pixels out.

    python viral-shorts/engine/pixel.py x01-pixel-d1
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import AUDIO, FPS, A, load_spec, write_data  # noqa: E402

LEVEL_S = 5.0
TARGETS = [0.42, 0.62, 0.86, 1.14, 1.46, 1.85]  # mean turns per second per level
MIN_OFF = 3.0  # logical pixels (x4 on screen)
N = 32
TILE = 5  # logical pixels per picture pixel


# ------------------------------------------------------------------ pictures (original pixel art)
def sunset_island():
    pal = ["#0C1636", "#1C2A5E", "#40306E", "#7E3A6E", "#C84E5E", "#F0844A", "#FCE070", "#FCB040", "#FC8030",
           "#0C2A4A", "#143C64", "#140C1C", "#FCFCFC", "#2A5A84", "#FCD890"]
    g = [[0] * N for _ in range(N)]
    bands = [(0, 0), (5, 1), (9, 2), (12, 3), (15, 4), (18, 5)]  # (first row, colour) of each sky band
    for r in range(20):
        c = max(k for start, k in bands if r >= start)
        nxt = next((start for start, _ in bands if start > r), None)
        for x in range(N):
            g[r][x] = c
            if nxt is not None and r == nxt - 1 and (x + r) % 2 == 0:
                g[r][x] = c + 1  # ordered dither into the next band
    for x, y in [(3, 1), (11, 2), (20, 1), (27, 3), (24, 6), (14, 5), (30, 0), (7, 4)]:
        g[y][x] = 12
    cx, cy, R = 15.5, 19.6, 7.6
    for r in range(11, 20):
        for x in range(N):
            if (x - cx) ** 2 + (r - cy) ** 2 <= R * R and r not in (15, 17):
                g[r][x] = 6 if r < 15 else (7 if r < 17 else 8)
    for r in range(20, N):
        for x in range(N):
            g[r][x] = 10 if (r // 2) % 2 == 0 and (x + r) % 5 else 9
        half = max(0, 8 - (r - 20)) // 1
        if r % 2 == 0 or r < 23:
            for x in range(int(cx - half), int(cx + half) + 1):
                if 0 <= x < N and (x + r) % 3:
                    g[r][x] = 14 if r < 24 else (7 if r < 27 else 8)
        if r % 3 == 1:
            for x in range(N):
                if (x * 7 + r) % 11 == 0:
                    g[r][x] = 13
    # island + palm (silhouette)
    for r in range(27, N):
        w = [5, 7, 9, 10, 11][r - 27]
        for x in range(0, w):
            g[r][x] = 11
    trunk = [(5, 27), (5, 26), (6, 25), (6, 24), (6, 23), (7, 22), (7, 21), (7, 20), (8, 19), (8, 18), (8, 17), (9, 16), (9, 15), (9, 14), (9, 13)]
    for x, y in trunk:
        g[y][x] = 11
        g[y][x + 1] = 11
    fronds = [[(10, 12), (12, 11), (14, 11), (16, 12), (17, 13)], [(10, 12), (11, 10), (13, 9), (15, 9)],
              [(9, 12), (7, 11), (5, 11), (3, 12), (2, 13)], [(9, 12), (8, 10), (6, 9), (4, 9)], [(10, 13), (12, 14), (13, 16)],
              [(9, 13), (7, 14), (6, 16)]]
    for fr in fronds:
        for (x0, y0), (x1, y1) in zip(fr, fr[1:]):
            for k in range(9):
                x = round(x0 + (x1 - x0) * k / 8)
                y = round(y0 + (y1 - y0) * k / 8)
                if 0 <= x < N and 0 <= y < N:
                    g[y][x] = 11
    for x, y in [(9, 11), (10, 11), (9, 12), (10, 12)]:
        g[y][x] = 11
    for bx, by in [(22, 7), (26, 9)]:  # two gulls
        for dx, dy in [(-2, -1), (-1, 0), (0, 0), (1, 0), (2, -1)]:
            if dx == 0:
                continue
            g[by + dy][bx + dx] = 11
    return pal, g


PICTURES = {"sunset": ("SUNSET ISLAND", sunset_island)}


# ------------------------------------------------------------------ motion plan
def plan(rng: random.Random, day: int):
    ys, xs = np.mgrid[0:N, 0:N]
    xs = xs.ravel().astype(float)
    ys = ys.ravel().astype(float)
    dx, dy = xs - (N - 1) / 2, ys - (N - 1) / 2
    rho = np.hypot(dx, dy) / math.hypot((N - 1) / 2, (N - 1) / 2)
    psi = np.arctan2(dy, dx)
    amp = 7.0 + 15.0 * rho  # logical px; at half a turn a pixel is 2*amp out
    lf = int(LEVEL_S * FPS)
    # scrambled start: every phase between a quarter and three quarters of a turn
    th = math.pi * (1.0 + 0.45 * np.sin(2 * psi + 5 * rho + rng.uniform(0, 6.28)))
    levels, stars = [], []
    for L, turns in enumerate(TARGETS):
        tgt = 2 * math.pi * turns * (1 + 0.05 * (day - 1))
        swirl = 1 if L % 2 == 0 else -1
        for _ in range(600):
            fs = rng.randrange(int(1.4 * FPS) if L == 0 else int(1.0 * FPS), lf - int(0.9 * FPS))
            T = fs / FPS
            k, ph = rng.choice((2, 3, 4)), rng.uniform(0, 6.28)
            field = tgt * (1 + 0.45 * np.sin(k * psi + 6 * rho * swirl + ph))
            n = np.round((field * T + th) / (2 * math.pi))
            n = np.maximum(n, 1)
            w = np.round((2 * math.pi * n - th) / T, 5)
            th0 = np.round(th, 5)
            if np.abs(w).min() < tgt * 0.25:
                continue
            fr = np.arange(lf)[:, None] / FPS
            ang = th0[None, :] + w[None, :] * fr
            ox = amp * (np.cos(psi) * (1 - np.cos(ang)) - np.sin(psi) * swirl * np.sin(ang))
            oy = amp * (np.sin(psi) * (1 - np.cos(ang)) + np.cos(psi) * swirl * np.sin(ang))
            rx, ry = np.floor(ox + 0.5), np.floor(oy + 0.5)  # what the renderer draws (Math.round)
            off = np.maximum(np.abs(rx), np.abs(ry)).max(axis=1)
            near = np.abs(np.arange(lf) - fs) <= 2
            ok = off[fs] == 0 and all(off[f] >= 1 for f in range(lf) if f != fs) and off[~near].min() >= MIN_OFF
            if L == 0:
                ok = ok and off[0] >= 12
            if ok:
                break
        else:
            raise RuntimeError(f"level {L + 1}: no clean pixel speeds")
        levels.append({"th": th0.tolist(), "w": w.tolist(), "swirl": swirl})
        stars.append(L * lf + fs)
        th = np.mod(th0 + w * lf / FPS, 2 * math.pi)
    return levels, stars, amp.round(3).tolist(), psi.round(5).tolist()


# ------------------------------------------------------------------ calm chip music
def calm_track(mix, t0, t1, bpm=92, root=50, gain=0.2):
    import chip
    beat = 60.0 / bpm
    prog = [[0, 4, 7, 11], [-5, -1, 2, 7], [-3, 0, 4, 7], [-7, -3, 0, 4]]  # I V vi IV with sevenths / sixths
    pent = [0, 2, 4, 7, 9, 12, 14, 16]
    rng = np.random.default_rng(7)
    k, t = 0, t0
    while t < t1 - 1e-6:
        bar = int((t - t0) / (beat * 4))
        ch = prog[bar % 4]
        pos = k % 8  # 8ths
        lvl = int((t - t0) // LEVEL_S)
        if pos in (0, 4):
            mix.add(chip.tri(root - 12 + ch[0], beat * 1.9, decay=1.6), t, gain * 0.85, limit=False)
        mix.add(chip.square(root + 12 + ch[pos % 4], beat * 0.48, duty=0.125, decay=7), t, gain * 0.24, pan=0.25 if pos % 2 else -0.25, limit=False)
        if lvl >= 3:
            mix.add(chip.square(root + 24 + ch[(pos + 2) % 4], beat * 0.24, duty=0.125, decay=16), t + beat / 4, gain * 0.12, pan=0.4, limit=False)
        if bar % 2 == 1 and pos in (0, 3, 6):
            m = root + 12 + pent[int(rng.integers(0, len(pent)))]
            mix.add(chip.tri(m, beat * 1.4, decay=2.2), t, gain * 0.5, pan=-0.15, limit=False)
        if pos % 2 == 1:
            mix.add(chip.noise(0.025, decay=120, period=1, seed=k), t, gain * 0.1, pan=0.2, limit=False)
        t += beat / 2
        k += 1


def build(spec: dict) -> dict:
    rng = random.Random(spec["seed0"])
    name, fn = PICTURES[spec["picture"]]
    pal, grid = fn()
    levels, stars, amp, psi = plan(rng, spec["day"])
    lf = int(LEVEL_S * FPS)
    total = len(TARGETS) * LEVEL_S
    frames = int(total * FPS)
    data = {"id": spec["id"], "engine": "pixel", "format": "pixel", "spec": spec, "fps": FPS, "frames": frames,
            "n": N, "tile": TILE, "levelFrames": lf, "palette": pal, "pixels": [c for row in grid for c in row],
            "picture": name, "amp": amp, "psi": psi, "levels": levels, "stars": stars}
    write_data(spec["id"], data)

    import chip
    mix = A.Mix(total + 1)
    mix.add(chip.jingle_ready(), 0.05, 0.3, limit=False)
    calm_track(mix, 0.0, total + 1, bpm=spec.get("bpm", 92), root=spec.get("root", 50))
    for L in range(len(TARGETS)):
        t = L * LEVEL_S
        if L:
            mix.add(chip.cat(chip.square(79 + 2 * L, 0.06, 0.25, 14), chip.square(84 + 2 * L, 0.14, 0.25, 8)), t, 0.32, limit=False)
    mix.write(AUDIO / f"{spec['id']}.wav", total + 1)
    print(f"{spec['id']}: {name} perfect frames at {[round(s / FPS, 2) for s in stars]}s, video {total:.1f}s")
    return data


if __name__ == "__main__":
    for vid in sys.argv[1:]:
        build(load_spec(vid))
