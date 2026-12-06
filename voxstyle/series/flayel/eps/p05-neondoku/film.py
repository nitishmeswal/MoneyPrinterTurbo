"""In Flayel: NEONDOKU (idea stage, Ship Score 6). The board is a drawn CONCEPT of the founder's sentence."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

NEON = {1: (255, 64, 129), 2: (255, 145, 0), 3: (255, 234, 0), 4: (118, 255, 3), 5: (0, 230, 118),
        6: (0, 229, 255), 7: (41, 121, 255), 8: (170, 0, 255), 9: (255, 255, 255)}
# a valid solved sudoku; ~half the cells shown (illustrative)
SOL = ["534678912", "672195348", "198342567", "859761423", "426853791", "713924856", "961537284", "287419635",
       "345286179"]
SHOW = "x.x.x..x..xx.x.x.xx...x.xx.x.x.x..x.x.x..x.xx.x...x.x..xx.x.x..x.x...xx.x.x..x.x"


def board(cell=96, shown=SHOW, lit=True, crossed=()):
    n = 9
    W = cell * n + 24
    im = Image.new("RGBA", (W, W), (10, 12, 22, 255))
    glow = Image.new("RGBA", (W, W))
    d, g = ImageDraw.Draw(im), ImageDraw.Draw(glow)
    for i in range(n + 1):
        wd = 4 if i % 3 == 0 else 1
        col = (70, 80, 120, 255) if i % 3 else (110, 120, 170, 255)
        d.line((12 + i * cell, 12, 12 + i * cell, W - 12), fill=col, width=wd)
        d.line((12, 12 + i * cell, W - 12, 12 + i * cell), fill=col, width=wd)
    f = L.font("display", int(cell * 0.72))
    for r in range(n):
        for c in range(n):
            if shown[(r * 9 + c) % len(shown)] != "x":
                continue
            v = int(SOL[r][c])
            col = NEON[v] if lit else (70, 76, 100)
            x, y = 12 + c * cell + cell / 2, 12 + r * cell + cell / 2
            if (r, c) in crossed:
                col = (60, 64, 84)
            g.text((x, y), str(v), font=f, fill=col + (255,), anchor="mm")
            d.text((x, y), str(v), font=f, fill=col + (255,), anchor="mm")
    if lit:
        im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(9)))
        im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(3)))
    im = Image.alpha_composite(im, Image.new("RGBA", im.size))
    return L.sticker(im, border=8, shadow=(6, 9), blur=8)


def beam(w=880, h=26, color=(255, 255, 255)):
    im = Image.new("RGBA", (w, h + 40))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 20, w, 20 + h), radius=h // 2, fill=color + (255,))
    return Image.alpha_composite(im.filter(ImageFilter.GaussianBlur(10)), im)


def swatch(col, s=92):
    im = Image.new("RGBA", (s, s))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, s - 1, s - 1), radius=18, fill=col + (255,))
    return L.sticker(im, border=5, shadow=(4, 6), blur=5)


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: sudoku, but every number is a neon light
    k = 1
    R.beat(k, "night")
    R.add(text("SUDOKU.", 150, WHITE), 540, 440, 0, depth=0.8, boil=0.2)
    R.add(board(cell=82, lit=False), 540, 965, 0, depth=1.0, t1=w(k, "neon") - 0.05, exit="fade", dur_out=0.15,
          boil=0.2)
    R.add(board(cell=82, lit=True), 540, 965, w(k, "neon") - 0.1, enter="fade", dur_in=0.25, depth=1.0, boil=0.2,
          sfx="ding")
    R.end(k, (1.0, 1.05, 540, 900))

    # 2 THE TURN: Neondoku, an idea in Flayel, Ship Score 6
    k = 2
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=620, height=400)
    R.add(text("NEONDOKU", 170, INK), 540, 900, max(t2 - 0.3, w(k, "Neondoku") - 0.1), enter="stamp", dur_in=0.22)
    R.add(label("AN IDEA IN FLAYEL", 34, WHITE, INK), 540, 1040, max(t2, w(k, "idea") - 0.05), enter="pop", dur_in=0.2)
    R.counter(["0", "3", "6"], 540, 1210, max(t2 + 0.1, w(k, "six") - 0.3), 0.3, size=150, color=INK, last_color=ACCENT)
    R.end(k, (1.0, 1.04, 540, 900))

    # 3 place a number -> a beam crosses it out -> one colour leaves
    k = 3
    R.beat(k, "night")
    cell = 96
    R.add(board(cell), 540, 860, S(k) + 0.03, enter="drop", dur_in=0.2, sfx="paper", boil=0.2,
          t1=w(k, "crosses") + 0.05, exit="fade", dur_out=0.05)
    crossed = {(4, c) for c in range(9)}
    R.add(board(cell, crossed=crossed), 540, 860, w(k, "crosses") + 0.05, enter="cut", boil=0.2, sfx=False)
    row_y = 860 - 4.5 * cell + 4.5 * cell - 0 * cell     # row 4 = the middle row
    R.add(beam(), 540, row_y, w(k, "beam") - 0.05, enter="wipe", dur_in=0.35, boil=0, sfx="whoosh",
          t1=w(k, "crosses") + 0.25, exit="fade", dur_out=0.3)
    R.add(swatch(NEON[4]), 540, row_y, w(k, "colour") - 0.1, enter="pop", dur_in=0.2, t1=w(k, "leaves") - 0.05,
          exit=("slide", "up", 900), dur_out=0.4)
    R.add(label("ONE COLOUR LEAVES THE BOARD", 32, INK, WHITE), 540, 1330, w(k, "leaves") - 0.05, enter="pop",
          dur_in=0.2)
    R.add(label("CONCEPT", 26, WHITE, ACCENT), 900, 420, S(k) + 0.1, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 860))

    # 4 the cleared colours become a sequence: your palette
    k = 4
    R.beat(k, "night")
    R.add(text("SOLVED.", 150, WHITE), 540, 470, S(k) + 0.03, enter="stamp", dur_in=0.22)
    order = [4, 7, 1, 6, 3, 8, 2, 5, 9]
    for i, v in enumerate(order):
        R.add(swatch(NEON[v], 100), 130 + i * 102, 780, w(k, "sequence") - 0.4 + 0.09 * i, enter="pop", dur_in=0.18)
    R.add(text("YOUR PALETTE", 120, WHITE), 540, 1000, w(k, "palette") - 0.1, enter="stamp", dur_in=0.22)
    R.add(label("MADE BY SOLVING", 40, INK, WHITE), 540, 1150, w(k, "solving") - 0.1, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 5 one spoken sentence in Flayel; next: the first playable board
    k = 5
    R.beat(k)
    card = R.add(panel(920, 380, WHITE, seed=61), 540, 640, S(k) + 0.03, enter="drop", dur_in=0.22, sfx="paper", rot=-1)
    R.add(L.text_img("IN THE FOUNDER'S WORDS", L.font("mono", 28), ACCENT + (255,), pad=0), -200, -140, S(k) + 0.1,
          parent=card, boil=0, sfx=False)
    R.typed("\"Neon colour sudoku... a beam of\nlight through the number... a nice\ncolour sequence and colour\ncombination\"",
            -420, -95, S(k) + 0.2, w(k, "Next") - S(k) - 0.3, size=36, parent=card)
    R.add(label("NEXT STEP IN FLAYEL", 34, WHITE, INK), 540, 960, w(k, "Next") - 0.05, enter="pop", dur_in=0.2)
    R.add(stamp("FIRST PLAYABLE BOARD", 72, rot=-6), 540, 1120, w(k, "playable") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))
    return R.finish(drops=[S(2)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
