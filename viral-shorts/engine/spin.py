"""Perfect Frame: a meme picture cut into 4 rings that never stop spinning. Every 5 seconds the speed
goes up (SPEED 1, 2, 3...). Inside each 5-second level there is exactly ONE frame where all four rings
line up and the picture is whole; the viewer has to pause on it. No pauses, no reveals: it just runs.

The rings' angles are continuous across level changes. For each level we pick a secret frame F*, then
each ring's speed w = (360 n - angle_at_level_start) / time_to_F*, with the whole number n chosen so w
is near that level's target speed: so at F* every ring is back at 0 degrees. Every other frame of the
level (outside the run-up to F*) is checked to have a ring at least MIN_OFF degrees out.

    python viral-shorts/engine/spin.py s01-spin-d1
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FPS, TL, load_spec, sound, write_data  # noqa: E402

LEVEL_S = 5.0
TARGETS = [55, 90, 135, 190, 255, 330]   # deg/s of the fastest ring per level
MIN_OFF = 10.0


def wrap(a):
    return (a + 180) % 360 - 180


def plan(rng, day):
    n_lv = len(TARGETS)
    lf = int(LEVEL_S * FPS)
    ang = [rng.uniform(40, 320) * rng.choice((1, -1)) for _ in range(4)]  # starts scrambled
    frames = []
    stars = []
    for L, tgt in enumerate(TARGETS):
        tgt *= 1 + 0.06 * (day - 1)
        for _ in range(800):
            fs = rng.randrange(int(1.3 * FPS) if L == 0 else int(0.9 * FPS), lf - int(0.8 * FPS))
            T = fs / FPS
            signs = rng.sample([1, -1, 1, -1], 4)
            mags = [tgt * m for m in rng.sample([1.0, 0.82, 0.66, 0.52], 4)]
            w = []
            for a0, s, m in zip(ang, signs, mags):
                n = round((s * m * T + a0) / 360)
                w.append((360 * n - a0) / T)
            if len({round(abs(x)) for x in w}) < 4 or min(abs(x) for x in w) < tgt * 0.3 or max(abs(x) for x in w) > tgt * 1.35:
                continue
            ok = True
            for f in range(lf):
                if f == fs:
                    continue
                if max(abs(x) for x in w) * abs(f - fs) / FPS < MIN_OFF * 1.5:
                    continue
                if L == 0 and max(abs(x) for x in w) * f / FPS < MIN_OFF * 1.5:
                    continue  # spinning away from the whole picture on frame 0
                if max(abs(wrap(a0 + x * f / FPS)) for a0, x in zip(ang, w)) < MIN_OFF:
                    ok = False
                    break
            if ok:
                break
        else:
            raise RuntimeError(f"level {L + 1}: no clean ring speeds")
        for f in range(lf):
            frames.append([round(wrap(a0 + x * f / FPS), 2) for a0, x in zip(ang, w)])
        stars.append(L * lf + fs)
        ang = [wrap(a0 + x * lf / FPS) for a0, x in zip(ang, w)]
    return frames, stars, n_lv


def build(spec: dict) -> dict:
    rng = random.Random(spec["seed0"])
    frames, stars, n_lv = plan(rng, spec["day"])
    total = n_lv * LEVEL_S
    tl = TL(total)
    for L in range(n_lv):
        tl.cue(L * LEVEL_S, "bell", 64 + 3 * L, gain=0.3)
        if L:
            tl.cue(L * LEVEL_S, "whoosh", gain=0.3)
        u = L * LEVEL_S
        while u < (L + 1) * LEVEL_S - 1e-6:
            tl.cue(u, "tick", gain=0.07)
            u += 0.5 / (1 + 0.35 * L)
    P = total - 0.05
    data = {"id": spec["id"], "engine": "spin", "format": "spin", "spec": spec, "fps": FPS, "frames": len(frames),
            "steps": [], "payoffAt": round(P, 3), "payoff": [], "image": spec["image"], "character": spec["character"],
            "levelFrames": int(LEVEL_S * FPS), "angles": frames, "stars": stars}
    write_data(spec["id"], data)
    sound(spec, tl, total + 1)  # no hit at the end: the music just runs
    print(f"{spec['id']}: {spec['character']} perfect frames at {[round(s / FPS, 2) for s in stars]}s, video {total:.1f}s")
    return data


if __name__ == "__main__":
    for vid in sys.argv[1:]:
        build(load_spec(vid))
