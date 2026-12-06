"""TOKEN BY TOKEN, day 3 (EXPLAINED): how an AI goes to school - pre-training, fine-tuning, feedback."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, text  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: before it says hello, it reads 1,000 lifetimes of text
    k = 1
    R.beat(k, "accent")
    R.add(text("BEFORE IT SAYS", 96, WHITE), 540, 440, 0, boil=0.2)
    R.add(text("\"HELLO\"", 190, WHITE), 540, 590, 0, boil=0.2)
    for i, (x, cue, n) in enumerate([(250, "reads", 1), (540, "text", 1), (830, "read", 1)]):
        R.add(cut("books", height=430 + 40 * (i == 1)), x, 960, w(k, cue, n) - 0.05, enter="drop", dur_in=0.25,
              rot=(-4, 1, 5)[i], sfx="paper")
    R.counter(["1 LIFETIME", "10 LIFETIMES", "100 LIFETIMES", "1,000 LIFETIMES"], 540, 1245, w(k, "thousand") - 0.2,
              0.55, size=96, color=WHITE)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 STEP 1 pre-training: read everything, guess, check, get less wrong
    k = 2
    R.beat(k)
    R.chapter("STEP 1", "PRE-TRAINING", S(k) + 0.02)
    for i, (name, cue) in enumerate([("websites", "websites"), ("books", "books"), ("code", "code")]):
        R.add(chip(name, 48), 230 + i * 300, 700, w(k, cue) - 0.05, enter="pop", dur_in=0.2, rot=(-3, 2, -2)[i])
    R.add(label("TRILLIONS OF TOKENS", 34, WHITE, INK), 540, 800, w(k, "trillions"), enter="pop", dur_in=0.2)
    loop = [("GUESS", "guess", 200), ("CHECK", "check", 540), ("LESS WRONG", "wrong", 880)]
    for i, (name, cue, x) in enumerate(loop):
        R.add(box(290 if i < 2 else 300, 150, name, 50 if i < 2 else 42, kind="display", bg=ACCENT if i == 2 else WHITE,
                  fg=WHITE if i == 2 else INK, outline=ACCENT if i == 2 else INK), x, 1040, w(k, cue) - 0.08,
              enter="pop", dur_in=0.22)
    for x, cue in ((370, "check"), (710, "get")):
        R.add(kit.arrow(40, 0, color=INK, head=22), x, 1040, w(k, cue), enter="wipe", dur_in=0.15)
    R.add(label("ONLY JOB", 36, WHITE, ACCENT), 540, 1220, w(k, "only"), enter="pop", dur_in=0.2, rot=-3)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 Llama 3: 15 trillion tokens, billions of dials nudged
    k = 3
    R.beat(k)
    R.add(label("META · LLAMA 3 · 2024", 34, WHITE, INK), 540, 440, S(k) + 0.02, enter="pop", dur_in=0.2)
    R.counter(["0", "2T", "5T", "9T", "12T", "15T+"], 540, 620, w(k, "fifteen") - 0.3, 0.7, size=230, color=INK,
              last_color=ACCENT)
    R.add(text("TOKENS READ", 60, INK, kind="bold"), 540, 790, w(k, "tokens"), enter="fade", dur_in=0.2)
    R.add(cut("mixer", width=740), 540, 1060, w(k, "nudged") - 0.3, enter=("slide", "up"), dist=700, dur_in=0.35)
    R.add(stamp("BILLIONS OF DIALS", 52, rot=-6), 560, 1290, w(k, "dials") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 4 a genius weirdo: answers questions with more questions
    k = 4
    R.beat(k)
    R.add(cut("student", height=760), 250, 900, S(k) + 0.02, enter=("slide", "left"), dist=600)
    R.add(stamp("GENIUS", 60, rot=-8), 730, 1030, w(k, "genius") - 0.05, enter="stamp", dur_in=0.2)
    R.add(stamp("WEIRDO", 60, rot=7, color=INK), 860, 1130, w(k, "weirdo") - 0.05, enter="stamp", dur_in=0.2)
    q = R.add(panel(500, 150, WHITE, seed=31), 760, 560, w(k, "Ask") - 0.05, enter="pop", dur_in=0.2, rot=2)
    R.typed("YOU: What's the\ncapital of France?", -220, -50, w(k, "Ask"), 0.7, size=32, parent=q)
    a = R.add(panel(500, 230, (226, 232, 252), seed=32), 760, 830, w(k, "reply") - 0.05, enter="pop", dur_in=0.2, rot=-2)
    R.typed("AI: What's the capital\nof Germany? What's the\ncapital of Italy?", -220, -85, w(k, "reply"),
            we(k, "questions") - w(k, "reply"), size=30, parent=a)
    R.add(stamp("NOT AN ASSISTANT (YET)", 50, rot=-5), 560, 1280, w(k, "assistant") - 0.1, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 560, 820))

    # 5 STEP 2 fine-tuning: humans write great answers, it learns the format
    k = 5
    R.beat(k)
    R.chapter("STEP 2", "FINE-TUNING", S(k) + 0.02)
    card = R.add(panel(860, 300, WHITE, seed=41), 540, 820, w(k, "Humans") - 0.05, enter="drop", dur_in=0.25,
                 sfx="paper", rot=-1)
    R.typed("Q: What's the capital of France?\nA: Paris. It's also the largest\n   city in France.", -390, -100,
            w(k, "write"), 1.6, size=34, parent=card)
    R.add(cut("redpen", width=360), 870, 690, w(k, "examples"), enter=("slide", "right"), dist=500, rot=-25)
    R.add(label("WRITTEN BY HUMANS", 32, WHITE, INK), 300, 640, w(k, "Humans"), enter="pop", dur_in=0.2, rot=-3)
    R.add(chip("question in", 44), 280, 1150, w(k, "Question") - 0.05, enter=("slide", "left"), dist=400)
    R.add(kit.arrow(70, 0, color=INK, head=24), 520, 1150, w(k, "helpful") - 0.1, enter="wipe", dur_in=0.15)
    R.add(chip("helpful answer out", 40, WHITE, ACCENT, outline=ACCENT), 790, 1150, w(k, "helpful"),
          enter=("slide", "right"), dist=400)
    R.end(k, (1.0, 1.05, 540, 860))

    # 6 STEP 3 feedback: people rank answers, the model is pushed toward #1 (RLHF)
    k = 6
    R.beat(k)
    R.chapter("STEP 3", "FEEDBACK", S(k) + 0.02)
    answers = [("Answer A: clear + correct", 1, "best"), ("Answer B: correct, rambling", 2, "rank"),
               ("Answer C: confident + wrong", 3, "worst")]
    for i, (s, rank, cue) in enumerate(answers):
        y = 700 + i * 150
        R.add(box(700, 120, s, 34, kind="mono"), 590, y, w(k, "rank") + 0.12 * i, enter=("slide", "right"), dist=700,
              dur_in=0.25)
        R.add(chip(f"#{rank}", 44, WHITE, ACCENT if rank == 1 else INK, outline=ACCENT if rank == 1 else INK), 160, y,
              w(k, cue) - 0.05, enter="stamp", dur_in=0.2)
    R.add(L.ring(800, 160, seed=7), 590, 700, w(k, "pushed"), enter="sweep", dur_in=0.45, boil=0)
    R.add(stamp("RLHF", 110, rot=-7), 540, 1200, w(k, "RLHF") - 0.05, enter="stamp", dur_in=0.22)
    R.add(mono("reinforcement learning from human feedback", 24), 540, 1290, w(k, "RLHF") + 0.2, enter="fade",
          dur_in=0.2, sfx=False)
    R.end(k, (1.0, 1.05, 540, 860))

    # 7 knowledge vs manners
    k = 7
    R.beat(k, "ink")
    R.add(cut("books", height=360), 280, 640, S(k) + 0.03, enter="pop", dur_in=0.25)
    R.add(label("PRE-TRAINING", 36, INK, WHITE), 280, 880, S(k) + 0.1, enter="pop", dur_in=0.2)
    R.add(text("KNOWLEDGE", 92, WHITE), 280, 1000, w(k, "knowledge") - 0.05, enter="stamp", dur_in=0.2)
    R.add(cut("gradcap", width=330), 800, 640, w(k, "Fine-tuning") - 0.1, enter="pop", dur_in=0.25, rot=8)
    R.add(label("FINE-TUNING", 36, INK, WHITE), 800, 880, w(k, "Fine-tuning"), enter="pop", dur_in=0.2)
    R.add(text("MANNERS", 92, ACCENT), 800, 1000, w(k, "manners") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 820))

    R.teaser(8, "mixer", "WHAT THOSE BILLIONS OF DIALS ARE", prop_h=320, rot=0)
    return R.finish(drops=[S(2), S(7)])


if __name__ == "__main__":
    print(len(build().layers))
