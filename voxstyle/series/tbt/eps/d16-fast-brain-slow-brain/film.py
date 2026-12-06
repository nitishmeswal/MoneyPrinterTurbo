"""TOKEN BY TOKEN, day 16 (EXPLAINED): fast brain, slow brain - System 1/2 and reasoning models.
Bat-and-ball (Frederick 2005; Kahneman 2011). OpenAI o1 (Sep 2024), DeepSeek-R1 (Jan 2025): RL on verifiable answers."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, terminal, text  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def rising():
    im = Image.new("RGBA", (620, 300))
    d = ImageDraw.Draw(im)
    d.line((20, 10, 20, 280, 610, 280), fill=INK + (255,), width=5)
    pts = [(20 + i * 30, 270 - 230 * (1 - 0.92 ** i)) for i in range(20)]
    d.line(pts, fill=ACCENT + (255,), width=10, joint="curve")
    f = L.font("mono", 22)
    d.text((30, 0), "% right", font=f, fill=INK + (255,))
    d.text((430, 250), "think longer", font=f, fill=INK + (255,))
    return im


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: the bat-and-ball question; "ten cents" = your fast brain fooled you
    k = 1
    R.beat(k, "accent")
    R.add(cut("batball", width=640), 540, 520, 0, rot=-6)
    R.add(text("BAT + BALL = $1.10", 96, WHITE), 540, 760, w(k, "cost") - 0.1, enter="stamp", dur_in=0.2)
    R.add(text("BAT = BALL + $1.00", 96, WHITE), 540, 880, w(k, "costs") - 0.1, enter="stamp", dur_in=0.2)
    R.add(text("BALL = ?", 130, INK), 540, 1020, w(k, "How") - 0.05, enter="stamp", dur_in=0.2)
    R.add(stamp("10¢?", 110, rot=-10, color=WHITE), 820, 1180, w(k, "cents") - 0.2, enter="stamp", dur_in=0.2)
    R.add(label("YOUR FAST BRAIN FOOLED YOU", 34, INK, WHITE), 400, 1250, w(k, "fooled") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 820))

    # 2 it's 5 cents. Kahneman: System 1 fast, System 2 slow
    k = 2
    R.beat(k)
    R.add(text("5¢", 220, ACCENT), 300, 520, w(k, "five") - 0.1, enter="stamp", dur_in=0.2)
    R.add(mono("0.05 + 1.05 = 1.10  OK", 34), 720, 520, w(k, "five") + 0.3, enter="fade", dur_in=0.2, sfx=False)
    R.add(label("DANIEL KAHNEMAN", 34, WHITE, INK), 540, 680, w(k, "Kahneman") - 0.1, enter="pop", dur_in=0.2)
    R.add(cut("sprinter", width=420), 270, 920, w(k, "System") - 0.1, enter=("slide", "left"), dist=600)
    R.add(box(380, 150, "SYSTEM 1", 60, kind="display", sub="fast · instinctive", sub_size=26), 270, 1230,
          w(k, "fast") - 0.1, enter="pop", dur_in=0.2)
    R.add(cut("thinker", height=380), 810, 930, w(k, "System", 2) - 0.1, enter=("slide", "right"), dist=600)
    R.add(box(380, 150, "SYSTEM 2", 60, kind="display", sub="slow · deliberate", sub_size=26, bg=ACCENT, fg=WHITE,
              outline=ACCENT), 810, 1230, w(k, "slow") - 0.1, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 3 a classic LLM is pure System 1: token after token, no pause, no checking
    k = 3
    R.beat(k)
    R.add(text("CLASSIC LLM =", 100, INK), 540, 460, S(k) + 0.03, enter="stamp", dur_in=0.2)
    R.add(text("SYSTEM 1", 150, ACCENT), 540, 590, w(k, "System") - 0.1, enter="stamp", dur_in=0.2)
    R.add(cut("sprinter", width=400), 230, 900, w(k, "One") - 0.2, enter=("slide", "left"), dist=600)
    for i, tk in enumerate(["the", "ball", "is", "10", "cents"]):
        R.add(chip(tk, 40), 520 + (i % 3) * 170, 820 + (i // 3) * 120, w(k, "token") + 0.12 * i, enter="pop",
              dur_in=0.12, sfx="blip")
    R.add(stamp("NO PAUSE · NO CHECKING", 50, rot=-6), 540, 1200, w(k, "pause") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 840))

    # 4 reasoning models write thinking tokens: try, check, backtrack, try again
    k = 4
    R.beat(k, "kraft")
    R.add(text("REASONING MODELS", 104, INK), 540, 450, S(k) + 0.03, enter="stamp", dur_in=0.2)
    term = R.add(terminal(960, 600, "thinking tokens"), 540, 900, w(k, "thinking") - 0.3, enter="drop", dur_in=0.2)
    R.typed("<think>\ntry: ball = 10¢ -> bat = $1.10\n     total = $1.20  X", -440, -210, w(k, "try"), 1.0, size=32,
            color=WHITE, parent=term)
    R.typed("backtrack...\ntry: ball = 5¢ -> bat = $1.05\n     total = $1.10  OK\n</think>  answer: 5¢", -440, 10,
            w(k, "backtrack") - 0.1, 1.4, size=32, color=(110, 210, 120), parent=term)
    R.end(k, (1.0, 1.05, 540, 860))

    # 5 o1 + R1 made it mainstream: RL on checkable answers -> thinking longer gets more right
    k = 5
    R.beat(k)
    R.add(chip("OpenAI o1 · 2024", 34), 290, 470, w(k, "o1") - 0.1, enter="pop", dur_in=0.2)
    R.add(chip("DeepSeek R1 · 2025", 34), 790, 470, w(k, "R1") - 0.1, enter="pop", dur_in=0.2)
    R.add(label("REINFORCEMENT LEARNING", 36, WHITE, INK), 540, 610, w(k, "reinforcement") - 0.1, enter="pop", dur_in=0.2)
    for i, (s, cue) in enumerate([("math", "math"), ("code", "code")]):
        R.add(chip(s, 44, WHITE, ACCENT, outline=ACCENT), 400 + i * 280, 730, w(k, cue) - 0.05, enter="pop", dur_in=0.2)
    R.add(mono("problems with checkable answers", 26), 540, 820, w(k, "checkable"), enter="fade", dur_in=0.2, sfx=False)
    R.add(rising(), 540, 1070, w(k, "longer") - 0.4, enter="wipe", dur_in=0.6)
    R.add(mono("ILLUSTRATIVE", 20), 860, 1240, w(k, "longer"), enter="fade", dur_in=0.2, sfx=False)
    R.end(k, (1.0, 1.05, 540, 860))

    # 6 the cost: thousands of thinking tokens for one line
    k = 6
    R.beat(k)
    R.add(text("THE COST", 140, INK), 540, 470, S(k) + 0.03, enter="stamp", dur_in=0.2)
    R.counter(["0", "200", "800", "2,000", "4,000+"], 360, 760, w(k, "thousands") - 0.4, 0.8, size=140, color=INK,
              last_color=ACCENT)
    R.add(mono("thinking tokens", 30), 360, 870, w(k, "thousands"), enter="fade", dur_in=0.2, sfx=False)
    R.add(text("→", 120, INK, kind="sans"), 690, 760, w(k, "giving") - 0.1, enter="fade", dur_in=0.15)
    R.add(chip("1 line", 50, WHITE, ACCENT, outline=ACCENT), 880, 760, w(k, "line") - 0.1, enter="pop", dur_in=0.2)
    R.add(label("MORE TOKENS · MORE TIME", 36, WHITE, INK), 540, 1050, w(k, "time") - 0.1, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 7 when to use which
    k = 7
    R.beat(k)
    R.add(cut("thinker", height=360), 270, 640, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(label("THINK: math · code · planning", 30, WHITE, ACCENT), 270, 880, w(k, "thinking") - 0.05, enter="pop",
          dur_in=0.2)
    R.add(cut("sprinter", width=360), 810, 640, w(k, "quick") - 0.15, enter="pop", dur_in=0.2)
    R.add(label("SYSTEM 1: quick rewrites", 30, WHITE, INK), 810, 880, w(k, "rewrite") - 0.05, enter="pop", dur_in=0.2)
    R.add(stamp("PICK THE BRAIN FOR THE JOB", 46, rot=-5), 540, 1120, w(k, "plenty") - 0.2, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    R.teaser(8, "teacher", "HOW A GIANT AI TEACHES A TINY ONE", prop_h=430, rot=0)
    return R.finish(drops=[S(2), S(5)], calm=[(S(4), R.E(4))])


if __name__ == "__main__":
    print(len(build().layers))
