"""THE VISION 01: models change, you don't."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: a smarter model every few months
    k = 1
    R.beat(k, "accent")
    R.add(text("EVERY FEW\nMONTHS", 130, WHITE, spacing=0), 540, 500, 0, depth=0.8, boil=0.2)
    for i in range(4):
        R.add(box(300, 130, f"MODEL {i + 1}", 56, kind="display", bg=WHITE if i < 3 else INK, fg=INK if i < 3 else WHITE),
              190 + i * 235, 1100 - i * 110, 0.15 + 0.18 * i, enter="pop", dur_in=0.22, rot=(-3, 2, -2, 3)[i])
    R.add(stamp("SMARTER", 90, rot=-8, color=WHITE), 360, 1270, w(k, "smarter") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 faster, cheaper, scarier
    k = 2
    R.beat(k)
    R.add(cut("robotarm", height=520), 280, 800, S(k) + 0.03, enter=("slide", "left"), dist=700, rot=-4)
    for i, (n, cue) in enumerate([("FASTER.", "Faster"), ("CHEAPER.", "Cheaper"), ("SCARIER.", "scarier")]):
        R.add(stamp(n, 96, rot=(-6, 4, -8)[i], color=ACCENT if i == 2 else None), 760, 560 + i * 260, w(k, cue) - 0.05,
              enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 every one starts knowing nothing about you
    k = 3
    R.beat(k)
    for i in range(4):
        x, y = 280 + (i % 2) * 520, 560 + (i // 2) * 330
        b = R.add(box(420, 240, f"MODEL {i + 1}", 70, kind="display"), x, y, S(k) + 0.05 + 0.12 * i, enter="pop",
                  dur_in=0.2, rot=(-2, 2, 3, -3)[i])
        R.add(chip("knows you: ?", 30, WHITE, ACCENT, outline=ACCENT), 0, 80, w(k, "nothing") - 0.2 + 0.08 * i,
              enter="pop", dur_in=0.18, parent=b)
    R.add(stamp("STARTS AT ZERO", 84, rot=-6), 540, 1240, w(k, "nothing") + 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 4 the model is rented; your vision stays yours
    k = 4
    R.beat(k)
    R.add(box(520, 200, "THE MODEL", 90, kind="display"), 540, 500, S(k) + 0.03, enter="drop", dur_in=0.22,
          t1=w(k, "replaced") - 0.05, exit=("slide", "right", 1100), dur_out=0.35)
    R.add(stamp("RENTED", 90, rot=-8), 700, 590, w(k, "rented") - 0.05, enter="stamp", dur_in=0.2,
          t1=w(k, "replaced") - 0.05, exit=("slide", "right", 1100), dur_out=0.35)
    t_v = min(w(k, "vision") - 0.1, w(k, "replaced") + 0.35)
    R.add(cut("telescope", height=460), 300, 960, t_v - 0.1, enter="pop", dur_in=0.25, rot=-5)
    R.add(text("YOUR\nVISION", 130, INK, spacing=0), 720, 900, t_v, enter="stamp", dur_in=0.22)
    R.add(label("STAYS YOURS", 40, WHITE, ACCENT), 720, 1110, w(k, "stays") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 5 THE TURN: Flayel keeps the vision: what, who, why (real vision bucket)
    k = 5
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=600, height=380)
    R.add(ui("brain_vision", 940), 540, 760, t2 - 0.3, enter="drop", dur_in=0.25, sfx="paper", rot=-1)
    for i, (n, cue) in enumerate([("WHAT", "building"), ("WHO", "who"), ("WHY", "why")]):
        R.add(chip(n, 54, WHITE, ACCENT, kind="bold", outline=ACCENT), 220 + i * 320, 1140,
              max(t2, w(k, cue) - 0.05), enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 820))

    # 6 today's best model starts exactly where you are
    k = 6
    R.beat(k)
    R.add(box(640, 170, "TODAY'S BEST MODEL", 70, kind="display", bg=INK, fg=WHITE, outline=INK), 540, 470,
          w(k, "best") - 0.2, enter="drop", dur_in=0.22)
    R.add(kit.arrow(120, -90, color=ACCENT), 540, 640, w(k, "starts") - 0.1, enter="wipe_down", dur_in=0.2)
    R.add(cut("oldmap", width=760), 540, 940, S(k) + 0.05, enter="drop", dur_in=0.25, rot=-2, sfx="paper")
    R.add(label("YOU ARE HERE", 40, WHITE, ACCENT), 600, 930, w(k, "exactly") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 7 the line
    k = 7
    R.beat(k, "accent")
    R.add(text("MODELS CHANGE.", 140, WHITE), 540, 640, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(text("YOUR VISION\nSTAYS.", 140, INK, spacing=0), 540, 900, w(k, "vision") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 780))
    return R.finish(drops=[S(5)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
