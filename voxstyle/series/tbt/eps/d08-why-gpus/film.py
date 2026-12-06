"""TOKEN BY TOKEN, day 8 (EXPLAINED): why AI runs on gaming chips.
Ryzen 5 7600X = 6 cores; RTX 5070 = 6,144 CUDA cores (NVIDIA spec). Measured 2026-11-27: 8B on CPU 6.5 tok/s, 9B on GPU ~30."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, text  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def matrix(rows=4, cols=4, seed=1, cell=58, accent=False):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (cols * cell + 40, rows * cell + 20))
    d = ImageDraw.Draw(im)
    col = (ACCENT if accent else INK) + (255,)
    d.line((8, 4, 2, 4, 2, im.height - 4, 8, im.height - 4), fill=col, width=5)
    d.line((im.width - 8, 4, im.width - 2, 4, im.width - 2, im.height - 4, im.width - 8, im.height - 4), fill=col, width=5)
    f = L.font("mono", 30)
    for r in range(rows):
        for c in range(cols):
            d.text((22 + c * cell, 14 + r * cell), str(rnd.randint(0, 9)), font=f, fill=col)
    return im


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: the most valuable chips in the AI race were built for video games
    k = 1
    R.beat(k, "accent")
    R.add(text("THE AI RACE RUNS ON", 62, WHITE, kind="bold"), 540, 440, 0, boil=0.2, z=2)
    R.add(text("GAMING CHIPS", 150, WHITE), 540, 570, 0, boil=0.2, z=2)
    R.add(cut("gpu", width=640), 540, 900, 0, rot=-4)
    R.add(cut("gamepad", width=380), 800, 1150, w(k, "video") - 0.2, enter="pop", dur_in=0.25, rot=12)
    R.add(stamp("BUILT FOR GAMES", 56, rot=-7, color=WHITE), 320, 1260, w(k, "games") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 CPU: a few genius workers - 6 cores, one task after another
    k = 2
    R.beat(k)
    R.add(text("CPU", 200, INK), 300, 500, w(k, "CPU") - 0.1, enter="stamp", dur_in=0.2)
    R.add(cut("professor", height=560), 820, 760, w(k, "genius") - 0.2, enter=("slide", "right"), dist=600)
    R.add(label("A FEW GENIUS WORKERS", 32, WHITE, INK), 300, 640, w(k, "genius") - 0.05, enter="pop", dur_in=0.2)
    R.add(cut("cpu", height=200), 150, 860, w(k, "processor") - 0.2, enter="pop", dur_in=0.2)
    R.add(kit.dots(6, 1, cell=50, gap=12, color=ACCENT), 560, 860, w(k, "six") - 0.05, enter="wipe", dur_in=0.3)
    R.add(label("6 CORES · MY RYZEN", 30, WHITE, ACCENT), 560, 940, w(k, "cores"), enter="pop", dur_in=0.2)
    for i in range(4):
        R.add(chip(f"task {i + 1}", 36), 170 + i * 215, 1150, w(k, "one", 2) + 0.25 * i, enter=("slide", "left"),
              dist=200, dur_in=0.2)
        if i < 3:
            R.add(kit.arrow(30, 0, color=INK, head=14, width=5), 280 + i * 215, 1150, w(k, "one", 2) + 0.25 * i + 0.1,
                  enter="wipe", dur_in=0.1)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 GPU: an army - 6,144 cores, all at once
    k = 3
    R.beat(k)
    R.add(text("GPU", 200, ACCENT), 300, 500, w(k, "GPU") - 0.1, enter="stamp", dur_in=0.2)
    R.add(cut("soldiers", width=560), 790, 520, w(k, "army") - 0.2, enter=("slide", "right"), dist=600)
    R.add(label("AN ARMY", 40, WHITE, INK), 300, 640, w(k, "army"), enter="pop", dur_in=0.2)
    R.add(kit.dots(48, 16, cell=14, gap=5, color=INK), 540, 890, w(k, "six") - 0.1, enter="wipe", dur_in=1.0)
    R.add(mono("each square = 8 cores · 768 x 8 = 6,144", 24), 540, 1060, w(k, "cores"), enter="fade", dur_in=0.2,
          sfx=False)
    R.counter(["0", "1,024", "3,072", "5,120", "6,144"], 540, 1170, w(k, "six") - 0.1, 1.2, size=110, color=INK,
              last_color=ACCENT)
    R.add(label("RTX 5070 · ALL AT THE SAME TIME", 30, WHITE, ACCENT), 540, 1265, w(k, "same") - 0.1, enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 4 games colour millions of pixels at once; AI needs the same
    k = 4
    R.beat(k)
    R.add(cut("gamepad", width=460), 300, 560, S(k) + 0.03, enter="pop", dur_in=0.2, rot=-8)
    R.add(text("MILLIONS OF\nPIXELS AT ONCE", 70, INK, spacing=0), 760, 560, w(k, "millions") - 0.1, enter="stamp",
          dur_in=0.2)
    R.add(kit.dots(30, 10, cell=22, gap=6, color=ACCENT), 540, 900, w(k, "pixels") - 0.05, enter="wipe_down", dur_in=0.5)
    R.add(stamp("AI NEEDS THE SAME THING", 50, rot=-5), 540, 1210, w(k, "same") - 0.1, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 5 an LLM is mostly matrix multiplication: millions of tiny sums
    k = 5
    R.beat(k)
    R.add(label("AN LLM IS MOSTLY", 36, WHITE, INK), 540, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(matrix(seed=1), 170, 680, w(k, "grids") - 0.1, enter="pop", dur_in=0.2)
    R.add(text("x", 90, INK, kind="bold"), 345, 680, w(k, "grids"), enter="fade", dur_in=0.1)
    R.add(matrix(seed=2), 520, 680, w(k, "grids") + 0.1, enter="pop", dur_in=0.2)
    R.add(text("=", 90, INK, kind="bold"), 695, 680, w(k, "Matrix") - 0.05, enter="fade", dur_in=0.1)
    R.add(matrix(seed=3, accent=True), 870, 680, w(k, "multiplication") - 0.05, enter="pop", dur_in=0.2)
    R.add(text("MATRIX\nMULTIPLICATION", 96, INK, spacing=0), 540, 950, w(k, "Matrix"), enter="stamp", dur_in=0.2)
    R.add(label("MILLIONS OF TINY SUMS", 34, WHITE, ACCENT), 540, 1130, w(k, "Millions") - 0.05, enter="pop", dur_in=0.2)
    R.add(stamp("PERFECT FOR AN ARMY", 50, rot=-6), 540, 1240, w(k, "Perfect") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 measured on my PC: CPU ~6 tok/s vs GPU ~30 tok/s
    k = 6
    R.beat(k)
    R.add(label("MEASURED ON MY PC", 38, WHITE, INK), 540, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(cut("cpu", height=200), 170, 660, w(k, "CPU") - 0.15, enter="pop", dur_in=0.2)
    R.add(mono("8B model · CPU", 30), 560, 600, w(k, "CPU") - 0.1, enter="fade", dur_in=0.2, sfx=False)
    R.grow_bar(300, 680, 700, 56, 6.5 / 32, w(k, "six") - 0.1, dur=0.4, color=(120, 114, 104))
    R.add(text("6.5 tok/s", 70, INK, kind="bold"), 820, 770, w(k, "six"), enter="fade", dur_in=0.2)
    R.add(cut("gpu", width=260), 170, 980, w(k, "GPU") - 0.15, enter="pop", dur_in=0.2)
    R.add(mono("9B model · GPU", 30), 560, 920, w(k, "GPU") - 0.1, enter="fade", dur_in=0.2, sfx=False)
    R.grow_bar(300, 1000, 700, 56, 30 / 32, w(k, "thirty") - 0.3, dur=0.6)
    R.add(text("~30 tok/s", 90, ACCENT), 760, 1110, w(k, "thirty"), enter="stamp", dur_in=0.2)
    R.add(mono("tokens per second, Ollama, 2026-11-27", 24), 540, 1240, w(k, "thirty") + 0.3, enter="fade", dur_in=0.2,
          sfx=False)
    R.end(k, (1.0, 1.05, 540, 860))

    # 7 companies fight over GPUs, data centers, Nvidia
    k = 7
    R.beat(k, "ink")
    R.add(cut("servers", height=640), 250, 860, w(k, "data") - 0.3, enter=("slide", "left"), dist=600)
    for i, (s, cue) in enumerate([("COMPANIES FIGHT\nOVER GPUs", "fight"), ("DATA CENTERS\nBUILT AROUND THEM", "built"),
                                  ("NVIDIA: ONE OF THE\nMOST VALUABLE\nCOMPANIES ON EARTH", "Nvidia")]):
        R.add(box(520, 150 if i < 2 else 200, s, 36, kind="bold", bg=ACCENT if i == 2 else WHITE,
                  fg=WHITE if i == 2 else INK, outline=ACCENT if i == 2 else INK), 740, 560 + i * 260, w(k, cue) - 0.1,
              enter="pop", dur_in=0.22, rot=(2, -2, 1)[i])
    R.end(k, (1.0, 1.05, 540, 860))

    R.teaser(8, "tape", "THE REAL LIMIT: MEMORY", prop_h=300, rot=-6)
    return R.finish(drops=[S(3), S(7)])


if __name__ == "__main__":
    print(len(build().layers))
