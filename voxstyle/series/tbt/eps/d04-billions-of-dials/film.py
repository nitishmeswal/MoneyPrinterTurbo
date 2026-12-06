"""TOKEN BY TOKEN, day 4 (UNDER THE HOOD): an AI is just a file of numbers (9.2B parameters, measured)."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, text  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def scatter(cols=30, rows=14, lit=34, seed=3, cell=22, gap=6):
    """A grid of dials (squares) with a few lit up all over: knowledge smeared, not stored in one place."""
    rnd = random.Random(seed)
    on = set(rnd.sample(range(cols * rows), lit))
    w, h = cols * (cell + gap) + gap, rows * (cell + gap) + gap
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    for i in range(cols * rows):
        r, c = divmod(i, cols)
        x, y = gap + c * (cell + gap), gap + r * (cell + gap)
        d.rounded_rectangle((x, y, x + cell, y + cell), radius=4, fill=(ACCENT if i in on else (205, 198, 184)) + (255,))
    return im


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: one file, 9.2 billion numbers
    k = 1
    R.beat(k, "ink")
    R.add(text("THE AI ON MY PC IS", 76, WHITE, kind="bold"), 540, 440, 0, boil=0.2)
    R.add(text("ONE FILE.", 200, WHITE), 540, 590, 0, boil=0.2)
    R.add(cut("usb", height=300), 830, 820, 0, rot=12)
    f = R.add(box(560, 150, "model.gguf", 54, kind="mono"), 380, 820, 0, rot=-2)
    nums = R.add(panel(900, 210, WHITE, seed=5), 540, 1080, w(k, "Inside") - 0.1, enter="drop", dur_in=0.2, sfx="paper")
    R.typed("0.0213 -1.442 0.871 0.005 -0.31\n2.118 -0.067 0.4402 -1.03 0.92\n...", -410, -80, w(k, "Inside"),
            we(k, "numbers") - w(k, "Inside"), size=36, parent=nums)
    R.counter(["9", "9.2", "9.2 MILLION", "9.2 BILLION"], 540, 1260, w(k, "nine") - 0.1, 0.9, size=88, color=WHITE,
              last_color=WHITE)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 parameters = weights = dials
    k = 2
    R.beat(k)
    for i, (name, cue) in enumerate([("PARAMETERS", "parameters"), ("= WEIGHTS", "weights"), ("= DIALS", "dials")]):
        R.add(text(name, 120, ACCENT if i == 2 else INK), 540, 480 + i * 140, w(k, cue) - 0.08, enter="stamp", dur_in=0.2)
    for i in range(3):
        R.add(cut("knob", height=260), 230 + i * 310, 1080, w(k, "dials") + 0.1 * i, enter="pop", dur_in=0.25,
              rot=(-30, 10, 50)[i])
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 tokens in -> layer after layer of dials -> next-token guess
    k = 3
    R.beat(k)
    for i, tk in enumerate(["the", "cat", "sat"]):
        R.add(chip(tk, 44), 330 + i * 190, 440, w(k, "tokens") + 0.06 * i, enter=("slide", "down"), dist=300)
    for i in range(5):
        y = 580 + i * 110
        cue = ("layer", 1) if i < 2 else ("layer", 2)
        R.add(box(720, 84, f"LAYER {i + 1}  " + "o " * 8, 34, kind="mono"), 540, y, w(k, *cue) - 0.2 + 0.12 * i,
              enter=("slide", "right" if i % 2 else "left"), dist=700, dur_in=0.22)
    R.add(label("x  +  x  +  x", 30, WHITE, INK), 920, 760, w(k, "multiplied"), enter="pop", dur_in=0.2, rot=6)
    R.add(kit.arrow(70, -90, color=INK), 540, 1130, w(k, "out"), enter="wipe_down", dur_in=0.15)
    R.add(chip("next token: \"on\"", 46, WHITE, ACCENT, outline=ACCENT), 540, 1235, w(k, "next-token") - 0.05,
          enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 4 training: wrong guess -> every dial nudged a tiny bit
    k = 4
    R.beat(k)
    R.add(text("TRAINING =", 90, INK), 540, 450, S(k) + 0.02, enter="fade", dur_in=0.15)
    R.add(text("TUNING DIALS", 120, ACCENT), 540, 570, w(k, "tuning") - 0.05, enter="stamp", dur_in=0.2)
    knob = kit.cut("knob", height=430)
    frames = {}

    def turn(n):
        if n not in frames:
            frames[n] = knob.rotate(-n * 1.2, resample=Image.BICUBIC, expand=False)
        return frames[n]
    R.f.add(kit.Layer(None, 540, 920, t0=w(k, "nudged") - 0.2, enter="type", frames=turn, n_frames=24,
                      dur_in=0.9, boil=0, sfx=False))
    R.add(knob, 540, 920, S(k) + 0.1, enter="pop", dur_in=0.25, t1=w(k, "nudged") - 0.2, exit="fade", dur_out=0.01)
    R.add(stamp("WRONG", 70, rot=-10, color=INK), 250, 760, w(k, "wrong") - 0.05, enter="stamp", dur_in=0.2)
    R.add(label("-0.0213  ->  -0.0209", 36, WHITE, INK, kind="mono"), 540, 1210, w(k, "tiny") - 0.05, enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 5 no single dial means Paris: knowledge is smeared, like an orchestra
    k = 5
    R.beat(k)
    R.add(chip("PARIS", 56), 300, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(chip("grammar", 56), 760, 450, w(k, "grammar") - 0.05, enter="pop", dur_in=0.2)
    R.add(stamp("NOT ONE DIAL", 54, rot=-6), 540, 560, w(k, "single") - 0.05, enter="stamp", dur_in=0.2)
    R.add(scatter(), 540, 830, w(k, "smeared") - 0.1, enter="wipe", dur_in=0.5)
    R.add(cut("violin", height=400), 870, 1100, w(k, "orchestra") - 0.4, enter=("slide", "right"), dist=500, rot=18)
    R.add(label("LIKE A SONG ACROSS\nAN ORCHESTRA", 32, WHITE, INK), 340, 1160, w(k, "song"), enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 6 size: 9B on a gaming PC vs DeepSeek V3's 671B
    k = 6
    R.beat(k)
    R.add(text("MORE DIALS = MORE ROOM", 56, INK, kind="bold"), 540, 450, S(k) + 0.02, enter="fade", dur_in=0.2)
    R.add(cut("gpu", width=300), 200, 660, w(k, "Nine") - 0.1, enter="pop", dur_in=0.22)
    R.add(label("9B · MY GAMING PC", 30, WHITE, INK), 640, 600, w(k, "Nine"), enter="pop", dur_in=0.2)
    R.grow_bar(380, 690, 620, 50, 9 / 671 + 0.01, w(k, "Nine") + 0.1, dur=0.4)
    R.add(cut("servers", height=380), 200, 1030, w(k, "DeepSeek") - 0.1, enter="pop", dur_in=0.22)
    R.add(label("671B · DEEPSEEK V3", 30, WHITE, ACCENT), 640, 950, w(k, "DeepSeek"), enter="pop", dur_in=0.2)
    R.grow_bar(380, 1040, 620, 50, 1.0, w(k, "six") - 0.1, dur=1.2)
    R.add(mono("bar lengths to scale", 24), 690, 1150, w(k, "seventy-one"), enter="fade", dur_in=0.2, sfx=False)
    R.end(k, (1.0, 1.05, 540, 860))

    # 7 7B = 7 billion dials
    k = 7
    R.beat(k, "accent")
    R.add(text("7B", 420, WHITE), 540, 760, w(k, "7B") - 0.1, enter="stamp", dur_in=0.25)
    R.add(L.ring(250, 330, color=WHITE, seed=3), 650, 770, w(k, "B") - 0.05, enter="sweep", dur_in=0.4, boil=0)
    R.add(label("B = BILLION DIALS", 52, INK, WHITE), 540, 1150, w(k, "billion") - 0.05, enter=("slide", "up"), dist=300)
    R.end(k, (1.0, 1.06, 540, 820))

    R.teaser(8, "goldfish", "WHY YOUR AI FORGETS YOU")
    return R.finish(drops=[S(2), S(7)])


if __name__ == "__main__":
    print(len(build().layers))
