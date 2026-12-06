"""In Flayel: SOUNDAERO (idea stage, Ship Score 10). Layout = the founder's own description (design left, sound
meter right); drawn as a CONCEPT."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def meter(levels, w=300, h=560, color=None):
    """Vertical bar meter (one bar per frequency band)."""
    color = color or ACCENT
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=22, fill=(20, 24, 34, 255))
    n = len(levels)
    bw = (w - 40) / n
    for i, v in enumerate(levels):
        top = h - 24 - (h - 60) * v
        d.rounded_rectangle((20 + i * bw + 3, top, 20 + (i + 1) * bw - 3, h - 24), radius=6, fill=color + (255,))
    return L.sticker(im, border=6, shadow=(5, 8), blur=7)


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: design a bike by how it should sound
    k = 1
    R.beat(k, "accent")
    R.add(text("DESIGN A BIKE", 130, WHITE), 540, 460, 0, depth=0.8, boil=0.2)
    R.add(cut("motorbike", width=760), 540, 820, 0.1, enter=("slide", "left"), dist=900, dur_in=0.35, rot=-2)
    R.add(cut("speaker", height=300), 860, 1110, w(k, "sound") - 0.3, enter="pop", dur_in=0.22, rot=6)
    R.add(stamp("BY ITS SOUND", 96, rot=-7, color=WHITE), 420, 1180, w(k, "sound") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 THE TURN: Soundaero, an idea in Flayel
    k = 2
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=640, height=420)
    R.add(text("SOUNDAERO", 180, INK), 540, 620, max(t2 - 0.35, w(k, "Soundaero") - 0.1), enter="stamp", dur_in=0.22)
    R.add(label("AN IDEA IN FLAYEL", 36, WHITE, INK), 540, 770, max(t2 - 0.1, w(k, "idea") - 0.05), enter="pop",
          dur_in=0.2)
    R.add(cut("speaker", height=380), 540, 1080, max(t2 + 0.05, w(k, "idea")), enter="pop", dur_in=0.22, rot=-4)
    R.end(k, (1.0, 1.04, 540, 900))

    # 3 left: the vehicle (exhaust, cylinders, aero). right: a live sound meter
    k = 3
    R.beat(k)
    R.add(label("CONCEPT", 26, WHITE, ACCENT), 540, 400, S(k) + 0.05, enter="pop", dur_in=0.2)
    left = R.add(panel(560, 760, WHITE, seed=71), 330, 860, S(k) + 0.05, enter=("slide", "left"), dist=600, dur_in=0.3)
    R.add(cut("sportscar", width=460), 0, -220, w(k, "car") - 0.1, enter="pop", dur_in=0.2, parent=left)
    R.add(cut("motorbike", width=400), 0, 20, w(k, "bike") - 0.1, enter="pop", dur_in=0.2, parent=left)
    for i, (n, cue) in enumerate([("EXHAUST", "Exhaust"), ("CYLINDERS", "cylinders"), ("AERO", "aerodynamics")]):
        R.add(chip(n, 32, kind="bold"), -120 + (i % 2) * 230, 220 + (i // 2) * 90, w(k, cue) - 0.05, enter="pop",
              dur_in=0.18, parent=left)
    R.add(meter([0.3, 0.5, 0.7, 0.55, 0.8, 0.4]), 840, 860, w(k, "meter") - 0.25, enter=("slide", "right"), dist=500,
          dur_in=0.3)
    R.add(label("LIVE SOUND METER", 28, WHITE, INK), 840, 1210, w(k, "meter") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.03, 540, 860))

    # 4 change the exhaust -> the sound changes; pick the sound -> the design follows
    k = 4
    R.beat(k)
    R.add(box(420, 170, "DESIGN", 80, kind="display"), 280, 520, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(box(420, 170, "SOUND", 80, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 800, 520, S(k) + 0.1,
          enter="pop", dur_in=0.2)
    R.add(kit.arrow(110, 0, color=INK), 540, 470, w(k, "sound") - 0.15, enter="wipe", dur_in=0.2)
    R.add(kit.arrow(110, 180, color=ACCENT), 540, 590, w(k, "design") - 0.15, enter="wipe", dur_in=0.2)
    R.add(meter([0.3, 0.5, 0.7, 0.55, 0.8, 0.4], w=260, h=440), 300, 960, w(k, "Change") - 0.1, enter="pop", dur_in=0.2,
          t1=w(k, "changes") - 0.05, exit="fade", dur_out=0.08)
    R.add(meter([0.85, 0.9, 0.6, 0.35, 0.5, 0.95], w=260, h=440, color=(226, 115, 58)), 300, 960,
          w(k, "changes") - 0.05, enter="cut", sfx="blip")
    R.add(chip("exhaust: louder", 34), 760, 900, w(k, "exhaust") - 0.05, enter="pop", dur_in=0.18)
    R.add(chip("design follows", 34, WHITE, ACCENT, outline=ACCENT), 760, 1040, w(k, "follows") - 0.1, enter="pop",
          dur_in=0.18)
    R.end(k, (1.0, 1.05, 540, 820))

    # 5 the hard part, in the founder's words
    k = 5
    R.beat(k)
    R.add(stamp("THE HARD PART", 96, rot=-6), 540, 460, S(k) + 0.03, enter="stamp", dur_in=0.22)
    card = R.add(panel(920, 400, WHITE, seed=73), 540, 820, S(k) + 0.15, enter="drop", dur_in=0.22, sfx="paper", rot=-1)
    R.add(L.text_img("IN THE FOUNDER'S WORDS", L.font("mono", 28), ACCENT + (255,), pad=0), -200, -150, S(k) + 0.2,
          parent=card, boil=0, sfx=False)
    R.typed("\"we have to work on the\naccuracy of getting the\nsystems right\"", -410, -100, w(k, "accuracy") - 0.4,
            we(k, "right") - w(k, "accuracy") + 0.4, size=50, kind="display", parent=card)
    R.add(L.ring(520, 120, seed=12), 380, 800, w(k, "accuracy") + 0.2, enter="sweep", dur_in=0.4, boil=0)
    R.end(k, (1.0, 1.05, 540, 800))

    # 6 Ship Score 10; next: the first working loop for one real user
    k = 6
    R.beat(k, "accent")
    R.counter(["0", "5", "10"], 540, 520, S(k) + 0.03, 0.35, size=200, color=WHITE, last_color=WHITE)
    R.add(label("SHIP SCORE IN FLAYEL", 34, ACCENT, WHITE), 540, 680, S(k) + 0.2, enter="pop", dur_in=0.2)
    R.add(text("FIRST WORKING LOOP", 100, INK), 540, 900, w(k, "loop") - 0.2, enter="stamp", dur_in=0.22)
    R.add(stamp("FOR 1 REAL USER", 80, rot=-6, color=WHITE), 540, 1080, w(k, "user") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))
    return R.finish(drops=[S(2)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
