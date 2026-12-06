"""PAIN POINT 07: feels faster, isn't (METR RCT 2025: forecast +24%, measured 19% slower, still felt ~20% faster).
Ship Score 57 -> 59 = Flayel's own over the last two logged sessions."""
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
    R.add(label("EXPECTED", 44, ACCENT, WHITE), 540, 470, 0, depth=0.8, boil=0.2)
    R.counter(["+0%", "+8%", "+16%", "+24%"], 540, 700, 0.2, w(k, "twenty-four") - 0.2, size=240, color=WHITE,
              last_color=WHITE)
    R.add(text("FASTER WITH AI", 110, INK), 540, 920, w(k, "faster") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 740))

    k = 2
    R.beat(k)
    R.add(label("MEASURED", 44, WHITE, INK), 540, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.counter(["0%", "7%", "13%", "19%"], 540, 650, w(k, "nineteen") - 0.3, 0.4, size=240, color=INK,
              last_color=ACCENT)
    R.add(text("SLOWER", 120, INK), 540, 850, w(k, "slower") - 0.05, enter="stamp", dur_in=0.2)
    R.add(stamp("STILL FELT FASTER", 80, rot=-6), 540, 1050, w(k, "felt") - 0.1, enter="stamp", dur_in=0.22)
    R.source(S(k) + 0.3, y=1220)
    R.end(k, (1.0, 1.05, 540, 760))

    k = 3
    R.beat(k)
    R.add(cut("hourglass", height=460), 260, 760, S(k) + 0.03, enter="pop", dur_in=0.25, rot=-4)
    R.add(label("WHERE THE TIME WENT", 34, WHITE, INK), 700, 470, S(k) + 0.1, enter="pop", dur_in=0.2)
    for i, (n, cue) in enumerate([("PROMPTING", "prompting"), ("WAITING", "waiting"), ("REVIEWING", "reviewing")]):
        R.add(chip(n, 52, WHITE if i == 0 else INK, ACCENT if i == 0 else WHITE, kind="bold",
                   outline=ACCENT if i == 0 else INK), 720, 640 + i * 170, w(k, cue) - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 780))

    k = 4
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=560, height=360)
    R.add(chip("PROMPTING", 70, WHITE, ACCENT, kind="bold", outline=ACCENT), 540, 640, t2 - 0.35, enter="stamp",
          dur_in=0.22)
    R.add(L.scribble_line(440, color=INK, width=14), 540, 640, max(t2, w(k, "cuts") - 0.05), enter="wipe", dur_in=0.25)
    R.add(text("YOUR CONTEXT:\nALREADY WRITTEN", 100, INK, spacing=0), 540, 900, max(t2, w(k, "written") - 0.4),
          enter="stamp", dur_in=0.22)
    R.add(label("FLAYEL CAN'T MAKE THE MODEL SMARTER", 30, WHITE, INK), 540, 1150, max(t2 + 0.2, w(k, "smarter") - 0.1),
          enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 840))

    k = 5
    R.beat(k)
    R.add(text("SHIP SCORE", 130, INK), 540, 480, S(k) + 0.03, enter="drop", dur_in=0.22)
    R.counter(["57", "58", "59"], 540, 740, w(k, "Ship") + 0.2, 0.6, size=240, color=INK, last_color=ACCENT)
    R.add(label("FLAYEL'S OWN, LAST TWO SESSIONS", 30, WHITE, INK), 540, 930, w(k, "counts") - 0.1, enter="pop",
          dur_in=0.2)
    R.add(chip("what you shipped", 46, WHITE, ACCENT, outline=ACCENT), 540, 1070, w(k, "shipped") - 0.1, enter="pop",
          dur_in=0.2)
    R.add(chip("how busy you felt", 40, (150, 150, 150), (236, 232, 222), outline=(170, 170, 170)), 540, 1190,
          w(k, "busy") - 0.1, enter="pop", dur_in=0.2)
    R.add(L.scribble_line(420, width=10), 540, 1190, w(k, "felt") + 0.05, enter="wipe", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    k = 6
    R.beat(k, "accent")
    R.add(text("MEASURE IT.", 170, WHITE), 540, 640, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(text("DON'T JUST FEEL IT.", 100, INK), 540, 840, w(k, "feel") - 0.2, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))
    return R.finish(drops=[S(4)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
