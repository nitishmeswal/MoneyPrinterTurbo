"""TOKEN BY TOKEN, day 1 (EXPLAINED): every answer is a guess."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S, E = R.w, R.we, R.S, R.E

    # 1 HOOK: every answer was a guess, one word at a time
    k = 1
    R.beat(k, "accent")
    R.add(text("EVERY ANSWER", 140, WHITE), 540, 470, 0, depth=0.8, boil=0.2)
    R.add(text("CHATGPT EVER GAVE YOU", 64, WHITE, kind="bold"), 540, 590, 0, depth=0.8, boil=0.2)
    ph = R.add(cut("phone", height=560), 540, 960, 0, rot=-5, depth=1.0)
    bub = R.add(panel(520, 170, WHITE, seed=3), -10, -60, w(k, "ChatGPT"), enter="pop", dur_in=0.25, parent=ph, rot=4)
    R.typed("Sure! Here's your\nessay on...", -230, -120, w(k, "ChatGPT") + 0.15, 1.0, size=40, parent=ph)
    R.add(stamp("A GUESS", 110, rot=-9, color=WHITE), 560, 1030, w(k, "guess") - 0.05, enter="stamp", dur_in=0.22,
          depth=1.1)
    for i, (wd, n) in enumerate([("ONE", 1), ("WORD", 1), ("AT", 1), ("A", 2), ("TIME", 1)]):
        c = chip(wd, 42, INK, WHITE)
        R.add(c, 150 + i * 195, 1235, w(k, wd.lower(), n) - 0.04, enter="pop", dur_in=0.2, depth=1.05)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 one job: read your text, predict what comes next
    k = 2
    R.beat(k)
    R.add(stamp("ONE JOB", 62, rot=8), 840, 470, w(k, "exactly"), enter="stamp", dur_in=0.22)
    R.add(label("LARGE LANGUAGE MODEL", 40, WHITE, INK), 360, 470, S(k) + 0.05, enter=("slide", "left"), dist=600,
          rot=-2)
    R.add(chip("your text", 50), 540, 600, w(k, "reads"), enter=("slide", "down"), dist=400, dur_in=0.3)
    R.add(kit.arrow(90, -90, color=INK), 540, 720, w(k, "reads") + 0.25, enter="wipe_down", dur_in=0.25)
    R.add(box(560, 230, "LLM", 150, kind="display"), 540, 900, S(k) + 0.1, enter="drop", dur_in=0.3, sfx="paper")
    R.add(kit.arrow(90, -90, color=INK), 540, 1085, w(k, "predicts"), enter="wipe_down", dur_in=0.25)
    nxt = R.add(chip("what comes next?", 50, WHITE, ACCENT, outline=ACCENT), 540, 1210, w(k, "what"), enter="pop",
                dur_in=0.25)
    R.add(L.ring(520, 120, seed=4), 0, 0, we(k, "next"), enter="sweep", dur_in=0.45, parent=nxt, boil=0)
    R.end(k, (1.0, 1.05, 540, 900))

    # 3 the cat sat on the ___: rank every next word
    k = 3
    R.beat(k)
    strip = R.add(panel(960, 140, WHITE, seed=11), 540, 470, S(k) + 0.02, enter="drop", dur_in=0.25, sfx="paper", rot=-1)
    R.typed("the cat sat on the ____", -440, -30, w(k, "the"), we(k, "the", 2) - w(k, "the") + 0.15, size=56,
            parent=strip)
    R.add(cut("cat", height=560), 540, 900, w(k, "cat") - 0.05, enter=("slide", "right"), dist=900, dur_in=0.35,
          t1=w(k, "ranks") - 0.15, exit=("slide", "left", 1200), dur_out=0.3)
    R.add(label("IT DOESN'T KNOW.", 40, WHITE, INK), 540, 1230, w(k, "doesn't"), enter="pop", dur_in=0.2,
          t1=w(k, "ranks") - 0.15, exit="fade", dur_out=0.15)
    rows = [("mat", "doormat", 0.82, "Mat"), ("sofa", "sofa", 0.31, "Sofa"), ("spaceship", "rocket", 0.03, "Spaceship")]
    for i, (word, pic, p, cue) in enumerate(rows):
        y = 690 + i * 200
        t_in = w(k, "ranks") + 0.12 * i
        t = w(k, cue) - 0.1
        R.add(cut(pic, width=150 if pic != "rocket" else None, height=170 if pic == "rocket" else None), 110, y, t_in,
              enter="pop", dur_in=0.25)
        R.add(chip(word, 40), 320, y, t_in + 0.05, enter=("slide", "left"), dist=300, dur_in=0.25)
        R.add(kit.bars_img(540, 44, 0), 740, y, t_in + 0.1, enter="fade", dur_in=0.2, boil=0, sfx=False)
        R.grow_bar(470, y, 540, 44, p, t, dur=0.5)
    R.add(L.text_img("ILLUSTRATIVE ODDS", L.font("mono", 26), INK + (255,), pad=2), 540, 1250, w(k, "ranks"),
          enter="fade", dur_in=0.3, sfx=False)
    R.add(L.ring(980, 170, seed=6), 545, 690, w(k, "likely"), enter="sweep", dur_in=0.5, boil=0)
    R.add(stamp("NAH", 80, rot=10), 760, 1090, w(k, "Nah") - 0.03, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 4 pick one, add it, ask again, thousands of times
    k = 4
    R.beat(k)
    strip = R.add(panel(960, 140, WHITE, seed=11), 540, 470, S(k), sfx=False, rot=-1)
    R.add(L.text_img("the cat sat on the", L.font("mono", 56), INK + (255,), pad=0), -110, 0, S(k), parent=strip,
          sfx=False, boil=0)
    R.add(chip("mat", 52, WHITE, ACCENT, outline=ACCENT), 840, 470, w(k, "picks") - 0.05, enter=("slide", "down"),
          dist=500, dur_in=0.3)
    loop = [("GUESS", 270, 760, "picks"), ("ADD IT", 810, 760, "adds"), ("ASK AGAIN", 540, 1060, "asks")]
    for name, x, y, cue in loop:
        R.add(box(380, 150, name, 56, kind="display"), x, y, w(k, cue) - 0.05, enter="pop", dur_in=0.25)
    R.add(kit.arrow(170, 0), 540, 760, w(k, "adds") + 0.1, enter="wipe", dur_in=0.25)
    R.add(kit.arrow(150, 225), 720, 925, w(k, "asks") + 0.05, enter="fade", dur_in=0.2)
    R.add(kit.arrow(150, 135), 360, 925, w(k, "again"), enter="fade", dur_in=0.2)
    for i, (wd, cue, n) in enumerate([("and", "again", 2), ("it", "Thousands", 1)]):
        R.add(chip(wd, 40), 330 + i * 160, 590, w(k, cue, n) - 0.05, enter="pop", dur_in=0.2)
    R.counter(["x1", "x10", "x100", "x1,000", "x1,000s"], 540, 1235, w(k, "Thousands"), 0.6, size=110, color=INK,
              last_color=ACCENT)
    R.end(k, (1.0, 1.05, 540, 840))

    # 5 the whole magic trick: everything is stacked guesses
    k = 5
    R.beat(k, "ink")
    R.add(text("THAT'S THE WHOLE", 70, WHITE, kind="bold"), 540, 430, S(k) + 0.03, enter="fade", dur_in=0.2)
    R.add(text("MAGIC TRICK", 150, ACCENT), 540, 540, w(k, "magic") - 0.05, enter="stamp", dur_in=0.25)
    cards = [("ESSAY", "essay", 300, 760, -6), ("CODE", "code", 330, 960, 4), ("BREAKUP TEXT", "breakup", 300, 1160, -3)]
    for i, (name, cue, x, y, r) in enumerate(cards):
        R.add(box(470, 160, name, 52, kind="display"), x, y, w(k, cue) - 0.05, enter="drop", dur_in=0.25, rot=r,
              sfx="paper")
    for i in range(9):
        R.add(chip("guess", 34, WHITE if i % 3 else INK, ACCENT if i % 3 else WHITE), 810, 1230 - i * 78,
              w(k, "All") + 0.1 * i, enter="pop", dur_in=0.18, rot=(-3, 2, -1)[i % 3])
    R.add(stamp("STACKED", 76, rot=-8, color=WHITE), 520, 1250, w(k, "stacked") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.02, 1.07, 540, 900))

    # 6 why it feels smart: guessing well forced it to soak up the world
    k = 6
    R.beat(k)
    R.add(text("WHY DOES IT\nFEEL SMART?", 110, INK, spacing=0), 540, 520, S(k) + 0.02, enter="drop", dur_in=0.25)
    R.add(cut("books", height=620), 280, 990, w(k, "internet") - 0.3, enter=("slide", "left"), dist=700, dur_in=0.35)
    R.add(label("THE WHOLE INTERNET", 30, WHITE, INK), 280, 1270, w(k, "internet"), enter="pop", dur_in=0.2, rot=-3)
    R.add(kit.arrow(160, 0), 560, 960, w(k, "soak"), enter="wipe", dur_in=0.25)
    for i, (name, cue) in enumerate([("GRAMMAR", "grammar"), ("FACTS", "facts"), ("HOW PEOPLE\nTHINK", "think")]):
        R.add(box(330, 130 if i < 2 else 170, name, 44, kind="bold", bg=WHITE if i < 2 else ACCENT,
                  fg=INK if i < 2 else WHITE), 830, 800 + i * 175, w(k, cue) - 0.08, enter="pop", dur_in=0.22,
              rot=(2, -2, 1)[i])
    R.end(k, (1.0, 1.05, 540, 860))

    # 7 autocomplete, scaled up until it can write a novel
    k = 7
    R.beat(k)
    ph = R.add(cut("phone", height=520), 250, 760, S(k) + 0.03, enter=("slide", "left"), dist=600, rot=-4)
    for i, wd in enumerate(["I'm", "on", "my"]):
        R.add(chip(wd, 36), 120 + i * 120, 1090, w(k, "autocomplete") + 0.1 * i, enter="pop", dur_in=0.18)
    R.add(label("AUTOCOMPLETE", 30, WHITE, INK), 250, 460, w(k, "autocomplete") - 0.1, enter="pop", dur_in=0.2)
    R.add(kit.arrow(150, 0), 540, 800, w(k, "scaled"), enter="wipe", dur_in=0.3)
    ms = R.add(panel(420, 600, WHITE, seed=21), 800, 820, w(k, "LLM") - 0.05, enter="drop", dur_in=0.3, sfx="paper", rot=2)
    R.add(L.text_img("CHAPTER ONE", L.font("display", 60), INK + (255,), pad=0), 0, -230, w(k, "LLM"), parent=ms,
          sfx=False, boil=0)
    R.typed("It was the night the\nmodel learned to talk.\nNobody saw it coming,\nleast of all the cat...", -185,
            -150, w(k, "scaled"), we(k, "novel") - w(k, "scaled"), size=27, parent=ms)
    R.add(stamp("A NOVEL", 64, rot=-7), 800, 1230, w(k, "novel") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 600, 820))

    # 8 tomorrow: it can't even see words
    k = 8
    R.beat(k, "accent")
    R.add(text("DAY 2", 190, WHITE), 540, 560, S(k) + 0.02, enter="stamp", dur_in=0.25)
    R.add(cut("strawberry", height=420), 540, 920, S(k) + 0.2, enter="pop", dur_in=0.3, rot=8)
    R.add(label("IT CAN'T EVEN SEE WORDS", 40, INK, WHITE), 540, 1200, w(k, "can't"), enter=("slide", "up"), dist=300)
    R.end(k, (1.0, 1.06, 540, 860))
    return R.finish(drops=[S(2), S(5)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
