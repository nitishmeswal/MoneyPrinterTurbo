"""TOKEN BY TOKEN, day 2 (UNDER THE HOOD): why AI can't spell strawberry. Token IDs are real (tiktoken cl100k_base)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, stamp, text  # noqa: E402
import look as L  # noqa: E402


def mono(s, size=28, color=INK):
    return L.text_img(s, L.font("mono", size), color + (255,), pad=2)


def build():
    R = Reel(__file__)
    w, we, S, E = R.w, R.we, R.S, R.E

    # 1 HOOK: how many R's in strawberry? "two." wrong.
    k = 1
    R.beat(k, "accent")
    R.add(text("HOW MANY R'S IN", 104, WHITE), 540, 450, 0, boil=0.2)
    R.add(text("STRAWBERRY?", 150, WHITE), 540, 580, 0, boil=0.2)
    R.add(cut("strawberry", height=560), 470, 930, 0, rot=-6)
    R.add(label("AI: \"TWO.\"", 52, INK, WHITE), 820, 820, w(k, "two") - 0.05, enter="pop", dur_in=0.22, rot=5)
    R.add(stamp("WRONG. IT'S 3", 84, rot=-8, color=WHITE), 540, 1210, w(k, "Wrong") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 it doesn't read letters, it reads tokens
    k = 2
    R.beat(k)
    R.add(label("WHAT YOU SEE", 32, WHITE, INK), 540, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    letters = "STRAWBERRY"
    for i, ch in enumerate(letters):
        R.add(chip(ch, 52, INK, WHITE, padx=14, pady=10), 100 + i * 97, 580, w(k, "doesn't") + 0.04 * i, enter="pop",
              dur_in=0.16, sfx=i % 3 == 0 and "pop")
    R.add(L.scribble_line(940, width=12, seed=3), 540, 580, we(k, "letters"), enter="wipe", dur_in=0.3, boil=0)
    R.add(kit.arrow(110, -90, color=INK), 540, 720, w(k, "reads"), enter="wipe_down", dur_in=0.2)
    R.add(label("WHAT AI SEES", 32, WHITE, ACCENT), 540, 830, w(k, "reads"), enter="pop", dur_in=0.2)
    for i, (tk, x) in enumerate([("str", 270), ("aw", 520), ("berry", 790)]):
        R.add(chip(tk, 70, WHITE, ACCENT, outline=ACCENT), x, 990, w(k, "tokens") + 0.08 * i, enter="pop", dur_in=0.22)
    R.add(text("TOKENS", 120, INK), 540, 1200, w(k, "tokens") + 0.2, enter="stamp", dur_in=0.25)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 the tokenizer chops your message: str | aw | berry
    k = 3
    R.beat(k)
    R.add(box(300, 120, "MESSAGE", 40), 190, 480, S(k) + 0.02, enter="pop", dur_in=0.2)
    R.add(kit.arrow(60, 0, color=INK), 375, 480, w(k, "tokenizer") - 0.1, enter="wipe", dur_in=0.2)
    tz = R.add(box(320, 120, "TOKENIZER", 40, bg=ACCENT, fg=WHITE, outline=ACCENT), 560, 480, w(k, "tokenizer") - 0.05,
               enter="pop", dur_in=0.22)
    R.add(kit.arrow(60, 0, color=INK), 750, 480, w(k, "tokenizer") + 0.3, enter="wipe", dur_in=0.2)
    R.add(box(220, 120, "MODEL", 40), 910, 480, w(k, "tokenizer") + 0.35, enter="pop", dur_in=0.2)
    R.add(cut("scissors", width=380), 560, 700, w(k, "chops") - 0.1, enter=("slide", "right"), dist=700, dur_in=0.3,
          rot=-20)
    split = w(k, "three") + 0.15
    R.add(chip("strawberry", 96), 540, 960, w(k, "cuts") - 0.05, enter="drop", dur_in=0.2, t1=split, exit="fade",
          dur_out=0.05)
    for i, (tk, x, ent) in enumerate([("str", 250, ("slide", "right")), ("aw", 540, "cut"), ("berry", 830, ("slide", "left"))]):
        R.add(chip(tk, 96, WHITE, ACCENT, outline=ACCENT), x, 960, split, enter=ent, dist=290, dur_in=0.3,
              sfx="pop" if i == 1 else True)
    R.add(L.text_img("GPT-4 tokenizer (cl100k_base), real output", L.font("mono", 26), INK + (255,), pad=2), 540, 1110,
          split + 0.2, enter="fade", dur_in=0.3, sfx=False)
    R.add(stamp("3 CHUNKS", 70, rot=-6), 540, 1230, split + 0.6, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 800))

    # 4 each chunk becomes an ID number: 496 675 15717
    k = 4
    R.beat(k)
    xs = [230, 540, 850]
    for i, tk in enumerate(["str", "aw", "berry"]):
        R.add(chip(tk, 80, WHITE, ACCENT, outline=ACCENT), xs[i], 500, S(k) + 0.02, sfx=False)
        R.add(kit.arrow(120, -90, color=INK), xs[i], 650, w(k, "ID") + 0.08 * i, enter="wipe_down", dur_in=0.2)
    for i, (num, cue) in enumerate([("496", "Four"), ("675", "Six"), ("15717", "Fifteen")]):
        R.add(box(260, 140, num, 64, kind="mono"), xs[i], 820, w(k, cue) - 0.05, enter="stamp", dur_in=0.2)
    R.add(label("ID NUMBERS", 34, WHITE, INK), 540, 960, w(k, "ID"), enter="pop", dur_in=0.2)
    mdl = R.add(box(860, 200, "THE MODEL SEES:", 46, sub="[496, 675, 15717]", sub_size=48), 540, 1170,
                w(k, "model") - 0.1, enter="drop", dur_in=0.25, sfx="paper")
    R.add(L.ring(880, 230, seed=8), 0, 0, w(k, "numbers") - 0.05, enter="sweep", dur_in=0.45, parent=mdl, boil=0)
    R.end(k, (1.0, 1.05, 540, 840))

    # 5 mid-sentence, strawberry is ONE token: 73700. the letters are hidden inside.
    k = 5
    R.beat(k)
    R.add(label("MID-SENTENCE", 34, WHITE, INK), 540, 440, S(k) + 0.03, enter="pop", dur_in=0.2)
    toks = [("How", 4438), ("many", 1690), ("r", 436), ("'s", 596), ("are", 527), ("in", 304), ("strawberry", 73700),
            ("?", 30)]
    pos = [(170, 580), (380, 580), (550, 580), (680, 580), (850, 580), (250, 720), (580, 720), (880, 720)]
    for i, ((tk, _), (x, y)) in enumerate(zip(toks, pos)):
        hot = tk == "strawberry"
        R.add(chip(tk, 50 if not hot else 56, WHITE if hot else INK, ACCENT if hot else WHITE,
                   outline=ACCENT if hot else None), x, y, S(k) + 0.1 + 0.07 * i, enter="pop", dur_in=0.18,
              sfx=i % 2 == 0 and "pop")
    R.add(stamp("1 TOKEN", 64, rot=-8), 620, 860, w(k, "one") - 0.05, enter="stamp", dur_in=0.2)
    R.add(text("#", 120, INK), 300, 1060, w(k, "Number"), enter="fade", dur_in=0.15)
    R.counter(["1", "12", "406", "5,120", "31,999", "60,417", "73,700"], 600, 1060, w(k, "Number"), 0.9, size=170,
              color=INK, last_color=ACCENT)
    R.add(cut("magnifier", height=240), 930, 1230, w(k, "hidden") - 0.1, enter=("slide", "right"), dist=500, rot=-15)
    R.add(label("LETTERS: HIDDEN", 34, WHITE, INK), 360, 1240, w(k, "hidden"), enter="pop", dur_in=0.2, rot=-2)
    R.end(k, (1.0, 1.05, 580, 840))

    # 6 like counting letters in a word you've only seen as an emoji
    k = 6
    R.beat(k, "accent")
    R.add(text("COUNT THE R'S IN:", 84, WHITE), 540, 470, S(k) + 0.02, enter="fade", dur_in=0.2)
    disc = kit.panel(520, 520, WHITE, seed=17, torn=False)
    em = R.add(disc, 540, 850, S(k) + 0.15, enter="pop", dur_in=0.3)
    R.add(cut("strawberry", height=420, border=0), 0, 10, S(k) + 0.25, parent=em, enter="pop", dur_in=0.3)
    R.add(label("? ? ?", 60, INK, WHITE), 540, 1220, w(k, "only") , enter="pop", dur_in=0.2, rot=-3)
    R.end(k, (1.0, 1.05, 540, 850))

    # 7 rule of thumb: 1 token ~ 4 characters ~ 3/4 of a word
    k = 7
    R.beat(k)
    R.add(label("RULE OF THUMB", 36, WHITE, INK), 540, 440, S(k) + 0.02, enter="pop", dur_in=0.2)
    R.add(box(520, 170, "1 TOKEN", 80, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 540, 620, w(k, "one"),
          enter="stamp", dur_in=0.2)
    R.add(text("≈", 90, INK, kind="sans"), 540, 760, w(k, "about"), enter="fade", dur_in=0.15)
    R.add(box(620, 150, "4 CHARACTERS", 64, kind="display"), 540, 890, w(k, "four") - 0.05, enter="pop", dur_in=0.2)
    R.add(text("≈", 90, INK, kind="sans"), 540, 1020, w(k, "or"), enter="fade", dur_in=0.15)
    R.add(box(620, 150, "¾ OF A WORD", 64, kind="display"), 540, 1150, w(k, "three") - 0.05, enter="pop", dur_in=0.2)
    R.add(label("100 tokens ≈ 75 words", 30, INK, WHITE, kind="mono"), 860, 1260, we(k, "word") , enter="pop",
          dur_in=0.2, rot=4)
    R.end(k, (1.0, 1.05, 540, 860))

    # 8 tokens are the currency of AI: limits, speed, prices
    k = 8
    R.beat(k)
    for i in range(7):
        R.add(chip("TOKEN", 34, WHITE, ACCENT, outline=ACCENT, radius=40), 540 + (i % 2) * 16, 640 - i * 30,
              w(k, "currency") - 0.25 + 0.05 * i, enter="drop", dur_in=0.15, sfx=i == 0 and "paper", rot=(-3, 2)[i % 2])
    R.add(text("= CURRENCY", 96, INK), 540, 760, w(k, "currency") + 0.1, enter="stamp", dur_in=0.22)
    rows = [("LIMITS", "262,144-token window", "Limits"), ("SPEED", "30 tokens / second", "speed"),
            ("PRICES", "$ per million tokens", "prices")]
    for i, (name, sub, cue) in enumerate(rows):
        y = 920 + i * 125
        R.add(label(name, 40, WHITE, INK), 250, y, w(k, cue) - 0.05, enter=("slide", "left"), dist=400, dur_in=0.22)
        R.add(mono(sub, 34), 700, y, w(k, cue) + 0.1, enter="fade", dur_in=0.2, sfx=False)
    R.add(L.text_img("(the model on my PC / my GPU)", L.font("mono", 24), INK + (255,), pad=2), 540, 1270,
          w(k, "counted"), enter="fade", dur_in=0.2, sfx=False)
    R.end(k, (1.0, 1.05, 540, 880))

    # 9 tomorrow: how a pile of numbers went to school
    k = 9
    R.beat(k, "accent")
    R.add(text("DAY 3", 190, WHITE), 540, 560, S(k) + 0.02, enter="stamp", dur_in=0.25)
    R.add(cut("gradcap", height=360), 540, 900, S(k) + 0.2, enter="drop", dur_in=0.3, rot=-8)
    R.add(label("HOW NUMBERS WENT TO SCHOOL", 38, INK, WHITE), 540, 1200, w(k, "pile"), enter=("slide", "up"), dist=300)
    R.end(k, (1.0, 1.06, 540, 860))
    return R.finish(drops=[S(2), S(5)], calm=[(S(6), E(6))])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
