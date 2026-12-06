"""PAIN POINT 02: two in three developers say AI misses critical context (Qodo 2025, 609 devs; 44% stat)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def person(color, h=300):
    im = Image.new("RGBA", (int(h * 0.6), h))
    d = ImageDraw.Draw(im)
    r = h * 0.17
    d.ellipse((im.width / 2 - r, 0, im.width / 2 + r, 2 * r), fill=color + (255,))
    d.rounded_rectangle((0, 2 * r + 12, im.width, h), radius=int(h * 0.18), fill=color + (255,))
    return L.sticker(im, border=6, shadow=(4, 6), blur=5)


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    k = 1
    R.beat(k, "accent")
    R.add(text("2 IN 3", 260, WHITE), 540, 560, 0, depth=0.8, boil=0.2)
    R.add(text("DEVELOPERS SAY AI MISSES\nCRITICAL CONTEXT", 80, INK, spacing=0), 540, 850, w(k, "misses") - 0.2,
          enter="fade", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 760))

    k = 2
    R.beat(k)
    for i in range(3):
        R.add(person(ACCENT if i < 2 else (170, 170, 170)), 260 + i * 280, 640, S(k) + 0.05 + 0.12 * i, enter="pop",
              dur_in=0.22)
    R.counter(["0", "203", "406", "609"], 540, 980, w(k, "six") - 0.2, 0.6, size=150, color=INK, last_color=INK)
    R.add(label("DEVELOPERS SURVEYED", 36, WHITE, INK), 540, 1130, w(k, "developers") - 0.1, enter="pop", dur_in=0.2)
    R.source(S(k) + 0.3, y=1250)
    R.end(k, (1.0, 1.05, 540, 820))

    k = 3
    R.beat(k)
    R.add(text("AI MADE MY\nCODE WORSE", 110, INK, spacing=0), 540, 520, S(k) + 0.03, enter="drop", dur_in=0.22)
    R.counter(["0%", "15%", "30%", "44%"], 540, 840, w(k, "forty-four") - 0.3, 0.5, size=220, color=INK,
              last_color=ACCENT)
    R.add(label("BLAME MISSING CONTEXT", 44, WHITE, ACCENT), 540, 1060, w(k, "blame") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 780))

    k = 4
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=560, height=360)
    R.add(text("BEFORE IT WRITES\nA LINE", 100, INK, spacing=0), 540, 600, t2 - 0.35, enter="stamp", dur_in=0.22)
    for i, (n, cue) in enumerate([("YOUR STACK", "stack"), ("YOUR DECISIONS", "decisions"),
                                  ("WHAT BROKE LAST WEEK", "broke")]):
        R.add(chip(n, 44, WHITE, ACCENT, kind="bold", outline=ACCENT), 540, 880 + i * 130, max(t2, w(k, cue) - 0.1),
              enter=("slide", "left" if i % 2 else "right"), dist=600, dur_in=0.22)
    R.end(k, (1.0, 1.04, 540, 860))

    k = 5
    R.beat(k)
    R.add(cut("robotarm", height=480), 540, 650, S(k) + 0.03, enter="pop", dur_in=0.25, rot=-3)
    R.add(text("NOT DUMB.", 110, INK), 540, 1000, w(k, "dumb") - 0.1, enter="fade", dur_in=0.15)
    R.add(L.scribble_line(560, width=14), 540, 1000, w(k, "uninformed") - 0.2, enter="wipe", dur_in=0.2)
    R.add(stamp("UNINFORMED.", 110, rot=-6), 540, 1200, w(k, "uninformed") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    k = 6
    R.beat(k, "accent")
    R.add(text("INFORM IT ONCE.", 130, WHITE), 540, 640, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(label("FLAYEL CARRIES IT FROM THERE", 40, ACCENT, WHITE), 540, 860, w(k, "carries") - 0.1,
          enter=("slide", "up"), dist=300, dur_in=0.25)
    R.end(k, (1.0, 1.05, 540, 760))
    return R.finish(drops=[S(4)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
