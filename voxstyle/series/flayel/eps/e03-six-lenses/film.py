"""FLAYEL, EXPLAINED 03: six ways to think (memory personalities, taglines from flayel-api personalities.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402


def lens(R, k, t0, t_end, prop, name, line, cue, left=True, prop_h=420, n=1):
    """One personality: prop + name card + typed tagline, alternating sides."""
    w = R.w
    px, tx = (300, 700) if left else (780, 380)
    R.add(label(f"PERSONALITY {n}/6", 30, WHITE, ACCENT), 540, 420, t0 + 0.02, enter="pop", dur_in=0.2,
          t1=t_end - 0.05 if t_end else None, exit="fade" if t_end else None, dur_out=0.05)
    R.add(cut(prop, height=prop_h), px, 720, t0 + 0.05, enter=("slide", "left" if left else "right"), dist=800,
          dur_in=0.3, rot=-5 if left else 5, t1=t_end, exit="fade" if t_end else None, dur_out=0.1)
    R.add(text(name, 112, INK), tx, 690, w(k, cue) - 0.1, enter="stamp", dur_in=0.22,
          t1=t_end, exit="fade" if t_end else None, dur_out=0.1)
    card = R.add(panel(900, 250, WHITE, seed=k + n), 540, 1100, w(k, cue) + 0.05, enter="drop", dur_in=0.22, sfx="paper",
                 rot=-1, t1=t_end, exit="fade" if t_end else None, dur_out=0.1)
    R.typed(line, -410, -80, w(k, cue) + 0.2, 1.6, size=40, parent=card)


def build():
    R = Reel(__file__)
    w, we, S, E = R.w, R.we, R.S, R.E

    # 1 HOOK: cofounder or accountant?
    k = 1
    R.beat(k, "accent")
    R.add(text("HOW SHOULD AN AI\nTHINK ABOUT\nYOUR PROJECT?", 96, WHITE, spacing=4), 540, 520, 0, depth=0.8, boil=0.2)
    R.add(box(440, 200, "COFOUNDER?", 70, kind="display"), 300, 920, w(k, "cofounder") - 0.1, enter="pop",
          dur_in=0.25, rot=-5)
    R.add(box(440, 200, "ACCOUNTANT?", 70, kind="display"), 780, 1060, w(k, "accountant") - 0.1, enter="pop",
          dur_in=0.25, rot=4)
    R.add(stamp("OR", 90, rot=-8, color=WHITE), 300, 1200, w(k, "or") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 THE TURN: bird, then "you pick" on the real personality step
    k = 2
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=720, height=440)
    R.add(ui("personality", 880, crop=(0.0, 0.0, 1.0, 0.72)), 540, 820, t2 - 0.25, enter="drop", dur_in=0.25,
          sfx="paper", rot=-1)
    R.add(stamp("YOU PICK", 100, rot=-7), 540, 1230, max(w(k, "pick"), t2) - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.04, 540, 820))

    # 3-5 one personality per beat
    lens(R, 3, S(3), None, "rocket", "THE\nLAUNCHER", "Small. Shipping.\nFlags anything that delays\nyour first sale.",
         "Launcher", left=True, n=1)
    R.beat(3)
    R.end(3, (1.0, 1.05, 540, 820))
    R.beat(4)
    lens(R, 4, S(4), None, "compass", "THE\nEXPLORER", "Protects your momentum.\nSays when an experiment\ngets real interest.",
         "Explorer", left=False, n=2, prop_h=380)
    R.end(4, (1.0, 1.05, 540, 820))
    R.beat(5)
    lens(R, 5, S(5), None, "seedling", "THE\nGROWER", "Keep customers longer?\nOr earn more from each one?",
         "Grower", left=True, n=3)
    R.end(5, (1.0, 1.05, 540, 820))

    # 6 Scaler, then Artisan, in one beat
    k = 6
    R.beat(k)
    t_sw = w(k, "Artisan") - 0.25
    lens(R, k, S(k), t_sw, "skyscraper", "THE\nSCALER", "What would make this\nten times bigger?", "Scaler", left=False,
         n=4, prop_h=470)
    lens(R, k, t_sw, None, "chisel", "THE\nARTISAN", "Hunts the rough edges\nthat cost trust.", "Artisan", left=True,
         n=5, prop_h=300)
    R.end(k, (1.0, 1.05, 540, 820))

    # 7 Operator
    k = 7
    R.beat(k)
    lens(R, k, S(k), None, "gears", "THE\nOPERATOR", "Finds the work you repeat\nfor every client: the part\nto automate.",
         "Operator", left=False, n=6, prop_h=380)
    R.end(k, (1.0, 1.05, 540, 820))

    # 8 same project, six lenses
    k = 8
    R.beat(k, "accent")
    R.add(box(420, 200, "YOUR\nPROJECT", 60, kind="display"), 540, 820, S(k) + 0.02, enter="pop", dur_in=0.25)
    props = [("rocket", 200, 520), ("compass", 540, 470), ("seedling", 880, 520), ("skyscraper", 180, 820),
             ("chisel", 540, 1040), ("gears", 900, 820)]
    for i, (p, x, y) in enumerate(props):
        R.add(cut(p, height=200 if p not in ("chisel",) else 130), x, y, w(k, "Six") + 0.07 * i, enter="pop",
              dur_in=0.2, rot=(-6, 4, -3, 5, -4, 6)[i])
    R.add(text("SIX LENSES", 120, WHITE), 540, 1370 - 120, w(k, "lenses") - 0.1, enter="stamp", dur_in=0.2,
          t1=w(k, "choose") - 0.1, exit="fade", dur_out=0.1)
    R.add(stamp("YOU CHOOSE", 90, rot=-6, color=WHITE), 540, 1250, w(k, "choose") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))
    return R.finish(drops=[S(2), S(8)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
