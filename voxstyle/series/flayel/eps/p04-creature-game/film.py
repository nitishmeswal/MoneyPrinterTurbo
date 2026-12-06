"""In Flayel: MISCRITS X DRAGON VILLAGE (the creature-collecting game). All creature art is the real v2 art
(wildbound-art/out_v2/cut), kept in colour. Counts + rerolls from the project's Flayel session (2026-11-23)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402
from PIL import Image  # noqa: E402

ART = os.path.join(kit.ROOT, "wildbound-art", "out_v2")
ELEMENTS = [("PYRE", "kindlet"), ("GROVE", "mossling"), ("ABYSS", "brinny"), ("STORM", "lynxlet"),
            ("UMBRA", "gloomoth"), ("LUMEN", "halopup")]


def mon(name, form, height):
    im = Image.open(os.path.join(ART, "cut", f"creature__{name}__{form}.png")).convert("RGBA")
    im = im.crop(im.getbbox())
    im = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
    return L.sticker(im, border=7, shadow=(5, 8), blur=7)


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: 108 creatures x 4 forms = 432 drawings
    k = 1
    R.beat(k, "accent")
    grid = ["kindlet", "mossling", "brinny", "lynxlet", "gloomoth", "halopup", "cokemole", "ampite", "lumibug"]
    for i, n in enumerate(grid):
        R.add(mon(n, 3, 200), 200 + (i % 3) * 340, 560 + (i // 3) * 230, 0.05 * i, enter="pop", dur_in=0.2,
              rot=(-4, 3, -2)[i % 3], depth=1.0)
    R.counter(["12", "54", "108"], 300, 1230, 0.1, w(k, "creatures") - 0.1, size=130, color=WHITE, last_color=WHITE)
    R.add(text("× 4", 120, INK), 600, 1230, w(k, "Four") - 0.05, enter="pop", dur_in=0.2)
    R.add(stamp("= 432", 96, rot=-6, color=WHITE), 830, 1240, w(k, "thirty-two") - 0.3, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 860))

    # 2 THE TURN: the art for MiscritsXdragonvillage, tracked in Flayel
    k = 2
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=560, height=360)
    R.add(text("MISCRITS X\nDRAGON VILLAGE", 120, INK, spacing=0), 540, 640, max(t2 - 0.35, w(k, "art") - 0.1),
          enter="stamp", dur_in=0.22)
    R.add(cut("gamepad", width=420), 540, 950, max(t2, w(k, "creature-collecting") - 0.2), enter="pop", dur_in=0.22,
          rot=-6)
    R.add(label("A CREATURE-COLLECTING GAME", 34, WHITE, ACCENT), 540, 1160, max(t2 + 0.1, w(k, "game") - 0.1),
          enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 880))

    # 3 three starters, explore/collect/evolve, six elements
    k = 3
    R.beat(k)
    R.add(label("YOU START WITH 3", 34, WHITE, INK), 540, 410, w(k, "three") - 0.2, enter="pop", dur_in=0.2)
    for i, n in enumerate(["kindlet", "mossling", "brinny"]):
        R.add(mon(n, 1, 190), 220 + i * 320, 560, w(k, "three") + 0.08 * i, enter="pop", dur_in=0.2)
    for i in range(4):
        R.add(mon("lynxlet", i + 1, 150 + i * 30), 150 + i * 255, 860, w(k, "evolve") - 0.25 + 0.12 * i, enter="pop",
              dur_in=0.2)
        if i < 3:
            R.add(kit.arrow(44, 0, color=INK, width=7, head=20), 280 + i * 255, 860, w(k, "evolve") - 0.2 + 0.12 * i,
                  enter="fade", dur_in=0.12)
    R.add(label("EVOLVE", 30, WHITE, ACCENT), 540, 1010, w(k, "evolve"), enter="pop", dur_in=0.2)
    for i, (el, _) in enumerate(ELEMENTS):
        R.add(chip(el, 32, WHITE if i % 2 == 0 else INK, ACCENT if i % 2 == 0 else WHITE, kind="bold",
                   outline=ACCENT if i % 2 == 0 else INK), 140 + (i % 3) * 400, 1130 + (i // 3) * 95,
              w(k, "six") + 0.07 * i, enter="pop", dur_in=0.18)
    R.end(k, (1.0, 1.04, 540, 840))

    # 4 every creature redrawn from its own lore (the real cokemole brief)
    k = 4
    R.beat(k)
    card = R.add(panel(900, 330, WHITE, seed=51), 540, 520, S(k) + 0.03, enter="drop", dur_in=0.22, sfx="paper", rot=-1)
    R.add(L.text_img("briefs/cokemole.json", L.font("mono", 26), ACCENT + (255,), pad=0), -230, -120, S(k) + 0.1,
          parent=card, boil=0, sfx=False)
    R.typed("\"clearly a mole: no visible ears,\na long snout whose tip is a star\nof small tendrils glowing\nember-orange...\"",
            -400, -80, w(k, "lore") - 0.3, 1.4, size=34, parent=card)
    R.add(mon("cokemole", 4, 380), 540, 990, w(k, "glossy") - 0.3, enter="pop", dur_in=0.25)
    R.add(label("GLOSSY FLASH-ERA STYLE", 32, WHITE, INK), 540, 1240, w(k, "Flash-era") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 5 drift fixed: body-aware prompts, 48 forms rerolled (real reroll sheet)
    k = 5
    R.beat(k)
    R.add(label("WHEN THE ART DRIFTED", 34, WHITE, INK), 540, 410, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(kit.photo(None, 520, seed=53, path=os.path.join(ART, "sheets", "v2_rerolls_a.png"), crop=(0, 0, 1, 0.5)),
          540, 800, S(k) + 0.1, enter="drop", dur_in=0.22, sfx="paper", rot=-2)
    R.add(chip("plants -> muscle men?", 36), 540, 1130, w(k, "plants") - 0.05, enter="pop", dur_in=0.2)
    R.add(label("BODY-AWARE PROMPTS", 34, WHITE, ACCENT), 300, 1240, w(k, "bodies") - 0.1, enter="pop", dur_in=0.2)
    R.add(stamp("48 REROLLED", 76, rot=-7), 790, 1250, w(k, "rerolled") - 0.2, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 next step: approve the sheets, the new art goes into the game
    k = 6
    R.beat(k, "accent")
    R.add(label("NEXT STEP IN FLAYEL", 40, ACCENT, WHITE), 540, 440, S(k) + 0.02, enter="pop", dur_in=0.2)
    for i, (el, n) in enumerate(ELEMENTS):
        R.add(mon(n, 4, 210), 200 + (i % 3) * 340, 680 + (i // 3) * 260, w(k, "approves") - 0.3 + 0.07 * i,
              enter="pop", dur_in=0.2, rot=(-4, 3, -2)[i % 3])
    R.add(stamp("APPROVE -> INTO THE GAME", 60, rot=-5, color=WHITE), 540, 1240, w(k, "game") - 0.3, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))
    return R.finish(drops=[S(2)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
