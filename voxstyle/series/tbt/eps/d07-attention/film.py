"""TOKEN BY TOKEN, day 7 (UNDER THE HOOD): attention, the idea that started the AI boom (Vaswani et al. 2017)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, text  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

SENT = [["The", "animal", "didn't"], ["cross", "the", "street"], ["because", "it", "was"], ["too", "tired"]]
ROW_Y = [480, 600, 720, 840]


def sentence(R, k, t0, swap=None, sfx=True):
    """Lay the sentence out as chips in rows; returns {word: (x, y)}. swap=(old, new, t) replaces a word on cue."""
    pos = {}
    for r, row in enumerate(SENT):
        widths = [len(x) * 30 + 70 for x in row]
        x = 540 - (sum(widths) + 24 * (len(row) - 1)) / 2
        for i, wd in enumerate(row):
            cx = x + widths[i] / 2
            pos[wd] = (cx, ROW_Y[r])
            if swap and wd == swap[0]:
                R.add(chip(wd, 44), cx, ROW_Y[r], t0, t1=swap[2], exit=("slide", "up", 300), dur_out=0.2, sfx=False)
                R.add(chip(swap[1], 44, WHITE, ACCENT, outline=ACCENT), cx, ROW_Y[r], swap[2] + 0.1,
                      enter=("slide", "down"), dist=300, dur_in=0.2)
            else:
                R.add(chip(wd, 44), cx, ROW_Y[r], t0 + (0.03 * (r * 3 + i) if sfx else 0), enter="pop" if sfx else "cut",
                      dur_in=0.15, sfx=sfx and i == 0 and "pop")
            x += widths[i] + 24
    return pos


def link(a, b, color=None, width=8):
    """Curved-ish connector image from point a to b (screen coords). Returns (img, cx, cy)."""
    color = color or ACCENT
    x0, y0 = min(a[0], b[0]) - 20, min(a[1], b[1]) - 60
    x1, y1 = max(a[0], b[0]) + 20, max(a[1], b[1]) + 20
    im = Image.new("RGBA", (int(x1 - x0), int(y1 - y0)))
    d = ImageDraw.Draw(im)
    pa, pb = (a[0] - x0, a[1] - y0 - 30), (b[0] - x0, b[1] - y0 - 30)
    mid = ((pa[0] + pb[0]) / 2, min(pa[1], pb[1]) - 30)
    pts = []
    for i in range(31):
        t = i / 30
        pts.append(((1 - t) ** 2 * pa[0] + 2 * (1 - t) * t * mid[0] + t * t * pb[0],
                    (1 - t) ** 2 * pa[1] + 2 * (1 - t) * t * mid[1] + t * t * pb[1]))
    d.line(pts, fill=color + (240,), width=width, joint="curve")
    d.ellipse((pb[0] - 12, pb[1] - 12, pb[0] + 12, pb[1] + 12), fill=color + (255,))
    return im, (x0 + x1) / 2, (y0 + y1) / 2


def web(words_pos, hot=("it", "animal")):
    xs = [p[0] for p in words_pos.values()]
    ys = [p[1] for p in words_pos.values()]
    x0, y0 = min(xs) - 40, min(ys) - 40
    im = Image.new("RGBA", (int(max(xs) - x0 + 40), int(max(ys) - y0 + 40)))
    d = ImageDraw.Draw(im)
    items = list(words_pos.items())
    for i, (wa, pa) in enumerate(items):
        for wb, pb in items[i + 1:]:
            strong = {wa, wb} == set(hot)
            d.line((pa[0] - x0, pa[1] - y0, pb[0] - x0, pb[1] - y0), fill=(ACCENT if strong else INK) +
                   (255 if strong else 60,), width=10 if strong else 2)
    return im, x0 + im.width / 2, y0 + im.height / 2


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: 2017, "Attention Is All You Need", the T in GPT
    k = 1
    R.beat(k, "accent")
    R.add(text("2017", 260, WHITE), 540, 520, 0, boil=0.2)
    paper = R.add(panel(760, 300, WHITE, seed=9), 540, 860, w(k, "paper") - 0.1, enter="drop", dur_in=0.25, sfx="paper",
                  rot=-2)
    R.add(L.text_img("Attention Is All\nYou Need", L.font("display", 74), INK + (255,), pad=0, align="center"), 0, -30,
          w(k, "Attention") - 0.05, parent=paper, enter="fade", dur_in=0.2)
    R.add(mono("Vaswani et al. · Google · 2017", 24), 0, 100, w(k, "Attention"), parent=paper, enter="fade", dur_in=0.2,
          sfx=False)
    for i, ch in enumerate("GPT"):
        R.add(chip(ch, 80, WHITE if ch == "T" else INK, INK if ch == "T" else WHITE), 380 + i * 160, 1200,
              w(k, "GPT") - 0.1 + 0.05 * i, enter="pop", dur_in=0.18)
    R.add(L.ring(170, 170, color=WHITE, seed=4), 700, 1200, w(k, "T") - 0.05, enter="sweep", dur_in=0.4, boil=0)
    R.add(label("TRANSFORMER", 36, INK, WHITE), 540, 1060, w(k, "Transformer") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 "...because it was too tired" - it = the animal
    k = 2
    R.beat(k)
    pos = sentence(R, k, w(k, "The") - 0.05)
    R.add(L.ring(150, 110, seed=2), pos["it"][0], pos["it"][1], w(k, "What's") - 0.05, enter="sweep", dur_in=0.35, boil=0)
    img, cx, cy = link(pos["it"], pos["animal"])
    R.add(img, cx, cy, w(k, "animal", 2) - 0.1, enter="fade", dur_in=0.25)
    R.add(text("IT = THE ANIMAL", 90, INK), 540, 1050, w(k, "animal", 2), enter="stamp", dur_in=0.2)
    R.add(stamp("EASY", 70, rot=-8), 540, 1210, w(k, "Easy") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 change one word: too WIDE - now it = the street
    k = 3
    R.beat(k)
    pos = sentence(R, k, S(k), swap=("tired", "wide", w(k, "wide") - 0.15), sfx=False)
    img, cx, cy = link(pos["it"], pos["street"])
    R.add(img, cx, cy, w(k, "street") - 0.1, enter="fade", dur_in=0.25)
    R.add(text("IT = THE STREET", 90, INK), 540, 1030, w(k, "street"), enter="stamp", dur_in=0.2)
    R.add(label("YOU SWITCHED INSTANTLY", 34, WHITE, ACCENT), 540, 1150, w(k, "switched") - 0.05, enter="pop", dur_in=0.2)
    R.add(label("OLDER AI: ???", 34, WHITE, INK), 540, 1250, w(k, "Older") - 0.05, enter="pop", dur_in=0.2, rot=-3)
    R.end(k, (1.0, 1.05, 540, 820))

    # 4 every word looks at every other word and decides what matters
    k = 4
    R.beat(k)
    pos = sentence(R, k, S(k), sfx=False)
    img, cx, cy = web(pos)
    R.add(img, cx, cy, w(k, "every") , enter="wipe", dur_in=0.8, z=-1)
    R.add(cut("spotlight", height=360), 860, 1110, w(k, "Attention") - 0.05, enter=("slide", "right"), dist=500, rot=-10)
    R.add(text("WHICH WORDS\nMATTER?", 84, INK, spacing=0), 360, 1100, w(k, "decide") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 5 query / key / value
    k = 5
    R.beat(k)
    cards = [("QUERY", "\"what am I\nlooking for?\"", "query", 520), ("KEY", "\"here's what\nI've got\"", "key", 800),
             ("VALUE", "\"my meaning\"", "value", 1080)]
    for name, sub, cue, y in cards:
        R.add(box(360, 200, name, 64, kind="display", bg=ACCENT if name == "VALUE" else WHITE,
                  fg=WHITE if name == "VALUE" else INK, outline=ACCENT if name == "VALUE" else INK), 260, y,
              w(k, cue) - 0.1, enter=("slide", "left"), dist=500, dur_in=0.22)
        R.add(L.text_img(sub, L.font("type", 40), INK + (255,), pad=4), 720, y, w(k, cue) + 0.1, enter="fade",
              dur_in=0.2, sfx=False)
    R.add(stamp("MATCH!", 70, rot=-8), 760, 950, w(k, "matches") - 0.05, enter="stamp", dur_in=0.2)
    R.add(kit.arrow(60, 0, head=22), 520, 1080, w(k, "flows") - 0.1, enter="wipe", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 it asks -> tired points to animal -> animal's meaning flows into it
    k = 6
    R.beat(k)
    R.add(chip("it", 70, WHITE, ACCENT, outline=ACCENT), 220, 640, S(k) + 0.03, enter="pop", dur_in=0.18)
    R.add(label("QUERY", 30, WHITE, INK), 220, 520, w(k, "asks") - 0.05, enter="pop", dur_in=0.18)
    R.add(chip("tired", 64), 540, 640, w(k, "tired") - 0.1, enter="pop", dur_in=0.18)
    R.add(kit.arrow(40, 0, head=18, width=7), 380, 640, w(k, "tired"), enter="wipe", dur_in=0.15)
    R.add(chip("animal", 64), 860, 640, w(k, "animal") - 0.1, enter="pop", dur_in=0.18)
    R.add(kit.arrow(40, 0, head=18, width=7), 700, 640, w(k, "points"), enter="wipe", dur_in=0.15)
    R.add(chip("animal-ness", 50, WHITE, INK), 540, 900, w(k, "meaning") - 0.05, enter=("slide", "right"), dist=320,
          dur_in=0.3)
    R.add(kit.arrow(180, 180), 300, 900, w(k, "flows"), enter="fade", dur_in=0.2)
    R.add(text("\"IT\" NOW MEANS\nTHE ANIMAL", 90, INK, spacing=0), 540, 1170, w(k, "into") - 0.05, enter="stamp",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 7 dozens of heads, every layer, all parallel -> GPUs
    k = 7
    R.beat(k)
    for i in range(12):
        x, y = 200 + (i % 4) * 225, 500 + (i // 4) * 150
        R.add(box(190, 110, f"HEAD {i + 1}", 26, kind="mono"), x, y, w(k, "heads") - 0.2 + 0.05 * i, enter="pop",
              dur_in=0.15, sfx=i % 4 == 0 and "pop")
    R.add(stamp("x EVERY LAYER", 60, rot=-6), 540, 930, w(k, "every") - 0.05, enter="stamp", dur_in=0.2)
    R.add(label("ALL PARALLEL MATH", 38, WHITE, INK), 540, 1040, w(k, "parallel") - 0.05, enter="pop", dur_in=0.2)
    R.add(cut("gpu", width=340), 540, 1210, w(k, "GPUs") - 0.25, enter=("slide", "up"), dist=500, dur_in=0.3)
    R.end(k, (1.0, 1.05, 540, 840))

    R.teaser(8, "gpu", "WHY THE AI RACE IS A RACE FOR GPUs", prop_h=300, rot=-4)
    return R.finish(drops=[S(2), S(5)])


if __name__ == "__main__":
    print(len(build().layers))
