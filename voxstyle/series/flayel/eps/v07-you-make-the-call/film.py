"""THE VISION 07: you make the call. The decision quoted is from Flayel's own context (MCP key decisions); the
'opposite suggestion' chat is ILLUSTRATIVE (labelled)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402

SHOT = os.path.join(kit.ROOT, "flayel-videos", "2026-11-14", "motion", "public", "shots", "app-brain-decisions.png")


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: ten options in ten seconds
    k = 1
    R.beat(k, "accent")
    R.add(text("AI GIVES YOU", 120, WHITE), 540, 450, 0, depth=0.8, boil=0.2)
    for i in range(10):
        R.add(chip(f"option {i + 1}", 34), 170 + (i % 3) * 370, 640 + (i // 3) * 120, 0.2 + 0.07 * i, enter="pop",
              dur_in=0.15, rot=(-4, 3, -2)[i % 3])
    R.add(stamp("IN 10 SECONDS", 84, rot=-6, color=WHITE), 540, 1230, w(k, "seconds") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 860))

    # 2 it won't tell you which one you believe in
    k = 2
    R.beat(k)
    for i in range(6):
        R.add(chip(f"option {i + 1}", 34, (150, 150, 150), (236, 232, 222), outline=(170, 170, 170)),
              300 + (i % 2) * 480, 520 + (i // 2) * 130, S(k) + 0.03, sfx=False, boil=0.1)
    R.add(text("WHICH ONE DO\nYOU BELIEVE IN?", 104, INK, spacing=0), 540, 1050, w(k, "believe") - 0.4, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 that call is yours: the founder decides
    k = 3
    R.beat(k)
    R.add(cut("chessking", height=600), 300, 800, S(k) + 0.03, enter="pop", dur_in=0.25, rot=-3)
    R.add(text("YOUR\nCALL.", 160, INK, spacing=0), 760, 700, w(k, "call") - 0.1, enter="stamp", dur_in=0.22)
    R.add(stamp("THE FOUNDER DECIDES", 64, rot=-6), 620, 1140, w(k, "decides") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 4 THE TURN: Flayel writes your calls down as decisions (real Project Brain)
    k = 4
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=600, height=380)
    R.add(ui(None, 940, crop=(0.21, 0.0, 0.79, 0.62), path=SHOT), 540, 760, t2 - 0.3, enter="drop", dur_in=0.25,
          sfx="paper", rot=-1)
    R.add(chip("DECISIONS", 54, WHITE, ACCENT, kind="bold", outline=ACCENT), 540, 1160, max(t2, w(k, "decisions") - 0.1),
          enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.04, 540, 820))

    # 5 a real decision from Flayel's own memory
    k = 5
    R.beat(k)
    R.add(label("A REAL DECISION IN FLAYEL'S OWN MEMORY", 30, WHITE, INK), 540, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    card = R.add(panel(920, 420, WHITE, seed=95), 540, 760, S(k) + 0.1, enter="drop", dur_in=0.22, sfx="paper", rot=-1)
    R.add(L.text_img("DECIDED:", L.font("mono", 30), ACCENT + (255,), pad=0), -330, -150, S(k) + 0.2, parent=card,
          boil=0, sfx=False)
    R.typed("The browser gets no\nconfiguration. Everything\ngoes through the server.", -400, -100, w(k, "browser") - 0.2,
            we(k, "server") - w(k, "browser") + 0.2, size=52, kind="display", parent=card)
    R.end(k, (1.0, 1.05, 540, 780))

    # 6 next time an AI suggests the opposite, it already knows
    k = 6
    R.beat(k)
    bub = R.add(panel(860, 220, WHITE, seed=97), 540, 560, S(k) + 0.03, enter="drop", dur_in=0.22, sfx="paper", rot=1)
    R.typed("AI: \"Let's put the API key\nin the browser config?\"", -380, -60, S(k) + 0.15, 0.9, size=42, parent=bub)
    R.add(L.text_img("ILLUSTRATIVE", L.font("mono", 24), INK + (255,), pad=0), 540, 710, S(k) + 0.3, enter="fade",
          dur_in=0.3, sfx=False)
    R.add(kit.bird(200), 540, 900, w(k, "already") - 0.3, enter="pop", dur_in=0.22)
    R.add(stamp("ALREADY DECIDED", 76, rot=-6), 540, 1130, w(k, "decided") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 780))

    # 7 let AI advise; you make the call
    k = 7
    R.beat(k, "accent")
    R.add(text("LET AI ADVISE.", 140, WHITE), 540, 600, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(text("YOU MAKE\nTHE CALL.", 150, INK, spacing=0), 540, 880, w(k, "You") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))
    return R.finish(drops=[S(4)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
