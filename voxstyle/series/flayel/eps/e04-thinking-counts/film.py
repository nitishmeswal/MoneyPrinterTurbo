"""FLAYEL, EXPLAINED 04: thinking counts (captures: thoughts and paper ships; the Crown)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: most building happens when you're not building
    k = 1
    R.beat(k, "accent")
    R.add(text("MOST OF YOUR\nBUILDING HAPPENS", 104, WHITE, spacing=0), 540, 500, 0, depth=0.8, boil=0.2)
    R.add(cut("laptop", width=600), 540, 900, 0, rot=-4, depth=1.0)
    R.add(stamp("LAPTOP CLOSED", 84, rot=-8, color=WHITE), 560, 1200, w(k, "not") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 a thought on a walk, a decision in a call, a feature shipped on paper
    k = 2
    R.beat(k)
    rows = [("headphones", "A THOUGHT\nON A WALK", "thought", 520), ("phone", "A DECISION\nIN A CALL", "decision", 820),
            ("paperboat", "A FEATURE\nSHIPPED ON PAPER", "feature", 1130)]
    for i, (prop, name, cue, y) in enumerate(rows):
        left = i % 2 == 0
        R.add(cut(prop, height=230 if prop != "paperboat" else 130), 200 if left else 850, y, w(k, cue) - 0.12,
              enter="pop", dur_in=0.22, rot=(-6, 6, -3)[i])
        R.add(text(name, 74, INK), 690 if left else 430, y, w(k, cue) - 0.05, enter=("slide", "right" if left else "left"),
              dist=500, dur_in=0.25)
    R.add(L.ring(540, 200, seed=5), 690, 1130, w(k, "paper") - 0.05, enter="sweep", dur_in=0.4, boil=0)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 THE TURN: bird, then CAPTURES: thoughts + paper ships
    k = 3
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=700, height=440)
    R.add(text("CAPTURES", 160, INK), 540, 560, max(t2 - 0.3, w(k, "captures") - 0.1), enter="stamp", dur_in=0.22)
    R.add(chip("thought", 52, WHITE, ACCENT, outline=ACCENT), 300, 760, max(t2, w(k, "Thoughts") - 0.05), enter="pop",
          dur_in=0.2, rot=-3)
    R.add(cut("headphones", height=260), 300, 1040, max(t2 + 0.05, w(k, "Thoughts")), enter="pop", dur_in=0.22, rot=-5)
    R.add(chip("paper ship", 52), 780, 760, max(t2 + 0.1, w(k, "paper") - 0.05), enter="pop", dur_in=0.2, rot=3)
    R.add(cut("paperboat", width=420), 780, 1040, max(t2 + 0.15, w(k, "paper")), enter="pop", dur_in=0.22, rot=4)
    R.end(k, (1.0, 1.04, 540, 860))

    # 4 lands in your project's memory, not a random notes app (real captures screen)
    k = 4
    R.beat(k)
    R.add(ui("captures", 760), 610, 760, S(k) + 0.03, enter="drop", dur_in=0.25, sfx="paper", rot=1)
    R.add(label("IN SECONDS", 34, WHITE, ACCENT), 300, 430, w(k, "seconds") - 0.05, enter="pop", dur_in=0.2, rot=-3)
    R.add(cut("postits", height=230), 200, 1150, w(k, "random") - 0.2, enter=("slide", "left"), dist=600, rot=-8)
    R.add(label("A RANDOM NOTES APP", 28, INK, WHITE), 220, 1290, w(k, "random"), enter="pop", dur_in=0.2)
    R.add(L.scribble_line(380, width=12), 220, 1290, w(k, "app") + 0.05, enter="wipe", dur_in=0.25)
    R.end(k, (1.0, 1.05, 560, 800))

    # 5 the Crown reads them and turns paper ships into first steps
    k = 5
    R.beat(k)
    R.add(cut("crown", height=300), 250, 520, S(k) + 0.03, enter="drop", dur_in=0.25, rot=-6)
    R.add(text("THE CROWN", 100, INK), 700, 480, w(k, "Crown") - 0.05, enter="stamp", dur_in=0.2)
    R.add(label("FLAYEL'S AI COFOUNDER", 30, WHITE, ACCENT), 700, 590, w(k, "cofounder") - 0.1, enter="pop",
          dur_in=0.2)
    R.add(cut("paperboat", height=220), 250, 950, w(k, "paper") - 0.1, enter="pop", dur_in=0.22, rot=-4)
    R.add(kit.arrow(170, 0, color=INK), 520, 950, w(k, "turns") - 0.05, enter="wipe", dur_in=0.22)
    stp = R.add(panel(400, 300, WHITE, seed=9), 820, 960, w(k, "first") - 0.15, enter="drop", dur_in=0.22,
                sfx="paper", rot=2)
    R.add(L.text_img("FIRST STEPS", L.font("mono", 30), ACCENT + (255,), pad=0), 0, -100, w(k, "first"), parent=stp,
          boil=0, sfx=False)
    R.typed("1. ...\n2. ...\n3. ...", -150, -60, w(k, "first") + 0.1, 0.6, size=40, parent=stp)
    R.add(ui("crown", 760, crop=(0.0, 0.0, 0.75, 0.62)), 540, 1240, w(k, "reads") - 0.1, enter=("slide", "up"),
          dist=500, dur_in=0.3, rot=-1, z=-1)
    R.end(k, (1.0, 1.05, 540, 800))

    # 6 a project you keep capturing for stays fresh, even on days you don't ship
    k = 6
    R.beat(k)
    R.add(text("NO SHIP TODAY?", 100, INK), 540, 470, S(k) + 0.03, enter="drop", dur_in=0.22)
    days = ["MON", "TUE", "WED", "THU", "FRI"]
    for i, d in enumerate(days):
        x = 140 + i * 200
        R.add(box(170, 120, d, 40, kind="bold"), x, 760, S(k) + 0.1 + 0.07 * i, enter="pop", dur_in=0.2)
        R.add(chip("thought" if i % 2 == 0 else "ship", 26, WHITE, ACCENT, outline=ACCENT), x, 880,
              w(k, "capturing") + 0.1 * i, enter="pop", dur_in=0.18, rot=(-4, 3)[i % 2])
    R.add(stamp("STILL FRESH", 100, rot=-6), 540, 1120, w(k, "fresh") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 7 thinking counts
    k = 7
    R.beat(k, "accent")
    R.add(text("THINKING", 170, WHITE), 540, 640, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(text("COUNTS.", 170, INK), 540, 820, w(k, "counts") - 0.05, enter="stamp", dur_in=0.22)
    R.add(label("FLAYEL COUNTS IT", 44, ACCENT, WHITE), 540, 1060, w(k, "Flayel") - 0.05, enter=("slide", "up"),
          dist=300, dur_in=0.25)
    R.end(k, (1.0, 1.05, 540, 820))
    return R.finish(drops=[S(3)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
