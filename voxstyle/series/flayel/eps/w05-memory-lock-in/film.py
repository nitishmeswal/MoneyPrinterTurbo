"""PAIN POINT 05: memory lock-in (vendor memories, partial imports at best; Flayel's 5 formats are real)."""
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
    for i, (n, cue) in enumerate([("ChatGPT", "ChatGPT"), ("Claude", "Claude"), ("Gemini", "Gemini")]):
        y = 480 + i * 270
        R.add(box(600, 190, f"{n}\nREMEMBERS YOU", 56, kind="display"), 470, y, w(k, cue) - 0.1, enter="pop", dur_in=0.22,
              rot=(-2, 2, -1)[i])
    R.end(k, (1.0, 1.05, 540, 800))

    k = 2
    R.beat(k)
    for i, n in enumerate(["ChatGPT", "Claude", "Gemini"]):
        b = R.add(box(300, 160, n, 60, kind="display"), 200 + i * 340, 560, S(k) + 0.03 + 0.08 * i, enter="pop",
                  dur_in=0.2)
        R.add(cut("padlock", height=150), 0, 165, w(k, "own") - 0.1 + 0.1 * i, enter="pop", dur_in=0.2, parent=b)
    R.add(label("EACH KEEPS ITS OWN MEMORY", 36, WHITE, INK), 540, 880, w(k, "own") - 0.05, enter="pop", dur_in=0.2)
    R.add(stamp("MOVING IT: PARTIAL AT BEST", 64, rot=-6), 540, 1060, w(k, "partial") - 0.05, enter="stamp", dur_in=0.22)
    R.source(S(k) + 0.3, y=1240)
    R.end(k, (1.0, 1.05, 540, 780))

    k = 3
    R.beat(k, "ink")
    R.add(text("SWITCH TOOLS", 130, WHITE), 540, 600, S(k) + 0.03, enter="stamp", dur_in=0.22)
    R.add(stamp("START OVER", 130, rot=-7, color=ACCENT), 540, 880, w(k, "over") - 0.15, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))

    k = 4
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=560, height=360)
    R.add(box(760, 240, "YOUR PROJECT'S\nMEMORY", 80, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 540, 640,
          t2 - 0.35, enter="drop", dur_in=0.22, sfx="paper")
    R.add(cut("keys", height=260), 300, 1000, max(t2, w(k, "project") - 0.1), enter="pop", dur_in=0.22, rot=-6)
    R.add(text("NOT ONE AI\nCOMPANY'S", 90, INK, spacing=0), 700, 1000, max(t2 + 0.1, w(k, "company") - 0.1),
          enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.04, 540, 860))

    k = 5
    R.beat(k)
    R.add(text("THE SAME PROJECT,\n5 WAYS", 100, INK, spacing=0), 540, 480, S(k) + 0.03, enter="drop", dur_in=0.22)
    fmts = [("CLAUDE", "Claude", 300, 760), ("GPT", "GPT", 780, 760), ("CURSOR", "Cursor", 300, 900),
            ("GEMINI", "Gemini", 780, 900), ("UNIVERSAL", "universal", 540, 1040)]
    for i, (n, cue, x, y) in enumerate(fmts):
        R.add(chip(n, 48, WHITE if i == 4 else INK, ACCENT if i == 4 else WHITE, kind="bold",
                   outline=ACCENT if i == 4 else INK), x, y, w(k, cue) - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 800))

    k = 6
    R.beat(k, "accent")
    R.add(text("YOUR MEMORY\nFOLLOWS YOU.", 130, WHITE, spacing=0), 540, 620, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(stamp("NOT THE VENDOR", 100, rot=-6, color=INK), 540, 940, w(k, "vendor") - 0.2, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))
    return R.finish(drops=[S(4)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
