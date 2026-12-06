"""PAIN POINT 04: context rot (Chroma, July 2025, 18 models). The chart is a drawn SHAPE of the finding (labelled
ILLUSTRATIVE), not Chroma's data. The context block snippet is Flayel's real cursor-format output."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

MD = "# Project context (Flayel)\n- **Project**: Flayel\n- **Ship Score**: 59/100\n- **Stage / Status**: beta"


def chart(w=900, h=460):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    d.line((60, 20, 60, h - 60), fill=INK + (255,), width=5)
    d.line((60, h - 60, w - 20, h - 60), fill=INK + (255,), width=5)
    pts = [(60 + x, 60 + (h - 160) * (x / (w - 100)) ** 1.6 + (12 if (x // 60) % 2 else -8) * (x / (w - 100)))
           for x in range(0, w - 90, 20)]
    d.line(pts, fill=ACCENT + (255,), width=9, joint="curve")
    f = L.font("mono", 26)
    d.text((70, h - 50), "short chat", font=f, fill=INK + (255,))
    d.text((w - 220, h - 50), "long chat", font=f, fill=INK + (255,))
    d.text((70, 10), "reliability", font=f, fill=INK + (255,))
    return L.sticker(im, border=0, shadow=(4, 6), blur=6, shadow_alpha=0.15)


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    k = 1
    R.beat(k, "accent")
    R.add(text("LONGER CHAT", 130, WHITE), 540, 470, 0, depth=0.8, boil=0.2)
    R.add(text("=", 120, INK), 540, 640, w(k, "worse") - 0.4, enter="pop", dur_in=0.2)
    R.add(text("WORSE AI?", 150, WHITE), 540, 820, w(k, "worse") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))

    k = 2
    R.beat(k)
    R.add(stamp("CONTEXT ROT", 100, rot=-6), 540, 520, w(k, "rot") - 0.1, enter="stamp", dur_in=0.22)
    R.counter(["1", "6", "12", "18"], 540, 820, w(k, "eighteen") - 0.3, 0.4, size=200, color=INK, last_color=ACCENT)
    R.add(label("TOP MODELS TESTED", 40, WHITE, INK), 540, 980, w(k, "models") - 0.05, enter="pop", dur_in=0.2)
    R.source(S(k) + 0.3, y=1120)
    R.end(k, (1.0, 1.05, 540, 760))

    k = 3
    R.beat(k)
    R.add(text("AS THE INPUT GREW", 100, INK), 540, 460, S(k) + 0.03, enter="drop", dur_in=0.22)
    R.add(chart(), 540, 820, S(k) + 0.1, enter="wipe", dur_in=1.2, boil=0)
    R.add(label("LESS RELIABLE", 40, WHITE, ACCENT), 760, 1130, w(k, "reliable") - 0.1, enter="pop", dur_in=0.2)
    R.add(L.text_img("ILLUSTRATIVE SHAPE OF THE FINDING", L.font("mono", 24), INK + (255,), pad=0), 540, 1240,
          S(k) + 0.4, enter="fade", dur_in=0.3, sfx=False)
    R.end(k, (1.0, 1.04, 540, 800))

    k = 4
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=560, height=360)
    big = R.add(panel(800, 520, WHITE, seed=111), 540, 900, t2 - 0.3, enter="drop", dur_in=0.22, sfx="paper", rot=1)
    R.add(L.text_img("ONE GIANT CHAT DUMP\n" + "...\n" * 6, L.font("mono", 34), INK + (255,), pad=0, spacing=6), 0, 0,
          t2 - 0.2, parent=big, boil=0, sfx=False)
    R.add(L.scribble_line(820, width=18), 540, 900, max(t2 + 0.1, w(k, "isn't") - 0.05), enter="wipe", dur_in=0.25)
    R.add(stamp("NOT THE FIX", 96, rot=-6), 540, 1240, max(t2 + 0.3, w(k, "fix") - 0.1), enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.04, 540, 860))

    k = 5
    R.beat(k)
    card = R.add(panel(900, 240, WHITE, seed=113, torn=False), 540, 560, S(k) + 0.03, enter="drop", dur_in=0.22,
                 sfx="paper", rot=-1)
    R.add(L.text_img(MD, L.font("mono", 30), INK + (255,), pad=0, spacing=8), 0, 0, S(k) + 0.1, parent=card, boil=0,
          sfx=False)
    R.add(label("A SHORT, ORGANIZED CONTEXT BLOCK", 32, WHITE, INK), 540, 760, w(k, "short") - 0.1, enter="pop",
          dur_in=0.2)
    for i, (n, cue) in enumerate([("VISION", "Vision"), ("STACK", "stack"), ("DECISIONS", "decisions"),
                                  ("PROGRESS", "progress")]):
        R.add(chip(n, 42, WHITE, ACCENT, kind="bold", outline=ACCENT), 270 + (i % 2) * 540, 920 + (i // 2) * 140,
              w(k, cue) - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 800))

    k = 6
    R.beat(k, "accent")
    R.add(text("SMALL AND SHARP", 130, WHITE), 540, 600, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(text("BEATS LONG\nAND LOST.", 130, INK, spacing=0), 540, 860, w(k, "beats") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))
    return R.finish(drops=[S(4)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
