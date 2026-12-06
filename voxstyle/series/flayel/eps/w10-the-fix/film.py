"""PAIN POINT 10: the fix (recap of w01-w09 + the activation CTA)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402

PAINS = [("IT FORGETS YOU", "forgets"), ("MISSES CONTEXT", "misses"), ("ALMOST RIGHT", "almost"),
         ("LONG CHATS ROT", "rot"), ("MEMORY LOCKED IN", "locked"), ("TOO MANY TOOLS", "juggle")]


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    k = 1
    R.beat(k, "accent")
    R.add(text("THE AI MARKET'S\nPAIN", 130, WHITE, spacing=0), 540, 560, 0, depth=0.8, boil=0.2)
    R.add(stamp("IN ONE LIST", 110, rot=-6, color=INK), 540, 880, w(k, "list") - 0.2, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 740))

    k = 2
    R.beat(k)
    for i, (n, cue) in enumerate(PAINS):
        R.add(chip(n, 50, INK, WHITE, kind="bold"), 540 + (-120 if i % 2 else 120), 450 + i * 140, w(k, cue) - 0.1,
              enter="stamp", dur_in=0.18, rot=(-3, 2, -2, 3, -1, 2)[i])
    R.end(k, (1.0, 1.04, 540, 820))

    k = 3
    R.beat(k)
    for i, (n, _) in enumerate(PAINS):
        R.add(chip(n, 40, (150, 150, 150), (236, 232, 222), outline=(170, 170, 170)), 300 + (i % 2) * 480,
              440 + (i // 2) * 100, S(k) + 0.03, sfx=False, boil=0.1, t1=w(k, "thing") - 0.1,
              exit=("slide", "down", 500), dur_out=0.35)
    R.add(box(900, 300, "YOUR AI DOESN'T\nHOLD YOUR PROJECT", 84, kind="display", bg=INK, fg=WHITE, outline=INK), 540,
          950, w(k, "thing"), enter="drop", dur_in=0.25, sfx="paper")
    R.add(label("ONE THING", 44, WHITE, ACCENT), 540, 1180, w(k, "thing") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    k = 4
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=560, height=360)
    R.add(text("FLAYEL DOES.", 140, INK), 540, 520, t2 - 0.35, enter="stamp", dur_in=0.22)
    R.add(ui("brain", 800), 540, 1000, max(t2 - 0.1, w(k, "memory") - 0.2), enter="drop", dur_in=0.25, sfx="paper", rot=-1)
    R.add(label("CARRIED INTO ANY AI", 40, WHITE, ACCENT), 540, 1300, max(t2 + 0.2, w(k, "carried") - 0.05),
          enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 860))

    k = 5
    R.beat(k, "ink")
    R.add(text("YOUR AI TOOLS\nFORGET.", 130, WHITE, spacing=0), 540, 600, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(text("FLAYEL\nREMEMBERS.", 140, ACCENT, spacing=0), 540, 930, w(k, "Flayel") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))

    k = 6
    R.beat(k, "accent")
    R.add(label("TRY IT ON ONE PROJECT", 44, ACCENT, WHITE), 540, 480, S(k) + 0.02, enter="pop", dur_in=0.2)
    R.add(text("flayel.com", 170, WHITE), 540, 700, w(k, "flayel") - 0.1, enter="stamp", dur_in=0.22)
    R.add(stamp("PASTE IT INTO\nYOUR NEXT CHAT", 76, rot=-6, color=INK), 540, 1000, w(k, "paste") - 0.05,
          enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))
    return R.finish(drops=[S(4)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
