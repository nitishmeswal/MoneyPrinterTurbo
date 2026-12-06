"""FLAYEL, EXPLAINED 11: one builder's Flayel (the founder's real account via MCP, 2026-11-28: 7 projects,
16 drafts, Ship Scores). Bridges into the project films p01-p06."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402

PROJECTS = [("Match Match", "building", 28), ("Flayel", "beta", 57), ("Skill repo", "idea", 18),
            ("gpu-rewards", "building", 27), ("Neondoku", "building", 6), ("Soundaero", "building", 10),
            ("MiscritsXdragonvillage", "building", 28)]


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: one builder's head, inside Flayel (real project list)
    k = 1
    R.beat(k, "accent")
    R.add(text("ONE BUILDER'S HEAD", 104, WHITE), 540, 430, 0, depth=0.8, boil=0.2)
    card = R.add(panel(940, 760, WHITE, seed=41, torn=False), 540, 900, 0.1, enter="drop", dur_in=0.25, sfx="paper",
                 rot=-1)
    R.add(L.text_img("YOUR FLAYEL PROJECTS", L.font("mono", 30), ACCENT + (255,), pad=0), 0, -330, 0.2, parent=card,
          boil=0, sfx=False)
    for i, (n, st, sc) in enumerate(PROJECTS):
        y = -250 + i * 88
        R.add(L.text_img(n, L.font("bold", 36), INK + (255,), pad=0), -150, y, 0.35 + 0.12 * i, enter="fade",
              dur_in=0.15, parent=card, boil=0, sfx="key")
        R.add(L.text_img(f"{st}  {sc}", L.font("mono", 32), INK + (255,), pad=0), 330, y, 0.4 + 0.12 * i, enter="fade",
              dur_in=0.15, parent=card, boil=0, sfx=False)
    R.end(k, (1.0, 1.05, 540, 900))

    # 2 seven projects, sixteen drafts, mostly spoken
    k = 2
    R.beat(k)
    R.counter(["1", "3", "5", "7"], 290, 560, S(k) + 0.03, 0.4, size=260, color=INK, last_color=ACCENT)
    R.add(label("PROJECTS", 40, WHITE, INK), 290, 760, w(k, "projects") - 0.05, enter="pop", dur_in=0.2)
    R.counter(["4", "9", "13", "16"], 790, 560, w(k, "Sixteen") - 0.2, 0.4, size=260, color=INK, last_color=ACCENT)
    R.add(label("DRAFT IDEAS", 40, WHITE, INK), 790, 760, w(k, "draft"), enter="pop", dur_in=0.2)
    R.add(cut("microphone", height=360), 540, 1080, w(k, "spoken") - 0.2, enter="pop", dur_in=0.25, rot=-6)
    R.add(stamp("SPOKEN OUT LOUD", 64, rot=-6), 540, 1260, w(k, "loud") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 860))

    # 3 film studio, GPU network, creature game
    k = 3
    R.beat(k)
    rows = [("projector", "AN AI FILM STUDIO\nON ONE PC", "studio", 520), ("gpu", "A NETWORK FOR\nIDLE GPUS", "GPUs", 830),
            ("gamepad", "A CREATURE-\nCOLLECTING GAME", "creature", 1140)]
    for i, (prop, name, cue, y) in enumerate(rows):
        R.add(cut(prop, height=210 if prop != "gpu" else 170), 230 if i % 2 == 0 else 850, y, w(k, cue) - 0.15,
              enter="pop", dur_in=0.22, rot=(-5, 5, -3)[i])
        R.add(text(name, 72, INK, spacing=0), 640 if i % 2 == 0 else 420, y, w(k, cue) - 0.08,
              enter=("slide", "right" if i % 2 == 0 else "left"), dist=500, dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 4 neon sudoku, a bike designed by sound, a learning tool
    k = 4
    R.beat(k)
    neon = kit.dots(3, 3, cell=56, gap=10, color=(255, 80, 200), accent_n=3)
    rows = [(neon, "A NEON SUDOKU", "neon", 520), (cut("motorbike", width=320), "A BIKE DESIGNED\nBY ITS SOUND", "bike", 830),
            (kit.receipt(["LEARNING RECEIPT", "video direction", "GPU literacy", "product taste"], width=280, size=22),
             "A TOOL THAT SHOWS\nWHAT YOU LEARN", "tool", 1140)]
    for i, (img, name, cue, y) in enumerate(rows):
        R.add(img, 230 if i % 2 == 0 else 850, y, w(k, cue) - 0.15, enter="pop", dur_in=0.22, rot=(-5, 4, -3)[i])
        R.add(text(name, 72, INK, spacing=0), 640 if i % 2 == 0 else 420, y, w(k, cue) - 0.08,
              enter=("slide", "right" if i % 2 == 0 else "left"), dist=500, dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 5 THE TURN: and Flayel itself, Ship Score 57, tracked inside Flayel
    k = 5
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=640, height=400)
    R.add(text("AND FLAYEL\nITSELF", 130, INK, spacing=0), 540, 640, t2 - 0.35, enter="stamp", dur_in=0.22)
    R.counter(["0", "19", "38", "57"], 540, 980, max(t2 - 0.3, w(k, "Score") - 0.2), 0.5, size=240, color=INK,
              last_color=ACCENT)
    R.add(label("FLAYEL'S SHIP SCORE", 36, WHITE, INK), 540, 1160, max(t2, w(k, "Score")), enter="pop", dur_in=0.2)
    R.add(stamp("TRACKED IN ITSELF", 64, rot=-6), 540, 1290, max(t2 + 0.3, w(k, "tracked") - 0.05), enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.04, 540, 900))

    # 6 the founder's words
    k = 6
    R.beat(k)
    R.add(text("“", 300, ACCENT, kind="bold"), 170, 520, S(k) + 0.03, enter="pop", dur_in=0.2)
    card = R.add(panel(900, 460, WHITE, seed=45), 540, 830, S(k) + 0.1, enter="drop", dur_in=0.22, sfx="paper", rot=-1)
    R.typed("What's a better\ntestimonial to a product\nthan this?", -390, -150, w(k, "what's"),
            we(k, "this") - w(k, "what's") + 0.1, size=56, kind="display", parent=card)
    R.add(label("THE FOUNDER, NOV 2026", 30, WHITE, INK), 540, 1150, w(k, "founder's") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 7 next: we open the projects, one by one
    k = 7
    R.beat(k, "accent")
    names = ["Match Match", "gpu-rewards", "Skill repo", "Miscrits x Dragon Village", "Neondoku", "Soundaero"]
    for i, n in enumerate(names):
        R.add(chip(n, 40, INK, WHITE), 540, 470 + i * 120, S(k) + 0.05 + 0.1 * i, enter=("slide", "left" if i % 2 else
              "right"), dist=700, dur_in=0.22, rot=(-3, 2, -2, 3, -1, 2)[i])
    R.add(stamp("ONE BY ONE", 100, rot=-6, color=WHITE), 540, 1240, w(k, "one") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 860))
    return R.finish(drops=[S(5)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
