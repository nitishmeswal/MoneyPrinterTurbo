"""TOKEN BY TOKEN, day 18 (UNDER THE HOOD): mixture of experts. DeepSeek-V3 technical report (Dec 2024): 671B total
parameters, 37B activated per token. MoE examples on screen: DeepSeek-V3, Mixtral, Qwen3 MoE, Llama 4."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, text  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

GRID = [(250 + (i % 4) * 195, 640 + (i // 4) * 150) for i in range(16)]   # 16 experts, 4x4
LIT = (5, 10)


def lit_grid(n=671, lit=37, cols=29, cell=18, gap=5, seed=2):
    on = set(random.Random(seed).sample(range(n), lit))
    rows = (n + cols - 1) // cols
    im = Image.new("RGBA", (cols * (cell + gap) + gap, rows * (cell + gap) + gap))
    d = ImageDraw.Draw(im)
    for i in range(n):
        r, c = divmod(i, cols)
        x, y = gap + c * (cell + gap), gap + r * (cell + gap)
        d.rounded_rectangle((x, y, x + cell, y + cell), radius=4,
                            fill=(ACCENT if i in on else (90, 96, 120)) + (255,))
    return im


def experts(R, t0, lit=(), dim=False, sfx=True, stagger=0.04):
    for i, (x, y) in enumerate(GRID):
        on = i in lit
        bg = ACCENT if on else ((214, 208, 196) if dim else WHITE)
        R.add(box(170, 110, f"E{i + 1}", 44, kind="display", bg=bg, fg=WHITE if on else INK,
                  outline=ACCENT if on else ((170, 162, 150) if dim else INK)), x, y, t0 + stagger * i,
              enter="pop" if sfx else "cut", dur_in=0.15, sfx=sfx and i % 4 == 0 and "pop")


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: 671 billion parameters, only 37 billion used per token
    k = 1
    R.beat(k, "ink")
    R.add(text("671 BILLION", 150, WHITE), 540, 450, 0, boil=0.2)
    R.add(label("DEEPSEEK V3 · PARAMETERS", 32, INK, WHITE), 540, 570, 0)
    R.add(lit_grid(), 540, 900, 0)
    R.add(text("ONLY 37B PER TOKEN", 100, ACCENT), 540, 1210, w(k, "thirty-seven") - 0.1, enter="stamp", dur_in=0.2)
    R.add(stamp("HOW?", 90, rot=-8, color=WHITE), 860, 1080, w(k, "How") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 880))

    # 2 mixture of experts: one giant feed-forward block -> many smaller experts
    k = 2
    R.beat(k)
    R.add(text("MIXTURE OF EXPERTS", 104, ACCENT), 540, 450, S(k) + 0.03, enter="stamp", dur_in=0.2)
    R.add(box(780, 560, "ONE GIANT\nFEED-FORWARD\nBLOCK", 80, kind="display"), 540, 860, w(k, "giant") - 0.1,
          enter="drop", dur_in=0.2, t1=w(k, "smaller") - 0.1, exit="fade", dur_out=0.15)
    experts(R, w(k, "smaller"))
    R.add(label("= EXPERTS", 40, WHITE, INK), 540, 1260, w(k, "experts", 2) - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 3 a tiny router sends each token to a few experts - like a switchboard operator
    k = 3
    R.beat(k)
    experts(R, S(k), sfx=False)
    R.add(chip("token", 44, WHITE, INK), 160, 470, w(k, "token") - 0.1, enter="pop", dur_in=0.2)
    R.add(box(260, 110, "ROUTER", 50, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 470, 470,
          w(k, "router") - 0.1, enter="stamp", dur_in=0.2)
    R.add(kit.arrow(60, 0, color=INK, head=20, width=6), 300, 470, w(k, "looks"), enter="wipe", dur_in=0.15)
    for i in LIT:
        R.add(box(170, 110, f"E{i + 1}", 44, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), *GRID[i],
              w(k, "few") + 0.1 * (i == LIT[1]), enter="stamp", dur_in=0.15)
    R.add(cut("switchboard", height=260), 900, 470, w(k, "switchboard") - 0.25, enter=("slide", "right"), dist=500)
    R.add(label("LIKE A SWITCHBOARD OPERATOR", 30, WHITE, INK), 540, 1250, w(k, "switchboard"), enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 840))

    # 4 the rest sit idle: knowledge of a huge model, compute of a small one
    k = 4
    R.beat(k)
    experts(R, w(k, "idle") - 0.2, lit=LIT, dim=True, sfx=False)
    R.add(label("14 OF 16: IDLE (FOR THIS TOKEN)", 30, WHITE, INK), 540, 470, w(k, "idle"), enter="pop", dur_in=0.2)
    R.add(box(440, 130, "KNOWLEDGE: HUGE", 40, kind="display"), 280, 1250, w(k, "knowledge") - 0.1, enter="pop",
          dur_in=0.2)
    R.add(box(440, 130, "COMPUTE: SMALL", 40, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 800, 1250,
          w(k, "compute") - 0.1, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 5 not neat specialists - they split work in ways humans can barely read
    k = 5
    R.beat(k)
    R.add(text("NOT NEAT SPECIALISTS", 96, INK), 540, 460, w(k, "specialists") - 0.15, enter="stamp", dur_in=0.2)
    for i, (s, cue) in enumerate([("\"the math one\"", "math"), ("\"the French one\"", "French")]):
        R.add(chip(s, 48), 540, 640 + i * 150, w(k, cue) - 0.1, enter="pop", dur_in=0.2)
        R.add(L.scribble_line(480, width=12, seed=5 + i), 540, 640 + i * 150, w(k, cue) + 0.3, enter="wipe", dur_in=0.2,
              boil=0)
    rnd = random.Random(7)
    sc = Image.new("RGBA", (860, 300))
    d = ImageDraw.Draw(sc)
    for _ in range(26):
        pts = [(rnd.uniform(10, 850), rnd.uniform(10, 290)) for _ in range(4)]
        d.line(pts, fill=(ACCENT if rnd.random() < 0.3 else INK) + (160,), width=4, joint="curve")
    R.add(sc, 540, 1080, w(k, "split") - 0.1, enter="wipe", dur_in=0.6)
    R.add(label("HUMANS CAN BARELY READ IT", 32, WHITE, INK), 540, 1260, w(k, "barely") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 6 the catch: every expert still sits in memory - cheap to run, heavy to host
    k = 6
    R.beat(k)
    R.add(label("THE CATCH", 38, WHITE, ACCENT), 540, 450, w(k, "catch") - 0.1, enter="pop", dur_in=0.2)
    mem = R.add(panel(880, 640, (226, 232, 252), seed=6, torn=False), 540, 880, w(k, "memory") - 0.4, enter="drop",
                dur_in=0.2, sfx="paper")
    R.add(L.text_img("MEMORY", L.font("display", 50), ACCENT + (255,), pad=0), 0, -270, w(k, "memory") - 0.3, parent=mem,
          sfx=False)
    experts(R, w(k, "memory") - 0.3, sfx=False, stagger=0.02)
    R.add(chip("cheap to run", 40, WHITE, ACCENT, outline=ACCENT), 300, 1270, w(k, "Cheap") - 0.05, enter="pop", dur_in=0.2)
    R.add(chip("heavy to host", 40, WHITE, INK), 780, 1270, w(k, "heavy") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 7 so many frontier open models are MoE: more brain per unit of compute
    k = 7
    R.beat(k)
    R.add(text("FRONTIER OPEN\nMODELS = MoE", 110, INK, spacing=0), 540, 540, w(k, "frontier") - 0.1, enter="stamp",
          dur_in=0.2)
    for i, s in enumerate(["DeepSeek V3", "Mixtral", "Qwen3 MoE", "Llama 4"]):
        R.add(chip(s, 42), 290 + (i % 2) * 500, 790 + (i // 2) * 120, w(k, "mixtures") - 0.1 + 0.1 * i, enter="pop",
              dur_in=0.18)
    R.add(stamp("MORE BRAIN PER UNIT OF COMPUTE", 44, rot=-5), 540, 1150, w(k, "brain") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 840))

    R.teaser(8, "robotarm", "WHEN AI STOPS TALKING AND STARTS DOING", prop_h=420, rot=0)
    return R.finish(drops=[S(2), S(6)])


if __name__ == "__main__":
    print(len(build().layers))
