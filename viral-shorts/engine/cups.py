"""Magic Ball: the cup shuffle, 4 levels per video, viewers vote LIKE = cup 1, REPOST = cup 2, COMMENT = cup 3.

Arcade screen units (270 x 480, drawn x4). Every swap is tracked, so the ball is really under the cup
that lifts at the end (follow it and you win). Each level is faster with more swaps; levels 3-4 add
three-cup rotations and a fake pause. Where the ball ends is decided by the random shuffle.

    python viral-shorts/engine/cups.py c01-cups-d1
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import AUDIO, FPS, A, load_spec, write_data  # noqa: E402

SLOTS = [72, 135, 198]
LEVELS = [  # swaps, seconds per move, chance of a 3-cup rotation, fake pause
    (5, 0.56, 0.0, False),
    (8, 0.38, 0.0, False),
    (11, 0.27, 0.25, True),
    (15, 0.2, 0.35, True),
]


def level_plan(rng, L, day, t0, ball_slot):
    swaps, dur, tri, fake = LEVELS[L]
    dur *= 1 - 0.035 * (day - 1)
    f = lambda s: round(s * FPS)  # noqa: E731
    lv = {"fIn": f(t0)}
    t = t0 + 0.65
    lv["fLift"] = f(t)           # cups up, ball shown under the chosen slot
    t += 0.6
    lv["fDown"] = f(t)           # cups down over it
    t += 0.45
    slot_of = [0, 1, 2]          # cup id -> slot (cup i starts in slot i)
    ball = ball_slot             # cup id holding the ball
    moves = []
    pause_at = rng.randrange(swaps // 2, swaps - 2) if fake else -1
    for k in range(swaps):
        cups_at = {s: c for c, s in enumerate(slot_of)}
        if rng.random() < tri:
            order = [0, 1, 2]
            direction = rng.choice([1, -1])
            new = {c: (slot_of[c] + direction) % 3 for c in range(3)}
            movers = [0, 1, 2]
        else:
            a, b = rng.sample([0, 1, 2], 2)
            ca, cb = cups_at[a], cups_at[b]
            new = {ca: b, cb: a}
            movers = [ca, cb]
        arcs = dict(zip(rng.sample(movers, len(movers)), [1, -1, 0][: len(movers)]))  # one passes in front, one behind
        d = dur * rng.uniform(0.85, 1.15)
        moves.append({"f0": f(t), "f1": f(t + d), "from": {c: slot_of[c] for c in movers}, "to": new, "arc": arcs})
        for c, s in new.items():
            slot_of[c] = s
        t += d + dur * 0.12
        if k == pause_at:
            t += 0.45
    lv["moves"] = [{"f0": m["f0"], "f1": m["f1"], "m": [[c, m["from"][c], m["to"][c], m["arc"][c]] for c in m["to"]]} for m in moves]
    t += 0.25
    lv["fGuess"] = f(t)
    t += 2.4
    lv["fReveal"] = f(t)
    t += 1.45
    lv["fEnd"] = f(t)
    lv["ball"] = ball
    lv["start"] = ball_slot
    lv["final"] = slot_of[ball]
    lv["slots"] = slot_of
    return lv, t


def build(spec: dict) -> dict:
    best = None
    for k in range(40):
        rng = random.Random(spec["seed0"] + k * 31)
        t = 1.4
        levels = []
        for L in range(4):
            lv, t = level_plan(rng, L, spec["day"], t, rng.randrange(3))
            levels.append(lv)
        finals = [lv["final"] for lv in levels]
        score = len(set(finals)) * 2 - sum(1 for a, b in zip(finals, finals[1:]) if a == b) + (1 if finals[-1] != finals[-2] else 0)
        if finals == spec.get("avoid"):
            score -= 10
        if best is None or score > best[0]:
            best = (score, levels, t)
    _, levels, t = best
    P = t + 0.1
    total = P + 3.4
    data = {"id": spec["id"], "engine": "cups", "format": "cups", "spec": spec, "fps": FPS, "frames": round(total * FPS),
            "payoffAt": round(P, 3), "payoff": ["HOW MANY?", "4/4 = eagle eyes"], "slots": SLOTS, "levels": levels, "cupY": 268}
    write_data(spec["id"], data)
    cups_sound(spec, data)
    print(f"{spec['id']}: ball ends under cups {[lv['final'] + 1 for lv in levels]}, video {total:.1f}s")
    return data


def cups_sound(spec, d):
    import chip
    total = d["frames"] / FPS
    mix = A.Mix(total)
    mix.add(chip.jingle_ready(), 0.1, 0.5, limit=False)
    chip.track(mix, 1.2, d["payoffAt"] - 0.1, bpm=138 + 6 * spec["day"], root=[45, 47, 43][spec["day"] % 3], seed=spec["seed0"] % 991, gain=0.16,
               intense_from=d["levels"][3]["fIn"] / FPS)
    for L, lv in enumerate(d["levels"]):
        mix.add(chip.square(67 + 3 * L, 0.18, 0.5, 6), lv["fIn"] / FPS, 0.4)
        mix.add(chip.square(79, 0.12, 0.25, 10, slide=7), lv["fLift"] / FPS, 0.3)
        mix.add(chip.square(60, 0.1, 0.5, 20), lv["fDown"] / FPS, 0.35)
        for m in lv["moves"]:
            dur = (m["f1"] - m["f0"]) / FPS
            mix.add(chip.square(70 + L * 2, max(0.06, dur * 0.8), 0.125, 4, slide=-7) * 0.7, m["f0"] / FPS, 0.22)
        for k in range(3):
            mix.add(chip.tick(), lv["fGuess"] / FPS + 0.3 + k * 0.75, 0.45)
        mix.add(chip.gate_in(), lv["fReveal"] / FPS, 0.55)
        mix.add(chip.power(), lv["fReveal"] / FPS + 0.2, 0.3)
    mix.add(chip.jingle_clear(), d["payoffAt"], 0.65, limit=False)
    mix.write(AUDIO / f"{spec['id']}.wav", total)


if __name__ == "__main__":
    for vid in sys.argv[1:]:
        build(load_spec(vid))
