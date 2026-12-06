"""THE VISION 03: in your words. The quote is the founder's real Neondoku draft (Flayel MCP, 'In your words')."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402

QUOTE = ("\"Neon colour sudoku which Sudoku\nneon lights and crossed of that\nBheem of light through the number\n"
         "is removed one colour...\"")


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: an AI summary sands off the weird parts
    k = 1
    R.beat(k, "accent")
    R.add(text("AI SUMMARIES", 120, WHITE), 540, 450, 0, depth=0.8, boil=0.2)
    card = R.add(panel(880, 300, WHITE, seed=81), 540, 760, 0.1, enter="drop", dur_in=0.25, sfx="paper", rot=-1)
    R.add(L.text_img("YOUR IDEA, SUMMARIZED", L.font("mono", 28), ACCENT + (255,), pad=0), -230, -100, 0.2, parent=card,
          boil=0, sfx=False)
    R.typed("\"A sudoku app.\"", -380, -30, 0.5, 0.6, size=64, kind="display", parent=card)
    R.add(cut("sandpaper", width=420), 1300, 1040, w(k, "sands") - 0.3, enter="cut", drift=(-520, 0), dur_in=0.1,
          t1=w(k, "weird") + 0.2, exit="fade", dur_out=0.2)
    R.add(stamp("WEIRD PARTS: GONE", 70, rot=-6, color=WHITE), 540, 1200, w(k, "weird") - 0.05, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 2 the weird parts are the idea
    k = 2
    R.beat(k)
    R.add(text("THE WEIRD PARTS", 110, INK), 540, 450, S(k) + 0.03, enter="drop", dur_in=0.22)
    for i, n in enumerate(["neon numbers", "a beam of light", "one colour leaves", "a colour sequence"]):
        R.add(chip(n, 46), 400 + (i % 2) * 280, 640 + i * 120, S(k) + 0.2 + 0.15 * i, enter="pop", dur_in=0.2,
              rot=(-4, 3, -2, 4)[i])
    R.add(stamp("ARE THE IDEA", 110, rot=-6), 540, 1130, w(k, "idea") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 THE TURN: Flayel keeps two things
    k = 3
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=600, height=380)
    R.add(box(440, 300, "THE CLEAN\nVERSION", 70, kind="display"), 290, 900, max(t2 - 0.3, w(k, "clean") - 0.1),
          enter="drop", dur_in=0.22, rot=-3, sfx="paper")
    R.add(box(440, 300, "YOUR EXACT\nWORDS", 70, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 790, 900,
          max(t2, w(k, "exact") - 0.1), enter="drop", dur_in=0.22, rot=3, sfx="paper")
    R.add(label("BOTH", 44, WHITE, INK), 540, 1130, max(t2 + 0.2, w(k, "words") - 0.05), enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 860))

    # 4 a real draft, spoken into Flayel (verbatim)
    k = 4
    R.beat(k)
    R.add(label("A REAL DRAFT, SPOKEN INTO FLAYEL", 32, WHITE, INK), 540, 430, S(k) + 0.03, enter="pop", dur_in=0.2)
    card = R.add(panel(940, 520, WHITE, seed=83), 540, 800, S(k) + 0.1, enter="drop", dur_in=0.22, sfx="paper", rot=-1)
    R.add(L.text_img("IN YOUR WORDS", L.font("mono", 28), ACCENT + (255,), pad=0), -300, -210, S(k) + 0.2, parent=card,
          boil=0, sfx=False)
    R.typed(QUOTE, -420, -160, w(k, "Neon") - 0.1, we(k, "number") - w(k, "Neon") + 0.3, size=40, parent=card)
    R.add(L.text_img("(verbatim, typos and all)", L.font("mono", 26), INK + (255,), pad=0), 540, 1120,
          w(k, "number") - 0.2, enter="fade", dur_in=0.3, sfx=False)
    R.end(k, (1.0, 1.05, 540, 800))

    # 5 messy, specific, impossible to fake
    k = 5
    R.beat(k, "ink")
    for i, (n, cue) in enumerate([("MESSY.", "Messy"), ("SPECIFIC.", "Specific"), ("IMPOSSIBLE\nTO FAKE.", "Impossible")]):
        R.add(text(n, 130, WHITE if i < 2 else ACCENT, spacing=0), 540, 520 + i * 260, w(k, cue) - 0.05, enter="stamp",
              dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 every AI gets both: your idea, not a safer copy
    k = 6
    R.beat(k)
    R.add(chip("clean version", 40), 300, 480, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(chip("your exact words", 40, WHITE, ACCENT, outline=ACCENT), 780, 480, S(k) + 0.1, enter="pop", dur_in=0.2)
    R.add(kit.arrow(120, -90, color=INK), 540, 620, w(k, "reads") - 0.1, enter="wipe_down", dur_in=0.2)
    R.add(box(560, 180, "ANY AI", 100, kind="display", bg=INK, fg=WHITE, outline=INK), 540, 800, w(k, "AI") - 0.1,
          enter="drop", dur_in=0.22)
    R.add(text("YOUR IDEA", 120, INK), 540, 1030, w(k, "your", 2) - 0.1, enter="stamp", dur_in=0.22)
    R.add(stamp("NOT A SAFER COPY", 72, rot=-6), 540, 1220, w(k, "safer") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 7 keep your words, keep your idea
    k = 7
    R.beat(k, "accent")
    R.add(text("KEEP YOUR\nWORDS.", 150, WHITE, spacing=0), 540, 620, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(text("KEEP YOUR\nIDEA.", 150, INK, spacing=0), 540, 980, w(k, "idea") - 0.15, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 800))
    return R.finish(drops=[S(3)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
