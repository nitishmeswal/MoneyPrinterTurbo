"""PAIN POINT 03: almost right (Stack Overflow 2025: 66% 'almost right'; 46% distrust, 3% highly trust)."""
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
    R.counter(["0%", "22%", "44%", "66%"], 540, 520, 0.2, 0.8, size=260, color=WHITE, last_color=WHITE)
    R.add(text("ALMOST RIGHT,\nBUT NOT QUITE", 110, INK, spacing=0), 540, 870, w(k, "almost") - 0.1, enter="stamp",
          dur_in=0.22)
    R.add(label("DEVELOPERS' BIGGEST AI FRUSTRATION", 32, ACCENT, WHITE), 540, 1100, w(k, "frustration") - 0.1,
          enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 760))

    k = 2
    R.beat(k)
    R.counter(["0", "12,000", "25,000", "37,000", "49,000"], 540, 650, S(k) + 0.1, 0.8, size=190, color=INK,
              last_color=ACCENT)
    R.add(label("DEVELOPERS ANSWERED", 40, WHITE, INK), 540, 840, w(k, "developers") - 0.1, enter="pop", dur_in=0.2)
    R.source(S(k) + 0.3, y=1000)
    R.end(k, (1.0, 1.05, 540, 760))

    k = 3
    R.beat(k)
    R.add(text("TRUST IS FALLING", 110, INK), 540, 470, S(k) + 0.03, enter="drop", dur_in=0.22)
    R.add(label("DISTRUST AI ACCURACY", 34, WHITE, INK), 340, 650, w(k, "distrust") - 0.2, enter="pop", dur_in=0.2)
    R.grow_bar(80, 730, 900, 70, 0.46, w(k, "Forty-six") - 0.1, dur=0.6, color=INK)
    R.add(text("46%", 90, INK), 920, 650, w(k, "Forty-six"), enter="pop", dur_in=0.2)
    R.add(label("HIGHLY TRUST IT", 34, WHITE, ACCENT), 300, 900, w(k, "highly") - 0.2, enter="pop", dur_in=0.2)
    R.grow_bar(80, 980, 900, 70, 0.03, w(k, "three") - 0.1, dur=0.4)
    R.add(text("3%", 90, ACCENT), 920, 900, w(k, "three"), enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 800))

    k = 4
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=560, height=360)
    R.add(text("THE AI\nGUESSES", 130, INK, spacing=0), 540, 600, t2 - 0.35, enter="stamp", dur_in=0.22)
    for i, n in enumerate(["your stack: ?", "your decisions: ?", "your constraints: ?"]):
        R.add(chip(n, 44), 540, 900 + i * 125, max(t2, w(k, "guess") - 0.1) + 0.1 * i, enter="pop", dur_in=0.2,
              rot=(-3, 2, -2)[i])
    R.end(k, (1.0, 1.04, 540, 860))

    k = 5
    R.beat(k)
    R.add(text("FLAYEL\nFILLS IT IN", 120, INK, spacing=0), 540, 520, S(k) + 0.03, enter="drop", dur_in=0.22)
    for i, (n, cue) in enumerate([("your decisions", "decisions"), ("your constraints", "constraints"),
                                  ("your stack", "stack")]):
        R.add(chip(n, 48, WHITE, ACCENT, kind="bold", outline=ACCENT), 540, 820 + i * 140, w(k, cue) - 0.05,
              enter="stamp", dur_in=0.2, rot=(2, -2, 1)[i])
    R.end(k, (1.0, 1.05, 540, 820))

    k = 6
    R.beat(k, "accent")
    R.add(text("FEWER GUESSES.", 140, WHITE), 540, 620, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(text("FEWER\nALMOST-RIGHTS.", 120, INK, spacing=0), 540, 880, w(k, "almost-rights") - 0.2, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))
    return R.finish(drops=[S(4)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
