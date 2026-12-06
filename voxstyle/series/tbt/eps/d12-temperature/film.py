"""TOKEN BY TOKEN, day 12 (UNDER THE HOOD): temperature + top-p. All probabilities are ILLUSTRATIVE (labelled)."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, text  # noqa: E402
import look as L  # noqa: E402


def odds(R, rows, t0, y0=640, step=150, stagger=0.1, note=True):
    for i, (tk, p) in enumerate(rows):
        y = y0 + i * step
        R.add(chip(tk, 40), 170, y, t0 + stagger * i, enter="pop", dur_in=0.15, sfx=i == 0 and "pop")
        R.grow_bar(300, y, 520, 46, max(p, 0.012), t0 + stagger * i + 0.05, dur=0.35)
        R.add(L.text_img(f"{round(p * 100)}%", L.font("bold", 34), INK + (255,), pad=2), 920, y, t0 + stagger * i + 0.3,
              enter="fade", dur_in=0.15, sfx=False)
    if note:
        R.add(mono("ILLUSTRATIVE", 22), 540, y0 + len(rows) * step - 40, t0, enter="fade", dur_in=0.2, sfx=False)


def knob_at(angle, h=300):
    return kit.cut("knob", height=h).rotate(angle, resample=kit.Image.BICUBIC)


def build():
    R = Reel(__file__)
    w, we, S, E = R.w, R.we, R.S, R.E

    # 1 HOOK: same question twice, two different answers - not moody, a dial
    k = 1
    R.beat(k, "accent")
    R.add(text("SAME QUESTION.", 110, WHITE), 540, 440, 0, boil=0.2)
    for i, (ans, cue) in enumerate([("\"Rain taps the window\nlike it forgot a key.\"", "twice"),
                                    ("\"Grey sky, soft drums,\nthe city goes quiet.\"", "two")]):
        p = R.add(panel(470, 220, WHITE, seed=20 + i), 280 + i * 520, 700 + i * 60, w(k, cue) - 0.1, enter="pop",
                  dur_in=0.2, rot=(-3, 3)[i])
        R.add(L.text_img(ans, L.font("type", 28), INK + (255,), pad=2), 0, 0, w(k, cue), parent=p, sfx=False)
    R.add(text("TWO ANSWERS?", 96, WHITE), 540, 980, w(k, "different") - 0.05, enter="stamp", dur_in=0.2)
    R.add(cut("knob", height=230), 300, 1200, w(k, "dial") - 0.25, enter="pop", dur_in=0.2)
    R.add(stamp("IT'S A DIAL", 70, rot=-6, color=WHITE), 680, 1200, w(k, "dial") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 the model scores every next token: the sky is... blue 70, clear 20, falling 1
    k = 2
    R.beat(k)
    R.add(chip("The sky is ____", 54), 540, 470, w(k, "sky") - 0.1, enter="drop", dur_in=0.2)
    R.add(chip("blue", 40), 170, 640, w(k, "blue") - 0.1, enter="pop", dur_in=0.15)
    R.grow_bar(300, 640, 520, 46, 0.70, w(k, "blue"), dur=0.4)
    R.add(L.text_img("70%", L.font("bold", 34), INK + (255,)), 920, 640, w(k, "seventy"), enter="fade", dur_in=0.15)
    R.add(chip("clear", 40), 170, 790, w(k, "Clear") - 0.1, enter="pop", dur_in=0.15)
    R.grow_bar(300, 790, 520, 46, 0.20, w(k, "Clear"), dur=0.3)
    R.add(L.text_img("20%", L.font("bold", 34), INK + (255,)), 920, 790, w(k, "twenty"), enter="fade", dur_in=0.15)
    R.add(chip("falling", 40), 170, 940, w(k, "Falling") - 0.1, enter="pop", dur_in=0.15)
    R.grow_bar(300, 940, 520, 46, 0.012, w(k, "Falling"), dur=0.2)
    R.add(L.text_img("1%", L.font("bold", 34), INK + (255,)), 920, 940, w(k, "one"), enter="fade", dur_in=0.15)
    R.add(mono("ILLUSTRATIVE", 22), 540, 1060, w(k, "scores"), enter="fade", dur_in=0.2, sfx=False)
    R.add(label("EVERY POSSIBLE NEXT TOKEN, SCORED", 30, WHITE, INK), 540, 1180, w(k, "possible") - 0.05, enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 then it rolls weighted dice: sampling; temperature sets the weighting
    k = 3
    R.beat(k)
    R.add(cut("dice", height=280), 250, 660, w(k, "rolls") - 0.15, enter="drop", dur_in=0.25, rot=-12)
    R.add(text("WEIGHTED\nDICE", 110, INK, spacing=0), 790, 640, w(k, "weighted") - 0.05, enter="stamp", dur_in=0.2)
    R.add(label("= SAMPLING", 44, WHITE, INK), 540, 900, w(k, "sampling") - 0.05, enter="pop", dur_in=0.2)
    R.add(kit.thermometer(420), 220, 1110, w(k, "temperature") - 0.2, enter=("slide", "left"), dist=400,
          rot=-8)
    R.add(text("TEMPERATURE", 100, ACCENT), 640, 1120, w(k, "temperature") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 4 temperature 0: always the top pick - predictable, repeatable, code + facts
    k = 4
    R.beat(k)
    R.add(knob_at(120, 240), 180, 480, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(text("TEMP 0", 140, INK), 640, 480, w(k, "zero") - 0.1, enter="stamp", dur_in=0.2)
    odds(R, [("blue", 1.0), ("clear", 0.0), ("falling", 0.0)], w(k, "always") - 0.1, y0=680, step=130)
    for i, (s, cue) in enumerate([("PREDICTABLE", "Predictable"), ("REPEATABLE", "repeatable")]):
        R.add(label(s, 34, WHITE, INK), 290 + i * 500, 1100, w(k, cue) - 0.05, enter="pop", dur_in=0.2)
    for i, (s, cue) in enumerate([("code", "code"), ("facts", "facts")]):
        R.add(chip(s, 44, WHITE, ACCENT, outline=ACCENT), 400 + i * 280, 1230, w(k, cue) - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 5 turn it up: odds flatten, long shots get picked - creative, surprising
    k = 5
    R.beat(k)
    R.add(knob_at(-100, 240), 180, 480, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(text("TURN IT UP", 120, ACCENT), 640, 480, w(k, "up") - 0.1, enter="stamp", dur_in=0.2)
    odds(R, [("blue", 0.42), ("clear", 0.30), ("falling", 0.12)], w(k, "flatten") - 0.2, y0=680, step=130)
    R.add(label("LONG SHOTS GET PICKED", 34, WHITE, INK), 540, 1100, w(k, "Long") - 0.05, enter="pop", dur_in=0.2)
    R.add(stamp("MORE CREATIVE", 60, rot=-6), 540, 1220, w(k, "creative") - 0.1, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 too high: word soup
    k = 6
    R.beat(k, "ink")
    rnd = random.Random(5)
    soup = ["sky", "banana", "the", "purple", "quantum", "is", "sock", "loudly", "blue", "taxes", "moon", "uh"]
    for i, s in enumerate(soup):
        R.add(chip(s, 40 + rnd.randint(0, 20), INK, WHITE), rnd.randint(150, 930), rnd.randint(460, 1180),
              w(k, "too") + 0.06 * i, enter="pop", dur_in=0.12, rot=rnd.uniform(-25, 25), sfx=i % 3 == 0 and "pop")
    R.add(stamp("WORD SOUP", 110, rot=-8, color=WHITE), 540, 830, w(k, "soup") - 0.1, enter="stamp", dur_in=0.2)
    R.end(k, (1.02, 1.07, 540, 820))

    # 7 top-p: only roll among tokens that add up to 95% - cuts the weird tail
    k = 7
    R.beat(k)
    R.add(text("TOP P", 150, INK), 540, 470, w(k, "top") - 0.1, enter="stamp", dur_in=0.2)
    rows = [("blue", 0.70), ("clear", 0.20), ("grey", 0.05), ("purple", 0.03), ("falling", 0.02)]
    odds(R, rows, w(k, "likeliest") - 0.3, y0=640, step=105, stagger=0.07, note=False)
    R.add(L.scribble_line(1000, width=10, seed=6), 540, 640 + 2.5 * 105, w(k, "ninety-five") - 0.1, enter="wipe",
          dur_in=0.3, boil=0)
    R.add(label("95% LINE", 30, WHITE, ACCENT), 900, 640 + 2.5 * 105 - 50, w(k, "ninety-five"), enter="pop", dur_in=0.2)
    R.add(stamp("WEIRD TAIL: CUT", 60, rot=-6), 540, 1220, w(k, "tail") - 0.2, enter="stamp", dur_in=0.2)
    R.add(mono("ILLUSTRATIVE", 22), 160, 1170, w(k, "likeliest"), enter="fade", dur_in=0.2, sfx=False)
    R.end(k, (1.0, 1.05, 540, 820))

    # 8 coding low, brainstorming high -> tomorrow: why AI lies to your face
    k = 8
    turn = w(k, "Day") - 0.1
    R.beat(k, until=turn)
    R.add(chip("coding", 50), 280, 560, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(knob_at(120, 260), 280, 800, w(k, "low") - 0.2, enter="pop", dur_in=0.2)
    R.add(label("LOW", 40, WHITE, INK), 280, 1000, w(k, "low") - 0.05, enter="pop", dur_in=0.2)
    R.add(chip("brainstorming", 44), 800, 560, w(k, "Brainstorming") - 0.1, enter="pop", dur_in=0.2)
    R.add(knob_at(-110, 260), 800, 800, w(k, "Turn") - 0.1, enter="pop", dur_in=0.2)
    R.add(label("HIGH", 40, WHITE, ACCENT), 800, 1000, w(k, "up") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 820), until=turn)
    R.bg_at(turn, E(k), "accent")
    R.add(text("DAY 13", 190, WHITE), 540, 560, turn + 0.05, enter="stamp", dur_in=0.25)
    R.add(cut("crystalball", height=380), 540, 910, turn + 0.2, enter="pop", dur_in=0.3)
    R.add(label("WHY AI LIES TO YOUR FACE", 38, INK, WHITE), 540, 1210, turn + 0.4, enter=("slide", "up"), dist=300)
    R.f.end_beat(E(k))
    R.cam(turn, E(k), 1.0, 1.06, 540, 860)
    return R.finish(drops=[S(2), S(6)], calm=[(S(3), E(3))])


if __name__ == "__main__":
    print(len(build().layers))
