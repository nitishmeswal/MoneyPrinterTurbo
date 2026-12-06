"""TOKEN BY TOKEN, day 14 (EXPLAINED): what "uncensored" AI really means - the refusal direction and abliteration.
Arditi et al. 2024; Heretic; our model 'DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic' (Q4_K_M). Our test results:
voxstyle director 0/4 attempts rendered; an asked-for profane line came out clean (2026-11-27)."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, terminal, text  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def activation_space(arrow=True):
    rnd = random.Random(4)
    im = Image.new("RGBA", (820, 520))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 819, 519), outline=INK + (255,), width=4)
    for _ in range(140):
        x, y = rnd.uniform(30, 790), rnd.uniform(30, 490)
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(150, 142, 130, 255))
    d.text((16, 10), "inside the model", font=L.font("mono", 24), fill=INK + (255,))
    return im


def big_arrow():
    return L.arrow(520, color=ACCENT, width=26, head=70).rotate(25, resample=Image.BICUBIC, expand=True)


def build():
    R = Reel(__file__)
    w, we, S, E = R.w, R.we, R.S, R.E

    # 1 HOOK: "uncensored" - I downloaded one. what's going on inside?
    k = 1
    R.beat(k, "ink")
    R.add(text("\"UNCENSORED\" AI", 120, WHITE), 540, 450, 0, boil=0.2)
    R.add(box(900, 140, "...Qwen3.5-9B-UNCENSORED-heretic.gguf", 34, kind="mono"), 540, 700, 0, rot=-2)
    R.add(stamp("I DOWNLOADED ONE", 60, rot=-6, color=WHITE), 540, 900, w(k, "downloaded") - 0.05, enter="stamp",
          dur_in=0.2)
    R.add(cut("padlock", height=300), 540, 1140, w(k, "inside") - 0.3, enter="pop", dur_in=0.25, rot=-8)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 normal models learn to refuse - refusal is learned
    k = 2
    R.beat(k)
    u = R.add(panel(560, 120, (226, 232, 252), seed=3), 640, 520, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(L.text_img("you: [some request]", L.font("mono", 32), INK + (255,), pad=0), 0, 0, S(k) + 0.05, parent=u,
          sfx=False)
    a = R.add(panel(620, 140, WHITE, seed=4), 440, 720, w(k, "refuse") - 0.1, enter="pop", dur_in=0.2)
    R.add(L.text_img("ai: \"Sorry, I can't\nhelp with that.\"", L.font("type", 34), INK + (255,), pad=0), 0, 0,
          w(k, "refuse"), parent=a, sfx=False)
    R.add(text("REFUSAL =", 110, INK), 540, 980, w(k, "refusal") - 0.05, enter="stamp", dur_in=0.2)
    R.add(text("LEARNED", 150, ACCENT), 540, 1140, w(k, "learned") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 840))

    # 3 2024: refusing is mostly ONE direction in the model's internal signals. one arrow.
    k = 3
    R.beat(k)
    pp = R.add(panel(760, 150, WHITE, seed=6), 540, 470, S(k) + 0.03, enter="drop", dur_in=0.2, sfx="paper")
    R.add(L.text_img("\"Refusal in Language Models Is\nMediated by a Single Direction\"", L.font("type", 30),
                     INK + (255,), pad=0, align="center"), 0, -10, S(k) + 0.08, parent=pp, sfx=False)
    R.add(mono("Arditi et al., 2024", 22), 540, 575, S(k) + 0.2, enter="fade", dur_in=0.2, sfx=False)
    R.add(activation_space(), 540, 890, w(k, "signals") - 0.6, enter="wipe", dur_in=0.4)
    R.add(big_arrow(), 540, 900, w(k, "direction") - 0.05, enter="wipe", dur_in=0.35)
    R.add(label("REFUSAL", 40, WHITE, ACCENT), 760, 760, w(k, "direction") + 0.2, enter="pop", dur_in=0.2)
    R.add(stamp("ONE ARROW", 76, rot=-7), 540, 1230, w(k, "One") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 4 abliteration: find the arrow, edit the weights so it can't point that way. no retraining.
    k = 4
    R.beat(k)
    R.add(text("ABLITERATION", 128, ACCENT), 540, 470, w(k, "Abliteration") - 0.1, enter="stamp", dur_in=0.2)
    R.add(activation_space(), 540, 860, S(k), sfx=False)
    arr = big_arrow()
    R.add(arr, 540, 870, S(k) + 0.05, enter="cut", sfx=False, ghost_img=L.ghost(arr), t1=w(k, "point") - 0.1,
          exit="ghost", dur_out=0.6)
    R.add(cut("scissors", width=360), 760, 760, w(k, "edits") - 0.15, enter=("slide", "right"), dist=500, rot=-30)
    R.add(label("WEIGHTS EDITED", 34, WHITE, INK), 320, 1150, w(k, "edits") + 0.1, enter="pop", dur_in=0.2)
    R.add(stamp("NO RETRAINING", 56, rot=-6), 700, 1240, w(k, "retraining") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 840))

    # 5 tools like Heretic do it automatically - my model has "heretic" in its name
    k = 5
    R.beat(k)
    R.add(text("HERETIC", 170, INK), 540, 500, w(k, "Heretic") - 0.1, enter="stamp", dur_in=0.2)
    R.add(label("DOES IT AUTOMATICALLY", 36, WHITE, INK), 540, 650, w(k, "automatically") - 0.05, enter="pop", dur_in=0.2)
    term = R.add(terminal(960, 230, "the model I ran"), 540, 920, w(k, "ran") - 0.2, enter="drop", dur_in=0.2)
    R.typed("DeepSeek-V4-Pro-Qwen3.5-9B-\nUNCENSORED-heretic", -450, -40, w(k, "ran"), 0.9, size=36, color=WHITE,
            parent=term)
    R.add(L.ring(210, 70, seed=8), 410, 935, w(k, "heretic", 2) - 0.05, enter="sweep", dur_in=0.4, boil=0)
    R.add(stamp("LITERALLY", 60, rot=-6), 760, 1170, w(k, "literally") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 6 what people miss: removes refusals, not limits; nothing new, not smarter, can be a bit worse
    k = 6
    R.beat(k)
    R.add(label("WHAT PEOPLE MISS", 36, WHITE, ACCENT), 540, 450, w(k, "miss") - 0.1, enter="pop", dur_in=0.2)
    rows = [("REFUSALS", "REMOVED", "refusals", ACCENT), ("LIMITS", "STILL THERE", "limits", INK),
            ("KNOWLEDGE", "NOTHING NEW", "nothing", INK), ("SMARTS", "NOT SMARTER", "smarter", INK),
            ("QUALITY", "CAN DROP A BIT", "worse", INK)]
    for i, (a, b, cue, col) in enumerate(rows):
        y = 590 + i * 140
        R.add(chip(a, 38), 260, y, w(k, cue) - 0.1, enter="pop", dur_in=0.15)
        R.add(label(b, 34, WHITE, col), 730, y, w(k, cue) + 0.05, enter=("slide", "right"), dist=300, dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 7 my test: no better at real work; asked for a profane line - not profane
    k = 7
    R.beat(k, "kraft")
    R.add(label("MY TEST", 40, WHITE, INK), 540, 450, w(k, "test") - 0.1, enter="pop", dur_in=0.2)
    term = R.add(terminal(940, 420, "results"), 540, 790, S(k) + 0.2, enter="drop", dur_in=0.2)
    R.typed("real work (video code):  0 / 4\n", -430, -110, w(k, "real"), 0.8, size=34, color=WHITE, parent=term)
    R.typed("> give me a profane line\n\"...developers re-explaining\n the entire universe\"", -430, -20,
            w(k, "profane") - 0.1, 1.1, size=32, color=(110, 210, 120), parent=term)
    R.add(stamp("NOT EVEN PROFANE", 64, rot=-7), 540, 1150, w(k, "profane", 2) - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 8 no guardrails -> the guardrail is you -> tomorrow: local vs paid
    k = 8
    turn = w(k, "Day") - 0.1
    R.beat(k, "ink", until=turn)
    R.add(text("NO GUARDRAILS", 120, WHITE), 540, 600, S(k) + 0.03, enter="stamp", dur_in=0.2)
    R.add(text("THE GUARDRAIL\nIS YOU", 130, ACCENT, spacing=0), 540, 920, w(k, "guardrail") - 0.05, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820), until=turn)
    R.bg_at(turn, E(k), "accent")
    R.add(text("DAY 15", 190, WHITE), 540, 560, turn + 0.05, enter="stamp", dur_in=0.25)
    R.add(cut("piggybank", height=360), 540, 910, turn + 0.2, enter="pop", dur_in=0.3)
    R.add(label("LOCAL VS PAID AI: I TESTED BOTH", 36, INK, WHITE), 540, 1210, turn + 0.4, enter=("slide", "up"), dist=300)
    R.f.end_beat(E(k))
    R.cam(turn, E(k), 1.0, 1.06, 540, 860)
    return R.finish(drops=[S(3), S(8)])


if __name__ == "__main__":
    print(len(build().layers))
