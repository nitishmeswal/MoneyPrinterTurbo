"""THE VISION 02: AI can't want. Vision fields = Flayel's real One-liner / For / Problem / Insight."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: AI writes your code, copy, pitch deck
    k = 1
    R.beat(k, "accent")
    R.add(text("AI CAN WRITE", 130, WHITE), 540, 460, 0, depth=0.8, boil=0.2)
    for i, (n, cue) in enumerate([("YOUR CODE", "code"), ("YOUR COPY", "copy"), ("YOUR PITCH DECK", "pitch")]):
        R.add(box(700, 160, n, 76, kind="display"), 540, 680 + i * 200, max(0.2 + 0.15 * i, w(k, cue) - 0.15),
              enter=("slide", "left" if i % 2 == 0 else "right"), dist=900, dur_in=0.25, rot=(-2, 2, -1)[i])
    R.end(k, (1.0, 1.05, 540, 860))

    # 2 but it can't want anything
    k = 2
    R.beat(k, "ink")
    R.add(cut("robotarm", height=520), 540, 720, S(k) + 0.03, enter="pop", dur_in=0.25, rot=-3)
    R.add(text("IT CAN'T", 120, WHITE), 540, 1080, w(k, "can't") - 0.1, enter="fade", dur_in=0.15)
    R.add(stamp("WANT.", 140, rot=-6, color=ACCENT), 540, 1240, w(k, "want") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 860))

    # 3 why this, why now, who for
    k = 3
    R.beat(k)
    for i, (n, cue, n2) in enumerate([("WHY THIS?", "why", 1), ("WHY NOW?", "why", 2), ("FOR WHO?", "who", 1)]):
        R.add(box(640, 220, n, 110, kind="display"), 540, 520 + i * 290, w(k, cue, n2) - 0.1, enter="drop",
              dur_in=0.22, rot=(-3, 2, -2)[i], sfx="paper")
    R.end(k, (1.0, 1.05, 540, 820))

    # 4 that part is the founder: no model update ships it
    k = 4
    R.beat(k)
    R.add(cut("chessking", height=560), 300, 780, S(k) + 0.03, enter="pop", dur_in=0.25, rot=-4)
    R.add(text("THE\nFOUNDER", 130, INK, spacing=0), 740, 700, w(k, "founder") - 0.1, enter="stamp", dur_in=0.22)
    R.add(stamp("NOT IN ANY\nMODEL UPDATE", 64, rot=-6), 640, 1150, w(k, "update") - 0.2, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 5 THE TURN: Flayel stores it first (real vision bucket fields)
    k = 5
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=600, height=380)
    R.add(ui("brain_vision", 940), 540, 720, t2 - 0.3, enter="drop", dur_in=0.25, sfx="paper", rot=-1)
    for i, (n, cue) in enumerate([("ONE-LINER", "one-liner"), ("FOR", "who"), ("PROBLEM", "problem"),
                                  ("INSIGHT", "insight")]):
        R.add(chip(n, 40, WHITE, ACCENT, kind="bold", outline=ACCENT), 270 + (i % 2) * 540, 1080 + (i // 2) * 110,
              max(t2, w(k, cue) - 0.05), enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 820))

    # 6 every AI starts from your why, not zero
    k = 6
    R.beat(k)
    R.add(text("EVERY AI", 130, INK), 540, 470, S(k) + 0.03, enter="drop", dur_in=0.22)
    z = R.add(text("FROM ZERO", 110, INK), 540, 760, S(k) + 0.15, enter="fade", dur_in=0.2)
    R.add(L.scribble_line(640, width=16), 540, 760, w(k, "zero") - 0.05, enter="wipe", dur_in=0.25)
    R.add(stamp("FROM YOUR WHY", 100, rot=-6), 540, 1030, w(k, "why") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 780))

    # 7 the AI brings power, you bring the want
    k = 7
    R.beat(k, "accent")
    R.add(label("AI", 60, ACCENT, WHITE), 300, 560, S(k) + 0.02, enter="pop", dur_in=0.2)
    R.add(text("THE POWER", 110, WHITE), 650, 560, w(k, "power") - 0.1, enter="stamp", dur_in=0.22)
    R.add(label("YOU", 60, WHITE, INK), 300, 820, w(k, "You") - 0.05, enter="pop", dur_in=0.2)
    R.add(text("THE WANT", 110, INK), 650, 820, w(k, "want") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 700))
    return R.finish(drops=[S(5)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
