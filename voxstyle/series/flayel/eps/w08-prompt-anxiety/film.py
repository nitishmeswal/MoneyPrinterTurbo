"""PAIN POINT 08: prompt anxiety (Hostinger, Oct 2026, 1,002 U.S. AI users: 67%; >1 in 4 prompt > task)."""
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
    R.counter(["0%", "22%", "45%", "67%"], 540, 560, 0.2, 0.7, size=260, color=WHITE, last_color=WHITE)
    R.add(text("PROMPT\nANXIETY", 140, INK, spacing=0), 540, 900, w(k, "anxiety") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))

    k = 2
    R.beat(k)
    R.add(text("1 IN 4+", 200, INK), 540, 500, S(k) + 0.03, enter="stamp", dur_in=0.22)
    R.add(box(400, 170, "THE PROMPT", 66, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 260, 800,
          w(k, "prompt") - 0.1, enter="pop", dur_in=0.2)
    R.add(text(">", 140, INK), 540, 800, w(k, "longer") - 0.1, enter="pop", dur_in=0.2)
    R.add(box(400, 170, "THE TASK", 66, kind="display"), 820, 800, w(k, "task") - 0.1, enter="pop", dur_in=0.2)
    R.add(label("TAKES LONGER THAN DOING IT", 36, WHITE, INK), 540, 1000, w(k, "longer"), enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 760))

    k = 3
    R.beat(k)
    R.counter(["0", "250", "500", "750", "1,002"], 540, 640, S(k) + 0.1, 0.6, size=220, color=INK, last_color=ACCENT)
    R.add(label("AI USERS ASKED", 44, WHITE, INK), 540, 840, w(k, "AI") - 0.1, enter="pop", dur_in=0.2)
    R.source(S(k) + 0.3, y=980)
    R.end(k, (1.0, 1.05, 540, 740))

    k = 4
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=560, height=360)
    R.add(text("A GOOD PROMPT", 120, INK), 540, 600, t2 - 0.35, enter="stamp", dur_in=0.22)
    R.add(box(470, 360, "CONTEXT", 70, kind="display", sub="who you are\nwhat you're building\nwhat you decided",
              sub_size=30), 285, 960, max(t2 - 0.1, w(k, "context") - 0.1), enter="drop", dur_in=0.22, sfx="paper")
    R.add(box(470, 360, "THE\nQUESTION", 70, kind="display"), 795, 960, max(t2, w(k, "Half") - 0.05), enter="drop",
          dur_in=0.22, sfx="paper")
    R.add(label("HALF", 40, WHITE, ACCENT), 285, 760, max(t2, w(k, "Half")), enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 860))

    k = 5
    R.beat(k)
    R.add(text("FLAYEL WRITES\nTHIS HALF", 100, INK, spacing=0), 540, 430, S(k) + 0.03, enter="drop", dur_in=0.22)
    R.add(box(470, 360, "CONTEXT", 70, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT,
              sub="written by Flayel", sub_size=30), 285, 800, S(k) + 0.03, enter="stamp", dur_in=0.22)
    R.add(box(470, 360, "THE\nQUESTION", 70, kind="display"), 795, 800, S(k), sfx=False)
    R.add(stamp("EVERY TIME", 100, rot=-6), 540, 1140, w(k, "every") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 800))

    k = 6
    R.beat(k, "accent")
    R.add(text("YOU JUST ASK\nTHE QUESTION.", 130, WHITE, spacing=0), 540, 700, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 740))
    return R.finish(drops=[S(4)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
