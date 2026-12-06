"""PAIN POINT 09: projects die between sessions (DEV Community first-hand accounts; Ship Score recency steps real)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    k = 1
    R.beat(k, "accent")
    R.counter(["1", "9", "18", "27"], 540, 520, 0.2, w(k, "twenty-seven") - 0.1, size=280, color=WHITE, last_color=WHITE)
    R.add(text("DEAD SIDE\nPROJECTS", 130, INK, spacing=0), 540, 860, w(k, "dead") - 0.1, enter="stamp", dur_in=0.22)
    R.add(label("IN ONE DEVELOPER'S GITHUB", 36, ACCENT, WHITE), 540, 1080, w(k, "GitHub") - 0.2, enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 760))

    k = 2
    R.beat(k)
    card = R.add(panel(900, 340, WHITE, seed=121), 540, 680, S(k) + 0.03, enter="drop", dur_in=0.22, sfx="paper", rot=-1)
    R.add(L.text_img("ANOTHER BUILDER", L.font("mono", 28), ACCENT + (255,), pad=0), -250, -110, S(k) + 0.1, parent=card,
          boil=0, sfx=False)
    R.typed("\"The core issue is\ncontext loss.\"", -390, -60, w(k, "core") - 0.1, we(k, "loss") - w(k, "core") + 0.2,
            size=64, kind="display", parent=card)
    R.source(S(k) + 0.3, y=980)
    R.end(k, (1.0, 1.05, 540, 740))

    k = 3
    R.beat(k)
    R.add(label("2 WEEKS LATER", 50, WHITE, INK), 540, 470, S(k) + 0.03, enter="stamp", dur_in=0.2)
    R.add(chip("how does this work?", 50), 380, 700, w(k, "neither") - 0.1, enter="pop", dur_in=0.2, rot=-3)
    R.add(chip("why did we do that?", 50), 700, 860, w(k, "AI") - 0.1, enter="pop", dur_in=0.2, rot=3)
    R.add(stamp("NOBODY REMEMBERS", 66, rot=-6), 540, 1100, w(k, "remembers") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 780))

    k = 4
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=560, height=360)
    R.add(text("FLAYEL KEEPS\nTHE THREAD", 110, INK, spacing=0), 540, 600, t2 - 0.35, enter="stamp", dur_in=0.22)
    for i, (n, cue) in enumerate([("LAST SESSION", "session"), ("NEXT ACTION", "action"), ("WHAT YOU DECIDED", "decided")]):
        R.add(chip(n, 48, WHITE, ACCENT, kind="bold", outline=ACCENT), 540, 860 + i * 130, max(t2, w(k, cue) - 0.1),
              enter=("slide", "left" if i % 2 else "right"), dist=600, dur_in=0.22)
    R.end(k, (1.0, 1.04, 540, 860))

    k = 5
    R.beat(k)
    R.add(text("GOING QUIET?", 120, INK), 540, 470, S(k) + 0.03, enter="drop", dur_in=0.22)
    R.add(label("RECENCY POINTS IN YOUR SHIP SCORE", 30, WHITE, INK), 540, 600, S(k) + 0.15, enter="pop", dur_in=0.2)
    R.counter(["10", "6", "3", "0"], 540, 820, w(k, "quiet") - 0.3, 0.8, size=260, color=INK, last_color=ACCENT)
    R.add(stamp("YOU NOTICE\nBEFORE IT DIES", 64, rot=-6), 540, 1100, w(k, "notice") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 800))

    k = 6
    R.beat(k, "accent")
    R.add(text("COME BACK IN\nSECONDS.", 140, WHITE, spacing=0), 540, 640, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(stamp("NOT DAYS", 110, rot=-6, color=INK), 540, 950, w(k, "days") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))
    return R.finish(drops=[S(4)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
