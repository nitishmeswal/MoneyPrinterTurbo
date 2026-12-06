"""Weapon Wars: the elimination run. 14 weapons, 13 days, one champion.

    python weapon-wars/catalog.py

Each day the wheel holds every weapon still alive TWICE; it draws two, they fight (battle.py decides),
and the loser is wiped off the wheel for good, so the wheel shrinks: 28 slices on Day 1, 4 in the final.
Days depend on earlier results, so this plays the whole run in order and writes specs/<id>.json
(alive list, who is out, the draw, and the result).
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SPECS = ROOT / "specs"
sys.path.insert(0, str(ROOT / "engine"))
import battle  # noqa: E402
from roster import ROSTER  # noqa: E402

CAPTION = "Every loser is wiped off the wheel ❌ {n} weapons left. Who's your pick to win it all? 👇"
FINAL_CAPTION = "The final 🏆 13 weapons are gone. Who takes the crown? 👇"
TAGS = "#dailysensory #weaponwars #pixelart #satisfying #whowins"


def title(n: int) -> str:
    if n == 14:
        return "14 Weapons. Only 1 Survives."
    if n == 2:
        return "The Final"
    if n == 3:
        return "Final 3. Who Goes Out?"
    if n == 4:
        return "Final 4"
    return ["{n} Left. Who's Next?", "{n} Weapons Left", "Who Gets Wiped Off?", "Spin. Fight. Eliminate."][n % 4].format(n=n)


def write():
    SPECS.mkdir(parents=True, exist_ok=True)
    for p in SPECS.glob("*.json"):
        p.unlink()
    alive = [w["id"] for w in ROSTER]
    out: list[str] = []
    rng = random.Random(14014)
    day = 1
    while len(alive) > 1:
        a, b = rng.sample(alive, 2)
        vid = f"w01-wars-d{day}"
        spec = {"id": vid, "idea": "wars", "series": "Weapon Wars", "engine": "wars", "account": "wars", "day": day,
                "title": title(len(alive)), "caption": FINAL_CAPTION if len(alive) == 2 else CAPTION.format(n=len(alive)), "hashtags": TAGS,
                "a": a, "b": b, "alive": alive[:], "out": out[:], "seed0": 880000 + day * 131}
        _, seed, r = battle.search(spec)
        win = [a, b][r["winner"]]
        lose = [a, b][1 - r["winner"]]
        spec["result"] = {"winner": win, "loser": lose, "seed": seed}
        (SPECS / f"{vid}.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"Day {day:2d} ({len(alive):2d} alive): {a} vs {b} -> {win} wins, {lose} OUT")
        alive.remove(lose)
        out.append(lose)
        day += 1
    print(f"CHAMPION: {alive[0]}")


if __name__ == "__main__":
    write()
