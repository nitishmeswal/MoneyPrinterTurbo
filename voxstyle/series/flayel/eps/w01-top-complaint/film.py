"""PAIN POINT 01: the #1 complaint (arXiv 2603.25220: context loss most cited for ChatGPT, N=388)."""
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
    R.add(text("WHAT GOES WRONG\nWITH YOUR AI?", 110, WHITE, spacing=0), 540, 500, 0, depth=0.8, boil=0.2)
    R.counter(["0", "97", "194", "291", "388"], 540, 850, 0.3, w(k, "people") - 0.3, size=260, color=INK, last_color=INK)
    R.add(label("PEOPLE ASKED", 44, ACCENT, WHITE), 540, 1060, w(k, "people") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    k = 2
    R.beat(k)
    R.add(text("FOR CHATGPT,\nTHE #1 PROBLEM:", 100, INK, spacing=0), 540, 500, S(k) + 0.03, enter="drop", dur_in=0.22)
    R.add(stamp("LOSING CONTEXT", 104, rot=-6), 540, 820, w(k, "losing") - 0.05, enter="stamp", dur_in=0.22)
    R.source(S(k) + 0.3)
    R.end(k, (1.0, 1.05, 540, 760))

    k = 3
    R.beat(k)
    ch = R.add(panel(880, 380, WHITE, seed=101), 540, 680, S(k) + 0.03, enter="drop", dur_in=0.22, sfx="paper",
               t1=w(k, "new") - 0.05, exit=("slide", "left", 1300), dur_out=0.3)
    R.typed("Here's my project: a habit app,\nNext.js + Supabase, we decided...\n(40 messages later)", -390, -120,
            S(k) + 0.15, w(k, "long") - S(k), size=38, parent=ch)
    R.add(ui("bird_empty", 900), 540, 760, w(k, "new") + 0.1, enter=("slide", "right"), dist=900, dur_in=0.3, rot=1)
    R.add(label("NEW CHAT", 40, WHITE, INK), 540, 460, w(k, "new") + 0.1, enter="pop", dur_in=0.2)
    R.add(stamp("GONE.", 150, rot=-8), 560, 1130, w(k, "gone") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 800))

    k = 4
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=560, height=360)
    R.add(text("OUTSIDE\nTHE CHAT", 110, INK, spacing=0), 540, 560, t2 - 0.35, enter="stamp", dur_in=0.22)
    R.add(ui("brain", 900), 540, 1000, max(t2 - 0.1, w(k, "memory") - 0.2), enter="drop", dur_in=0.25, sfx="paper",
          rot=-1)
    R.end(k, (1.0, 1.04, 540, 860))

    k = 5
    R.beat(k)
    R.add(ui("bird_injected", 940), 540, 760, S(k) + 0.03, enter="drop", dur_in=0.22, sfx="paper", rot=-1)
    R.add(kit.bird(160), 880, 470, w(k, "tap") - 0.2, enter="pop", dur_in=0.2)
    R.add(stamp("ONE TAP", 110, rot=-7), 540, 1180, w(k, "tap") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    k = 6
    R.beat(k, "accent")
    R.add(text("THE #1 COMPLAINT\nHAS A FIX.", 110, WHITE, spacing=0), 540, 600, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(stamp("REMEMBER ONCE.", 88, rot=-6, color=WHITE), 540, 920, w(k, "Remember") - 0.05, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))
    return R.finish(drops=[S(4)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
