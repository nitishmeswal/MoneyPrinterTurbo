"""FLAYEL, EXPLAINED 02: just say it (voice onboarding, draft cards, signed out)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def wave(w=820, h=180, n=46, seed=3):
    import random
    r = random.Random(seed)
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    bw = w / n
    for i in range(n):
        a = (0.25 + 0.75 * abs(r.gauss(0, 0.5))) * h * 0.9
        a = min(a, h - 6)
        x = i * bw + bw * 0.2
        d.rounded_rectangle((x, (h - a) / 2, x + bw * 0.6, (h + a) / 2), radius=int(bw * 0.3), fill=ACCENT + (255,))
    return im


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: the best ideas arrive when you can't type
    k = 1
    R.beat(k, "accent")
    R.add(text("YOUR BEST IDEAS", 110, WHITE), 540, 440, 0, depth=0.8, boil=0.2)
    R.add(cut("microphone", height=560), 540, 860, 0, rot=-6, depth=1.0)
    R.add(stamp("CAN'T TYPE", 100, rot=-8, color=WHITE), 560, 1200, w(k, "can't") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.06, 540, 840))

    # 2 on a walk, in the shower, halfway through a call
    k = 2
    R.beat(k)
    for i, (name, cue, rot) in enumerate([("ON A WALK", "walk", -4), ("IN THE SHOWER", "shower", 3),
                                          ("HALFWAY THROUGH\nA CALL", "call", -2)]):
        R.add(box(760, 230 if i < 2 else 290, name, 80, kind="display"), 540, 520 + i * 290, w(k, cue) - 0.12,
              enter=("slide", "left" if i % 2 == 0 else "right"), dist=900, dur_in=0.3, rot=rot)
    R.add(cut("phone", height=300), 900, 1130, w(k, "call"), enter="pop", dur_in=0.25, rot=12)
    R.end(k, (1.0, 1.05, 540, 840))

    # 3 THE TURN: the shiny bird, then "just talk" on the real voice screen
    k = 3
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=760, height=460)
    R.add(ui("voice", 940, crop=(0.0, 0.08, 0.62, 0.8)), 540, 760, t2 - 0.2, enter="drop", dur_in=0.25, sfx="paper",
          rot=-1)
    for i, (name, cue) in enumerate([("WHAT", "building"), ("WHO", "who"), ("WHAT'S STUCK", "stuck")]):
        R.add(chip(name, 40, WHITE, ACCENT, kind="bold", outline=ACCENT), 200 + i * 300 + (40 if i == 2 else 0), 1210,
              w(k, cue) - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 800))

    # 4 it listens and fills in the project while you speak
    k = 4
    R.beat(k)
    R.add(text("IT LISTENS", 120, INK), 540, 450, S(k) + 0.03, enter="drop", dur_in=0.22)
    R.add(wave(), 540, 650, w(k, "listens"), enter="wipe", dur_in=0.8, boil=0)
    card = R.add(panel(860, 420, WHITE, seed=13), 540, 1010, w(k, "fills") - 0.15, enter="drop", dur_in=0.25,
                 sfx="paper", rot=1)
    R.add(L.text_img("YOUR PROJECT", L.font("mono", 30), ACCENT + (255,), pad=0), -280, -150, w(k, "fills") - 0.1,
          parent=card, boil=0, sfx=False)
    R.typed("A habit app for night-shift\nnurses. Next.js + Supabase.\nStuck on: reminders that\nactually get opened.",
            -390, -100, w(k, "fills"), we(k, "speak") - w(k, "fills") + 0.3, size=40, parent=card)
    R.add(L.text_img("ILLUSTRATIVE EXAMPLE", L.font("mono", 24), INK + (255,), pad=2), 540, 1270, w(k, "fills"),
          enter="fade", dur_in=0.3, sfx=False)
    R.end(k, (1.0, 1.05, 540, 860))

    # 5 every idea becomes a draft card, no account needed (real cards screen)
    k = 5
    R.beat(k)
    R.add(ui("cards", 920), 540, 720, S(k) + 0.03, enter="drop", dur_in=0.25, sfx="paper", rot=-1)
    R.counter(["1 DRAFT CARD", "2 DRAFT CARDS", "3 DRAFT CARDS"], 540, 1090, w(k, "draft") - 0.2, 0.5, size=96,
              color=INK, last_color=ACCENT)
    R.add(stamp("NO ACCOUNT NEEDED", 64, rot=-6), 540, 1240, w(k, "account") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 sign up later and the cards move into your account
    k = 6
    R.beat(k)
    R.add(label("THIS DEVICE", 40, WHITE, INK), 280, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(box(420, 460, "", 48), 280, 760, S(k) + 0.03, enter="pop", dur_in=0.25)
    R.add(label("YOUR ACCOUNT", 40, WHITE, ACCENT), 800, 450, w(k, "account") - 0.3, enter="pop", dur_in=0.2)
    R.add(box(420, 460, "", 48, bg=(222, 234, 252), outline=ACCENT), 800, 760, w(k, "account") - 0.3, enter="pop",
          dur_in=0.25)
    for i in range(3):
        c = R.add(chip(f"idea {i + 1}", 34), 280, 640 + i * 110, S(k) + 0.1 + 0.08 * i, enter="pop", dur_in=0.2,
                  t1=w(k, "move") + 0.12 * i, exit=("slide", "right", 520), dur_out=0.35)
        R.add(chip(f"idea {i + 1}", 34), 800, 640 + i * 110, w(k, "move") + 0.12 * i + 0.33, enter="cut", sfx=False)
    R.add(kit.arrow(110, 0, color=INK), 540, 1100, w(k, "move"), enter="wipe", dur_in=0.25)
    R.add(stamp("NOTHING LOST", 76, rot=-6), 540, 1180, w(k, "Nothing") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 7 talk first
    k = 7
    R.beat(k, "accent")
    R.add(text("TALK FIRST.", 160, WHITE), 540, 600, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(cut("microphone", height=380), 540, 900, S(k) + 0.15, enter="pop", dur_in=0.25, rot=8)
    R.add(stamp("ALREADY SAVED", 76, rot=-6, color=WHITE), 540, 1190, w(k, "saved") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 860))
    return R.finish(drops=[S(3)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
