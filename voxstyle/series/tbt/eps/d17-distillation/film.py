"""TOKEN BY TOKEN, day 17 (EXPLAINED): how a giant AI teaches a tiny one (distillation).
Our model's name 'DeepSeek-V4-Pro-Qwen3.5-9B' (teacher + student); Hinton et al. 2015 soft targets; DeepSeek released
DeepSeek-R1-Distill-Qwen-7B (Jan 2025). Teacher/student odds on screen are ILLUSTRATIVE."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, text  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: the model's name is a family tree
    k = 1
    R.beat(k, "ink")
    R.add(text("THIS NAME IS A", 96, WHITE), 540, 440, 0, boil=0.2)
    R.add(text("FAMILY TREE", 150, ACCENT), 540, 570, 0, boil=0.2)
    parts = [("DeepSeek-V4-Pro", "DeepSeek", 540, 780), ("Qwen3.5", "Qwen", 330, 1020), ("9B", "9B", 760, 1020)]
    for s, cue, x, y in parts:
        R.add(chip(s, 56, INK, WHITE), x, y, w(k, cue) - 0.1, enter="pop", dur_in=0.2)
    R.add(kit.arrow(120, 225, color=WHITE), 430, 900, w(k, "Qwen") + 0.1, enter="fade", dur_in=0.15)
    R.add(kit.arrow(120, 315, color=WHITE), 650, 900, w(k, "9B") + 0.05, enter="fade", dur_in=0.15)
    R.add(mono("the model I ran (from its Hugging Face name)", 24, WHITE), 540, 1180, w(k, "family"), enter="fade",
          dur_in=0.2, sfx=False)
    R.end(k, (1.0, 1.06, 540, 820))

    # 2 Qwen 3.5 9B = the student (fits a gaming PC); DeepSeek = the teacher (giant-model lab)
    k = 2
    R.beat(k)
    R.add(cut("pupil", height=440), 260, 760, w(k, "student") - 0.2, enter=("slide", "left"), dist=600)
    R.add(label("STUDENT", 44, WHITE, ACCENT), 260, 1030, w(k, "student") - 0.05, enter="pop", dur_in=0.2)
    R.add(mono("Qwen 3.5 9B\nfits a gaming PC", 28), 260, 1150, w(k, "gaming") - 0.1, enter="fade", dur_in=0.2, sfx=False)
    R.add(cut("teacher", height=640), 790, 760, w(k, "teacher") - 0.2, enter=("slide", "right"), dist=600)
    R.add(label("TEACHER", 44, WHITE, INK), 790, 1130, w(k, "teacher") - 0.05, enter="pop", dur_in=0.2)
    R.add(mono("DeepSeek\nlab known for giant models", 26), 790, 1240, w(k, "giant") - 0.1, enter="fade", dur_in=0.2,
          sfx=False)
    R.end(k, (1.0, 1.05, 540, 840))

    # 3 distillation: teacher answers a mountain of questions; student copies - even its confidence per token
    k = 3
    R.beat(k)
    R.add(text("DISTILLATION", 130, ACCENT), 540, 450, w(k, "distillation") - 0.1, enter="stamp", dur_in=0.2)
    for i in range(6):
        R.add(panel(300, 90, WHITE, seed=40 + i), 300 + (i % 2) * 30, 760 - i * 22, w(k, "mountain") - 0.3 + 0.06 * i,
              enter="drop", dur_in=0.15, rot=(-4, 3, -2, 5, -3, 2)[i], sfx=i == 0 and "paper")
    R.add(label("TEACHER'S ANSWERS", 30, WHITE, INK), 310, 790, w(k, "mountain"), enter="pop", dur_in=0.2)
    R.add(kit.arrow(120, 0), 560, 640, w(k, "copy") - 0.1, enter="wipe", dur_in=0.2)
    R.add(label("STUDENT COPIES", 30, WHITE, ACCENT), 810, 640, w(k, "copy"), enter="pop", dur_in=0.2)
    R.add(label("+ THE TEACHER'S CONFIDENCE", 32, WHITE, INK), 540, 930, w(k, "confidence") - 0.2, enter="pop", dur_in=0.2)
    for j, (who, x) in enumerate((("teacher", 290), ("student", 790))):
        R.add(mono(who, 26), x, 1010, w(k, "confidence") + 0.1 * j, enter="fade", dur_in=0.15, sfx=False)
        for i, p in enumerate((0.7, 0.2, 0.1)):
            R.grow_bar(x - 200, 1070 + i * 70, 400, 40, p, w(k, "confidence") + 0.1 * j + 0.05 * i, dur=0.3,
                       color=ACCENT if j else INK)
    R.add(mono("ILLUSTRATIVE", 20), 540, 1280, w(k, "token"), enter="fade", dur_in=0.2, sfx=False)
    R.end(k, (1.0, 1.05, 540, 860))

    # 4 that's how small models got good so fast - DeepSeek released R1-Distill-Qwen-7B
    k = 4
    R.beat(k)
    R.add(text("HOW SMALL MODELS\nGOT GOOD SO FAST", 100, INK, spacing=0), 540, 560, S(k) + 0.03, enter="stamp", dur_in=0.2)
    R.add(chip("DeepSeek-R1-Distill-Qwen-7B", 46, WHITE, ACCENT, outline=ACCENT), 540, 880, w(k, "R1") - 0.15,
          enter="stamp", dur_in=0.2)
    R.add(label("RELEASED BY DEEPSEEK ITSELF", 32, WHITE, INK), 540, 1010, w(k, "released") - 0.05, enter="pop", dur_in=0.2)
    R.add(cut("gradcap", width=300), 540, 1200, w(k, "students") - 0.1, enter="pop", dur_in=0.2, rot=8)
    R.end(k, (1.0, 1.05, 540, 860))

    # 5 students copy style faster than skill
    k = 5
    R.beat(k)
    R.add(text("STYLE", 120, INK), 230, 560, w(k, "style") - 0.1, enter="stamp", dur_in=0.2)
    R.grow_bar(400, 560, 600, 60, 0.95, w(k, "style"), dur=0.5)
    R.add(text("SKILL", 120, INK), 230, 760, w(k, "skill") - 0.1, enter="stamp", dur_in=0.2)
    R.grow_bar(400, 760, 600, 60, 0.35, w(k, "skill"), dur=2.4, color=INK)
    R.add(label("SOUNDS LIKE THE TEACHER", 34, WHITE, ACCENT), 540, 980, w(k, "sound") - 0.05, enter="pop", dur_in=0.2)
    R.add(label("THINKS LIKE IT? NOT YET", 34, WHITE, INK), 540, 1100, w(k, "think") - 0.05, enter="pop", dur_in=0.2)
    R.add(mono("ILLUSTRATIVE", 20), 540, 1200, w(k, "sound"), enter="fade", dur_in=0.2, sfx=False)
    R.end(k, (1.0, 1.05, 540, 840))

    # 6 my test explained: the 9B student copied my example almost word for word
    k = 6
    R.beat(k, "kraft")
    R.add(label("MY TEST, EXPLAINED", 36, WHITE, INK), 540, 450, w(k, "test") - 0.1, enter="pop", dur_in=0.2)
    R.add(cut("kid", height=560), 540, 820, S(k) + 0.2, enter="pop", dur_in=0.22)
    R.add(text("99% COPIED", 130, ACCENT), 540, 1150, w(k, "copied"), enter="stamp", dur_in=0.2)
    R.add(label("LIKE A KID COPYING HOMEWORK", 32, WHITE, INK), 540, 1270, w(k, "kid") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 7 frontier power trickles down to your laptop - don't confuse the accent with the brain
    k = 7
    R.beat(k)
    R.add(cut("servers", height=420), 230, 650, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(kit.arrow(240, 0), 540, 700, w(k, "trickles") - 0.1, enter="wipe", dur_in=0.3)
    R.add(cut("laptop", width=360), 860, 720, w(k, "laptop") - 0.15, enter="pop", dur_in=0.2)
    R.add(text("THE ACCENT\nISN'T THE BRAIN", 110, INK, spacing=0), 540, 1080, w(k, "accent") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    R.teaser(8, "switchboard", "HOW A GIANT RUNS LIKE A SMALL ONE", prop_h=360, rot=0)
    return R.finish(drops=[S(3), S(6)])


if __name__ == "__main__":
    print(len(build().layers))
