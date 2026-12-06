"""THE VISION 04: don't get averaged. The chat answer is ILLUSTRATIVE (labelled on screen)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def curve(w=940, h=420, edge=True):
    """A drawn bell curve of 'answers': tall middle = likely, far tail = original."""
    im = Image.new("RGBA", (w, h + 40))
    d = ImageDraw.Draw(im)
    pts = [(x, h - (h - 30) * math.exp(-((x - w * 0.45) / (w * 0.15)) ** 2)) for x in range(0, w, 4)]
    d.polygon([(0, h)] + pts + [(w, h)], fill=(222, 214, 198, 255))
    d.line(pts, fill=INK + (255,), width=7)
    d.line((0, h, w, h), fill=INK + (255,), width=5)
    if edge:
        d.ellipse((w * 0.9 - 22, h - 60, w * 0.9 + 22, h - 16), fill=ACCENT + (255,))
    return L.sticker(im, border=0, shadow=(4, 6), blur=6, shadow_alpha=0.2)


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: ask for a startup idea, get the most common one
    k = 1
    R.beat(k, "accent")
    R.add(text("ASK AN AI FOR\nA STARTUP IDEA", 110, WHITE, spacing=0), 540, 500, 0, depth=0.8, boil=0.2)
    card = R.add(panel(880, 260, WHITE, seed=91), 540, 860, 0.2, enter="drop", dur_in=0.22, sfx="paper", rot=-1)
    R.typed("\"An AI-powered to-do app\nfor busy professionals.\"", -390, -60, w(k, "get") - 0.2, 1.0, size=44,
            parent=card)
    R.add(L.text_img("ILLUSTRATIVE", L.font("mono", 24), WHITE + (255,), pad=0), 540, 1030, 0.5, enter="fade",
          dur_in=0.3, sfx=False)
    R.add(stamp("THE MOST COMMON ONE", 66, rot=-6, color=WHITE), 540, 1200, w(k, "common") - 0.05, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 860))

    # 2 models predict the likely answer
    k = 2
    R.beat(k)
    R.add(text("THEY PREDICT\nTHE LIKELY ANSWER", 96, INK, spacing=0), 540, 500, S(k) + 0.03, enter="drop", dur_in=0.22)
    R.add(curve(edge=False), 540, 940, S(k) + 0.2, enter="wipe", dur_in=0.6, boil=0)
    R.add(label("LIKELY", 40, WHITE, INK), 470, 760, w(k, "likely") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 860))

    # 3 likely is the opposite of original
    k = 3
    R.beat(k)
    R.add(curve(), 540, 940, S(k), boil=0, sfx=False)
    R.add(label("LIKELY", 40, WHITE, INK), 470, 760, S(k), boil=0, sfx=False)
    R.add(label("ORIGINAL", 40, WHITE, ACCENT), 850, 1020, w(k, "original") - 0.1, enter="pop", dur_in=0.2)
    R.add(text("LIKELY ≠ ORIGINAL".replace("≠", "IS NOT"), 90, INK), 540, 500, S(k) + 0.05, enter="drop", dur_in=0.22)
    R.end(k, (1.0, 1.04, 700, 900))

    # 4 your edge is the part nobody else would say
    k = 4
    R.beat(k, "ink")
    R.add(text("YOUR EDGE", 170, ACCENT), 540, 640, S(k) + 0.03, enter="stamp", dur_in=0.22)
    R.add(text("THE PART NOBODY\nELSE WOULD SAY", 96, WHITE, spacing=0), 540, 950, w(k, "nobody") - 0.1, enter="fade",
          dur_in=0.25)
    R.end(k, (1.0, 1.05, 540, 800))

    # 5 THE TURN: Flayel holds the edge: project memory + the lens you pick (real personality step)
    k = 5
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=600, height=380)
    R.add(ui("personality", 880, crop=(0.0, 0.0, 1.0, 0.62)), 540, 760, t2 - 0.3, enter="drop", dur_in=0.25,
          sfx="paper", rot=-1)
    R.add(chip("project memory", 44), 300, 1150, max(t2, w(k, "memory") - 0.05), enter="pop", dur_in=0.2)
    R.add(chip("your lens", 44, WHITE, ACCENT, outline=ACCENT), 790, 1150, max(t2 + 0.1, w(k, "lens") - 0.05),
          enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 820))

    # 6 the model works inside your angle, not pulled to the middle
    k = 6
    R.beat(k)
    R.add(curve(), 540, 760, S(k) + 0.03, enter="drop", dur_in=0.22, boil=0)
    R.add(kit.arrow(260, 180, color=INK), 640, 1000, w(k, "pulling") - 0.2, enter="fade", dur_in=0.2)
    R.add(L.scribble_line(300, width=14), 640, 1000, w(k, "middle") - 0.05, enter="wipe", dur_in=0.2)
    R.add(label("YOUR ANGLE", 40, WHITE, ACCENT), 850, 840, w(k, "angle") - 0.1, enter="pop", dur_in=0.2)
    R.add(stamp("NOT THE MIDDLE", 80, rot=-6), 540, 1220, w(k, "middle") + 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 7 use the average machine; don't become average
    k = 7
    R.beat(k, "accent")
    R.add(text("USE THE\nAVERAGE MACHINE.", 120, WHITE, spacing=0), 540, 620, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(text("DON'T BECOME\nAVERAGE.", 130, INK, spacing=0), 540, 960, w(k, "become") - 0.15, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 780))
    return R.finish(drops=[S(5)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
