"""FLAYEL, EXPLAINED 09: Retrace (in the works: flayel-api PR #26 + docs/RETRACE.md; labelled IN THE WORKS)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: results kept, reasons lost
    k = 1
    R.beat(k, "accent")
    R.add(text("AI WORK KEEPS", 110, WHITE), 540, 460, 0, depth=0.8, boil=0.2)
    R.add(box(780, 210, "THE RESULTS", 96, kind="display"), 540, 720, w(k, "results") - 0.1, enter="drop", dur_in=0.22,
          rot=-2)
    reasons = box(780, 210, "THE REASONS", 96, kind="display")
    R.add(reasons, 540, 1010, w(k, "loses") - 0.05, enter="drop", dur_in=0.22, rot=2, t1=w(k, "reasons") + 0.25,
          exit="ghost", dur_out=0.6, ghost_img=L.ghost(reasons))
    R.add(stamp("LOST", 110, rot=-8, color=WHITE), 760, 1180, w(k, "reasons") + 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 six weeks later: the code, but not the why
    k = 2
    R.beat(k)
    R.counter(["WEEK 1", "WEEK 2", "WEEK 4", "WEEK 6"], 540, 470, S(k) + 0.05, 0.6, size=120, color=INK, last_color=ACCENT)
    code = R.add(kit.terminal(900, 360, "main.ts"), 540, 830, w(k, "code") - 0.2, enter="drop", dur_in=0.22, sfx="paper",
                 rot=-1)
    R.typed("const plan = 'pro-only';\nconst trial = 0;   // ???", -400, -70, w(k, "code"), 0.8, size=40,
            color=(220, 224, 232), parent=code)
    R.add(stamp("BUT WHY?", 120, rot=-7), 540, 1180, w(k, "why") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 THE TURN: bird, then RETRACE, in the works
    k = 3
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=700, height=430)
    R.add(text("RETRACE", 200, INK), 540, 620, max(t2 - 0.35, w(k, "Retrace") - 0.1), enter="stamp", dur_in=0.22)
    R.add(stamp("IN THE WORKS", 80, rot=-6), 540, 830, max(t2 - 0.1, w(k, "building")), enter="stamp", dur_in=0.22)
    R.add(cut("filmreel", height=300), 540, 1110, max(t2 + 0.1, w(k, "Retrace")), enter="pop", dur_in=0.22, rot=6)
    R.end(k, (1.0, 1.04, 540, 880))

    # 4 replays the project the way you thought it, oldest to newest
    k = 4
    R.beat(k)
    R.add(cut("filmreel", height=300), 860, 520, S(k) + 0.03, enter="pop", dur_in=0.25, rot=8)
    R.add(text("REPLAYS HOW\nYOU THOUGHT", 84, INK, spacing=0), 400, 510, w(k, "replays") - 0.05, enter="drop",
          dur_in=0.22)
    seq = [("YOUR OWN WORDS", "words", True), ("SESSION 1", "session", False), ("CAPTURE", "capture", False),
           ("SESSION 2", "oldest", False), ("CAPTURE", "newest", False)]
    for i, (n, cue, hot) in enumerate(seq):
        y = 760 + i * 105
        R.add(chip(n, 38, WHITE if hot else INK, ACCENT if hot else WHITE, kind="bold", outline=ACCENT if hot else INK),
              360 + i * 60, y, w(k, cue) - 0.1, enter=("slide", "left"), dist=500, dur_in=0.22)
    R.add(kit.arrow(400, -90, color=ACCENT, width=10), 900, 980, w(k, "oldest") - 0.05, enter="wipe_down", dur_in=0.5)
    R.add(label("OLDEST TO NEWEST", 28, WHITE, INK, kind="mono"), 900, 1260, w(k, "newest") - 0.1, enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 5 every decision will carry its because
    k = 5
    R.beat(k)
    card = R.add(panel(900, 420, WHITE, seed=27), 540, 780, S(k) + 0.03, enter="drop", dur_in=0.22, sfx="paper", rot=-1)
    R.typed("DECISION: pro-only, no trial", -400, -140, S(k) + 0.1, 0.6, size=42, parent=card)
    R.add(L.highlight(330, 60), -230, 20, w(k, "because") - 0.1, enter="wipe", dur_in=0.2, parent=card, boil=0,
          sfx=False, opacity=0.9)
    R.typed("BECAUSE: ...", -390, -10, w(k, "because"), 0.4, size=50, parent=card)
    R.add(L.text_img("ILLUSTRATIVE", L.font("mono", 24), INK + (255,), pad=2), 540, 1040, S(k) + 0.3, enter="fade",
          dur_in=0.3, sfx=False)
    R.add(stamp("EVERY DECISION", 80, rot=-6), 540, 1200, w(k, "decision") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 hand it to any AI, rebuild from any point
    k = 6
    R.beat(k)
    R.add(cut("projector", height=360), 300, 640, S(k) + 0.03, enter=("slide", "left"), dist=600, rot=-4)
    R.add(chip("Copy for AI", 46, WHITE, ACCENT, outline=ACCENT), 780, 560, w(k, "Hand") + 0.2, enter="pop", dur_in=0.2)
    R.add(chip("Rebuild from here", 46), 720, 720, w(k, "rebuild") - 0.05, enter="pop", dur_in=0.2)
    R.add(text("REASONING\nINTACT", 120, INK, spacing=0), 540, 1050, w(k, "reasoning") - 0.05, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 7 results are easy to keep; Retrace keeps the reasons
    k = 7
    R.beat(k, "accent")
    R.add(text("RESULTS:\nEASY TO KEEP", 120, WHITE, spacing=0), 540, 590, S(k) + 0.02, enter="fade", dur_in=0.15)
    R.add(text("REASONS:", 120, INK), 540, 860, w(k, "Retrace") - 0.1, enter="fade", dur_in=0.15)
    R.add(stamp("RETRACE", 130, rot=-6, color=WHITE), 540, 1030, w(k, "Retrace") + 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))
    return R.finish(drops=[S(3)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
