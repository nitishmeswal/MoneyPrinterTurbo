"""TOKEN BY TOKEN, day 20 (EXPLAINED, finale): what comes after LLMs? World models / JEPA (LeCun 2022 position
paper; Meta I-JEPA 2023, V-JEPA 2024, V-JEPA 2 2025). The open question is stated as open. Then the 20-day recap."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, text  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

RECAP = ["tokens", "weights", "attention", "GPUs", "quantization", "sampling", "abliteration", "reasoning",
         "distillation", "experts", "agents"]


def film_strip(n=4, w=200, h=140):
    im = Image.new("RGBA", (n * (w + 16) + 16, h + 60))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), fill=INK + (255,))
    for i in range(n):
        x = 16 + i * (w + 16)
        d.rectangle((x, 30, x + w, 30 + h), fill=(236, 230, 218, 255))
        by = 50 + int(i * (h - 50) / (n - 1))                  # a ball falling across the frames
        d.ellipse((x + w / 2 - 18, by - 18, x + w / 2 + 18, by + 18), fill=ACCENT + (255,))
        for j in range(0, im.height, 22):
            d.rectangle((x - 12, j + 6, x - 4, j + 14), fill=(236, 230, 218, 255))
    return im


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: a baby learns things fall without words; an LLM read everything, never saw anything fall
    k = 1
    R.beat(k, "accent")
    R.add(cut("baby", height=520), 300, 760, 0, rot=-3)
    R.add(cut("apple", height=170), 760, 420, 0.3, drift=(0, 170), enter="cut", t1=2.4, exit="fade", dur_out=0.3)
    R.add(text("KNOWS THINGS\nFALL", 90, WHITE, spacing=0), 760, 760, w(k, "fall") - 0.1, enter="stamp", dur_in=0.2)
    R.add(mono("without reading a single word", 26, WHITE), 760, 900, w(k, "without"), enter="fade", dur_in=0.2,
          sfx=False)
    R.add(cut("books", height=300), 220, 1180, w(k, "LLM") - 0.1, enter="pop", dur_in=0.2)
    R.add(label("LLM: READ ALMOST EVERYTHING", 30, INK, WHITE), 650, 1120, w(k, "read") - 0.05, enter="pop", dur_in=0.2)
    R.add(label("NEVER SEEN ANYTHING FALL", 30, WHITE, INK), 650, 1230, w(k, "never") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 820))

    # 2 Yann LeCun's critique: next-word prediction might not be enough
    k = 2
    R.beat(k)
    R.add(label("THE BIG CRITIQUE", 36, WHITE, ACCENT), 540, 450, w(k, "critique") - 0.1, enter="pop", dur_in=0.2)
    R.add(text("YANN LECUN", 140, INK), 540, 580, w(k, "Yann") - 0.1, enter="stamp", dur_in=0.2)
    q = R.add(panel(860, 300, WHITE, seed=11), 540, 900, w(k, "predicting") - 0.1, enter="drop", dur_in=0.2, sfx="paper",
              rot=-1)
    R.typed("Predicting the next word\nmight not be enough for\nreal intelligence.", -380, -100, w(k, "predicting"),
            we(k, "intelligence") - w(k, "predicting"), size=44, kind="type", parent=q)
    R.add(mono("(his argument, paraphrased)", 24), 540, 1100, w(k, "intelligence"), enter="fade", dur_in=0.2, sfx=False)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 JEPA: predict the meaning of what happens next, not every word or pixel
    k = 3
    R.beat(k)
    R.add(text("JEPA", 220, ACCENT), 540, 500, w(k, "Jepa") - 0.1, enter="stamp", dur_in=0.22)
    R.add(mono("joint embedding predictive architecture", 26), 540, 640, w(k, "Jepa") + 0.2, enter="fade", dur_in=0.2,
          sfx=False)
    R.add(box(440, 220, "PREDICT EVERY\nWORD / PIXEL", 44, kind="display", sub="today's LLMs", sub_size=26), 280, 900,
          w(k, "every") - 0.1, enter="pop", dur_in=0.2)
    R.add(L.scribble_line(380, width=12, seed=2), 280, 880, w(k, "meaning") - 0.3, enter="wipe", dur_in=0.2, boil=0)
    R.add(box(440, 220, "PREDICT THE\nMEANING", 50, kind="display", sub="of what happens next", sub_size=26, bg=ACCENT,
              fg=WHITE, outline=ACCENT), 800, 900, w(k, "meaning") - 0.1, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 4 Meta's V-JEPA learns from video: intuition for how the world moves. a world model.
    k = 4
    R.beat(k)
    R.add(label("META · V-JEPA (2024) · V-JEPA 2 (2025)", 30, WHITE, INK), 540, 450, w(k, "V-Jepa") - 0.1, enter="pop",
          dur_in=0.2)
    R.add(film_strip(), 540, 660, w(k, "video") - 0.2, enter="wipe", dur_in=0.5)
    R.add(label("LEARNS FROM VIDEO", 34, WHITE, ACCENT), 540, 820, w(k, "video"), enter="pop", dur_in=0.2)
    R.add(cut("globe", height=360), 300, 1090, w(k, "world") - 0.2, enter="pop", dur_in=0.2)
    R.add(text("WORLD\nMODEL", 130, INK, spacing=0), 740, 1080, w(k, "world", 2) - 0.1, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 840))

    # 5 who wins? nobody knows yet - that's the frontier
    k = 5
    R.beat(k, "ink")
    R.add(box(400, 200, "WORLD\nMODELS", 64, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 280, 640,
          w(k, "world") - 0.1, enter=("slide", "left"), dist=500, dur_in=0.25)
    R.add(text("VS", 110, WHITE), 540, 640, w(k, "or") - 0.05, enter="stamp", dur_in=0.15)
    R.add(box(400, 200, "BIGGER\nLLMs", 64, kind="display"), 800, 640, w(k, "bigger") - 0.1, enter=("slide", "right"),
          dist=500, dur_in=0.25)
    R.add(text("NOBODY KNOWS YET", 100, WHITE), 540, 920, w(k, "Nobody") - 0.05, enter="stamp", dur_in=0.2)
    R.add(label("THAT'S THE FRONTIER", 40, INK, WHITE), 540, 1080, w(k, "frontier") - 0.1, enter="pop", dur_in=0.2)
    R.add(label("AND NOW YOU CAN FOLLOW IT", 34, WHITE, ACCENT), 540, 1200, w(k, "follow") - 0.1, enter="pop", dur_in=0.2)
    R.end(k, (1.02, 1.07, 540, 860))

    # 6 recap: 20 days ago you were at zero; now you know...
    k = 6
    R.beat(k)
    R.add(text("20 DAYS AGO: ZERO", 96, INK), 540, 450, S(k) + 0.03, enter="stamp", dur_in=0.2)
    for i, word in enumerate(RECAP):
        R.add(chip(word, 40, WHITE if i % 3 == 0 else INK, ACCENT if i % 3 == 0 else WHITE,
                   outline=ACCENT if i % 3 == 0 else None), 290 + (i % 2) * 500, 610 + (i // 2) * 115,
              w(k, word) - 0.08, enter="pop", dur_in=0.15, rot=(-3, 2, -1, 3)[i % 4])
    R.end(k, (1.0, 1.04, 540, 860))

    # 7 you're not at zero anymore - go build something. token by token.
    k = 7
    R.beat(k, "accent")
    R.add(text("YOU'RE NOT\nAT ZERO\nANYMORE", 150, WHITE, spacing=0), 540, 700, S(k) + 0.03, enter="stamp", dur_in=0.22)
    R.add(stamp("GO BUILD SOMETHING", 64, rot=-6, color=WHITE), 540, 1080, w(k, "build") - 0.1, enter="stamp", dur_in=0.2)
    R.add(label("TOKEN BY TOKEN", 44, INK, WHITE), 540, 1230, w(k, "Token") - 0.05, enter=("slide", "up"), dist=300)
    R.end(k, (1.0, 1.06, 540, 820))
    return R.finish(drops=[S(3), S(7)], calm=[(S(5), R.E(5))])


if __name__ == "__main__":
    print(len(build().layers))
