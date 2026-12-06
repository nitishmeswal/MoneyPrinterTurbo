"""FLAYEL, EXPLAINED 08: the Ship Score. Weights + recency steps from flayel-api app/domain/ship_score.py;
57/100 = Flayel's own score (MCP, 2026-11-28)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

PARTS = [("MEMORY", 20), ("SESSIONS", 15), ("RECENCY", 10), ("EXECUTION", 20), ("PROGRESS", 13), ("TRACTION", 22)]
SHADES = [ACCENT, (16, 74, 160), (95, 155, 240), INK, (70, 80, 98), (226, 161, 58)]
BX, BW = 60, 960        # stacked bar: left edge, width (100 points)


def seg(i):
    pts = PARTS[i][1]
    w = int(BW * pts / 100) - 6
    im = Image.new("RGBA", (w, 120))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 119), radius=14, fill=SHADES[i] + (255,))
    t = L.text_img(str(pts), L.font("display", 64), WHITE + (255,), pad=0)
    im.alpha_composite(t, ((w - t.width) // 2, (120 - t.height) // 2))
    return im


def seg_x(i):
    left = BX + BW * sum(p for _, p in PARTS[:i]) / 100
    return left + BW * PARTS[i][1] / 200


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: how far along, really?
    k = 1
    R.beat(k, "accent")
    R.add(text("HOW FAR ALONG\nIS YOUR PROJECT?", 104, WHITE, spacing=0), 540, 560, 0, depth=0.8, boil=0.2)
    R.add(cut("trophy", height=360), 540, 930, 0.2, enter="pop", dur_in=0.25, rot=-5)
    R.add(stamp("REALLY?", 110, rot=-8, color=WHITE), 560, 1200, w(k, "really") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 THE TURN: bird, then one number 0-100
    k = 2
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=640, height=400)
    R.add(text("SHIP SCORE", 140, INK), 540, 900, max(t2 - 0.3, w(k, "Ship") - 0.1), enter="stamp", dur_in=0.22)
    R.counter(["0", "12", "31", "44", "57"], 540, 1110, max(t2, w(k, "zero") - 0.1), 0.7, size=200, color=INK,
              last_color=ACCENT)
    R.add(label("FLAYEL'S OWN SCORE TODAY", 30, WHITE, INK), 540, 1290, max(t2 + 0.8, w(k, "Score")), enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 900))

    # 3 every point = something you did
    k = 3
    R.beat(k)
    R.add(text("EVERY POINT", 150, INK), 540, 620, S(k) + 0.03, enter="stamp", dur_in=0.22)
    R.add(text("=", 120, ACCENT), 540, 790, w(k, "comes") - 0.05, enter="pop", dur_in=0.2)
    R.add(text("SOMETHING YOU\nACTUALLY DID", 104, INK, spacing=0), 540, 990, w(k, "something") - 0.05, enter="drop",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 4 + 5 the stacked bar fills to 100
    names = {0: ("memory", 4), 1: ("sessions", 4), 2: ("working", 4), 3: ("tasks", 5), 4: ("progress", 5),
             5: ("traction", 5)}
    for k in (4, 5):
        R.beat(k)
        R.add(text("THE FORMULA", 110, INK), 540, 450, S(k) + 0.02, enter="drop" if k == 4 else "cut", dur_in=0.2,
              sfx=k == 4)
        R.add(kit.bars_img(BW, 120, 0), BX + BW / 2, 760, S(k) + 0.02, enter="fade" if k == 4 else "cut", dur_in=0.2,
              boil=0, sfx=False)
        for i, (cue, kk) in names.items():
            if kk < k:                           # already on the bar
                R.add(seg(i), seg_x(i), 760, S(k), boil=0, sfx=False)
                continue
            if kk != k:
                continue
            t = w(k, cue) - 0.35
            R.add(seg(i), seg_x(i), 760, t, enter="pop", dur_in=0.22, boil=0)
            row = (i % 3)
            R.add(label(PARTS[i][0], 34, WHITE, SHADES[i] if i != 5 else INK), 540, 960 + row * 110, t + 0.05,
                  enter=("slide", "left" if row % 2 else "right"), dist=500, dur_in=0.22)
        if k == 5:
            R.add(stamp("= 100", 110, rot=-6), 820, 600, we(k, "traction") + 0.05, enter="stamp", dur_in=0.22)
        R.end(k, (1.0, 1.03, 540, 820))

    # 6 no AI guesses it: a formula, the same in the app and the API
    k = 6
    R.beat(k)
    R.add(stamp("NO AI GUESSING", 96, rot=-6), 540, 460, w(k, "AI") - 0.1, enter="stamp", dur_in=0.22)
    card = R.add(panel(940, 420, WHITE, seed=33, torn=False), 540, 860, w(k, "formula") - 0.3, enter="drop",
                 dur_in=0.22, sfx="paper", rot=-1)
    R.typed("def compute_ship_score(signals):\n    \"\"\"Weights sum to 100.\n\n    memory 20 · sessions 15 · recency 10\n"
            "    execution 20 · progress 13 · traction 22\"\"\"", -440, -170, w(k, "formula") - 0.2, 1.2, size=30,
            parent=card)
    R.add(label("app/domain/ship_score.py", 28, INK, WHITE, kind="mono"), 540, 1130, w(k, "formula"), enter="pop",
          dur_in=0.2)
    R.add(chip("APP = API", 44, WHITE, ACCENT, kind="bold", outline=ACCENT), 540, 1260, w(k, "API") - 0.1,
          enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 7 go quiet for a month: recency drops to zero; ship and it climbs
    k = 7
    R.beat(k)
    R.add(cut("hourglass", height=420), 250, 760, S(k) + 0.03, enter="pop", dur_in=0.25, rot=-5)
    R.add(label("RECENCY POINTS", 34, WHITE, INK), 720, 470, S(k) + 0.1, enter="pop", dur_in=0.2)
    steps = [("WITHIN 7 DAYS", "10"), ("WITHIN 14", "6"), ("WITHIN 30", "3"), ("A MONTH QUIET", "0")]
    for i, (n, v) in enumerate(steps):
        y = 600 + i * 130
        R.add(L.text_img(n, L.font("mono", 34), INK + (255,), pad=0), 660, y, S(k) + 0.3 + 0.25 * i, enter="fade",
              dur_in=0.2, sfx=False)
        R.add(text(v, 90, ACCENT if i < 3 else INK), 950, y, S(k) + 0.35 + 0.25 * i, enter="pop", dur_in=0.2)
    R.add(L.ring(300, 130, seed=8), 950, 990, w(k, "zero") - 0.05, enter="sweep", dur_in=0.35, boil=0)
    R.add(stamp("SHIP = IT CLIMBS", 76, rot=-6), 540, 1230, w(k, "climbs") - 0.15, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 860))

    # 8 you ship your way up
    k = 8
    R.beat(k, "accent")
    R.add(text("YOU CAN'T VIBE", 120, WHITE), 540, 600, S(k) + 0.02, enter="fade", dur_in=0.15)
    R.add(L.scribble_line(620, color=INK, width=14), 540, 600, w(k, "vibe") + 0.25, enter="wipe", dur_in=0.25)
    R.add(text("YOUR WAY UP.", 120, WHITE), 540, 740, w(k, "way") - 0.05, enter="fade", dur_in=0.15)
    R.add(stamp("SHIP IT UP.", 120, rot=-6, color=WHITE), 540, 1000, w(k, "ship") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 800))
    return R.finish(drops=[S(2), S(8)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
