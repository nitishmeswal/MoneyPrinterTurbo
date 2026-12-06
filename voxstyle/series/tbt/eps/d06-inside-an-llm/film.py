"""TOKEN BY TOKEN, day 6 (UNDER THE HOOD): inside an LLM in 60 seconds - a five-station machine, one lit per beat.
Token IDs are real (tiktoken cl100k_base: 'Your text is chopped' -> 7927 1495 374 38525). Output odds ILLUSTRATIVE."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, text  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

PARTS = ["TOKENIZER", "EMBEDDINGS", "ATTENTION", "FEED-FORWARD", "OUTPUT"]
RAIL_X = 165


def rail(R, k, active, t0=None, flash=None):
    """The machine on the left: five stations, the active one in cobalt."""
    t0 = R.S(k) if t0 is None else t0
    for i, name in enumerate(PARTS):
        y = 470 + i * 175
        on = i == active
        R.add(box(260, 120, f"{i + 1}", 60, kind="display", bg=ACCENT if on else WHITE, fg=WHITE if on else INK,
                  outline=ACCENT if on else INK, sub=name, sub_size=20), RAIL_X, y, t0, sfx=False, boil=0.15)
        if i < 4:
            R.add(kit.arrow(26, -90, color=INK, width=6, head=14), RAIL_X, y + 88, t0, sfx=False, boil=0)
    if flash:
        for i, t in enumerate(flash):
            R.add(box(260, 120, f"{i + 1}", 60, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT, sub=PARTS[i],
                      sub_size=20), RAIL_X, 470 + i * 175, t, enter="pop", dur_in=0.12, t1=t + 0.35, exit="fade",
                  dur_out=0.1, sfx="blip", boil=0)


def scatter_space():
    im = Image.new("RGBA", (560, 380))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 559, 379), outline=INK + (255,), width=4)
    pts = {"king": (120, 90), "queen": (200, 130), "pizza": (360, 310), "pasta": (400, 230)}
    for name, (x, y) in pts.items():
        col = ACCENT if name in ("king", "queen") else INK
        d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=col + (255,))
        d.text((x + 18, y - 18), name, font=L.font("mono", 28), fill=INK + (255,))
    return im


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: everything inside an LLM, 60 seconds, five parts
    k = 1
    R.beat(k, "ink")
    R.add(text("INSIDE AN LLM", 140, WHITE), 540, 450, 0, boil=0.2, z=2)
    R.add(cut("engine", width=660), 540, 860, 0, rot=-2)
    for i in range(5):
        R.add(chip(str(i + 1), 64, WHITE, ACCENT, outline=ACCENT), 180 + i * 180, 1170, w(k, "Five") + 0.08 * i,
              enter="pop", dur_in=0.18)
    R.add(label("60 SECONDS", 40, INK, WHITE), 540, 1270, w(k, "sixty") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 ONE: tokenizer - text -> tokens -> ID numbers (real)
    k = 2
    R.beat(k)
    rail(R, k, 0)
    R.add(text("TOKENIZER", 96, INK), 690, 450, w(k, "tokenizer") - 0.1, enter="stamp", dur_in=0.2)
    R.add(chip("Your text is chopped", 38), 690, 600, w(k, "text") - 0.1, enter=("slide", "right"), dist=500)
    toks = [("Your", 7927), ("text", 1495), ("is", 374), ("chopped", 38525)]
    for i, (tk, tid) in enumerate(toks):
        y = 760 + i * 130
        R.add(chip(tk, 40, WHITE, ACCENT, outline=ACCENT), 540, y, w(k, "chopped") + 0.08 * i, enter="pop", dur_in=0.18)
        R.add(kit.arrow(40, 0, color=INK, head=18, width=6), 700, y, w(k, "ID") - 0.1 + 0.05 * i, enter="wipe",
              dur_in=0.12)
        R.add(box(200, 90, str(tid), 40, kind="mono"), 860, y, w(k, "ID") + 0.06 * i, enter="pop", dur_in=0.18)
    R.end(k, (1.0, 1.04, 640, 820))

    # 3 TWO: embeddings - each ID -> 4,096 numbers, a location in meaning space
    k = 3
    R.beat(k)
    rail(R, k, 1)
    R.add(text("EMBEDDINGS", 92, INK), 690, 450, w(k, "embeddings") - 0.1, enter="stamp", dur_in=0.2)
    R.add(box(200, 90, "7927", 40, kind="mono"), 440, 590, S(k) + 0.1, enter="pop", dur_in=0.18)
    R.add(kit.arrow(60, 0, color=INK, head=20, width=6), 590, 590, w(k, "list") - 0.1, enter="wipe", dur_in=0.15)
    strip = R.add(panel(300, 90, WHITE, seed=4, torn=False), 820, 590, w(k, "list"), enter="wipe", dur_in=0.4)
    R.typed("0.12 -0.83 0.05 ...", -135, -20, w(k, "list"), 0.6, size=26, parent=strip)
    R.add(scatter_space(), 690, 870, w(k, "meaning") - 0.1, enter="wipe", dur_in=0.4)
    R.add(label("MEANING SPACE", 30, WHITE, INK), 690, 660 + 30, w(k, "space"), enter="pop", dur_in=0.2, rot=-2)
    R.add(label("IN MY MODEL", 28, WHITE, INK), 690, 1110, w(k, "model") - 0.05, enter="pop", dur_in=0.2)
    R.counter(["0", "512", "2,048", "4,096"], 690, 1210, w(k, "four") - 0.1, 0.7, size=96, color=INK, last_color=ACCENT)
    R.add(mono("numbers per token", 26), 690, 1290, w(k, "per") , enter="fade", dur_in=0.2, sfx=False)
    R.end(k, (1.0, 1.04, 640, 820))

    # 4 THREE: attention - "bank" next to river vs money
    k = 4
    R.beat(k)
    rail(R, k, 2)
    R.add(text("ATTENTION", 96, INK), 690, 450, w(k, "attention") - 0.1, enter="stamp", dur_in=0.2)
    for j, (other, meaning, cue, y) in enumerate([("river", "= shore", "river", 720), ("money", "= finance", "money",
                                                                                         1030)]):
        R.add(chip(other, 44), 470, y, w(k, cue) - 0.15, enter="pop", dur_in=0.18)
        R.add(chip("bank", 44, WHITE, ACCENT, outline=ACCENT), 700, y, w(k, "looks") + 0.2 * j, enter="pop", dur_in=0.18)
        R.add(kit.arrow(90, 180, color=INK, head=22, width=7), 585, y - 70, w(k, cue), enter="fade", dur_in=0.15)
        R.add(label(meaning, 32, WHITE, INK), 900, y, w(k, cue) + 0.25, enter="pop", dur_in=0.2, rot=3)
    R.add(text("≠", 110, ACCENT, kind="sans"), 690, 875, w(k, "not") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.04, 640, 860))

    # 5 FOUR: feed-forward - where knowledge lives; attention + FF = a block; dozens stacked
    k = 5
    R.beat(k)
    rail(R, k, 3)
    R.add(text("FEED-FORWARD", 84, INK), 690, 450, w(k, "feed-forward") - 0.1, enter="stamp", dur_in=0.2)
    R.add(cut("books", height=230), 520, 640, w(k, "knowledge") - 0.2, enter="pop", dur_in=0.2)
    R.add(label("STORED KNOWLEDGE", 30, WHITE, INK), 820, 640, w(k, "knowledge"), enter="pop", dur_in=0.2)
    blk = R.add(box(420, 170, "BLOCK", 50, kind="display", sub="attention + feed-forward", sub_size=22), 690, 880,
                w(k, "block") - 0.1, enter="drop", dur_in=0.2)
    for i in range(6):
        R.add(box(420, 60, "", 20), 690 + 10 * (i + 1), 980 + 36 * i, w(k, "stack") + 0.07 * i, enter="drop",
              dur_in=0.15, z=-1, sfx=i == 0 and "paper")
    R.add(stamp("x DOZENS", 64, rot=-7), 760, 1250, w(k, "dozens") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.04, 640, 860))

    # 6 FIVE: output - score every token in the vocabulary, pick one
    k = 6
    R.beat(k)
    rail(R, k, 4)
    R.add(text("OUTPUT", 110, INK), 690, 450, w(k, "output") - 0.1, enter="stamp", dur_in=0.2)
    odds = [("on", 0.62), ("down", 0.21), ("still", 0.06), ("pizza", 0.001)]
    for i, (tk, p) in enumerate(odds):
        y = 640 + i * 120
        R.add(chip(tk, 38), 440, y, w(k, "scores") + 0.1 * i, enter="pop", dur_in=0.15)
        R.grow_bar(540, y, 460, 38, max(p, 0.01), w(k, "scores") + 0.1 * i + 0.1, dur=0.4)
    R.add(mono("ILLUSTRATIVE · vocabulary = 100,000+ tokens", 22), 690, 1130, w(k, "vocabulary"), enter="fade",
          dur_in=0.2, sfx=False)
    R.add(stamp("PICKED: \"on\"", 60, rot=-6), 700, 1240, w(k, "picked") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.04, 640, 860))

    # 7 the token is appended and the whole machine runs again: token by token
    k = 7
    R.beat(k)
    rail(R, k, -1, flash=[w(k, "runs") + 0.12 * i for i in range(5)])
    for i, (tk, t) in enumerate([("the", S(k)), ("cat", S(k)), ("sat", S(k)), ("on", w(k, "added") - 0.05)]):
        R.add(chip(tk, 44, WHITE if i == 3 else INK, ACCENT if i == 3 else WHITE, outline=ACCENT if i == 3 else None),
              420 + i * 160, 520, t, enter="pop" if i == 3 else "cut", dur_in=0.2, sfx=i == 3 and "pop")
    R.add(text("AND AGAIN.", 110, INK), 690, 820, w(k, "again") - 0.05, enter="stamp", dur_in=0.2)
    R.add(text("TOKEN BY TOKEN", 96, ACCENT), 690, 1030, w(k, "Token") - 0.05, enter="stamp", dur_in=0.22)
    R.add(label("LITERALLY HOW IT WRITES", 30, WHITE, INK), 690, 1200, w(k, "literally") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 640, 860))

    R.teaser(8, "spotlight", "ATTENTION: THE IDEA BEHIND THE BOOM", prop_h=400, rot=0)
    return R.finish(drops=[S(2), S(7)])


if __name__ == "__main__":
    print(len(build().layers))
