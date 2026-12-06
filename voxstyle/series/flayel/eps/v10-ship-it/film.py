"""THE VISION 10: present it to the world (the series closer). The MCP line is the real call used to plan it;
27 = 17 FLAYEL, EXPLAINED reels + 10 THE VISION reels."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: AI is getting better, and scarier
    k = 1
    R.beat(k, "accent")
    R.add(cut("robotarm", height=560), 540, 760, 0, depth=1.0, rot=-3)
    R.add(stamp("BETTER", 100, rot=-8, color=WHITE), 300, 1150, w(k, "better") - 0.05, enter="stamp", dur_in=0.2)
    R.add(stamp("SCARIER", 100, rot=6, color=INK), 780, 1200, w(k, "scarier") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 the race keeps going: you don't need to win it
    k = 2
    R.beat(k)
    for i in range(3):
        R.add(box(360, 130, f"MODEL {i + 1}", 60, kind="display"), 240, 520 + i * 170, S(k) + 0.05 * i,
              enter=("slide", "left"), dist=600, dur_in=0.25, drift=(160 + 40 * i, 0))
    R.add(text("THE RACE\nKEEPS GOING", 100, INK, spacing=0), 540, 1050, w(k, "race") - 0.1, enter="fade", dur_in=0.2)
    R.add(stamp("NOT YOUR RACE", 84, rot=-6), 540, 1250, w(k, "win") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.04, 540, 860))

    # 3 your job: a vision worth building and the guts to ship it
    k = 3
    R.beat(k)
    R.add(label("YOUR JOB: THE PART NO MODEL HAS", 32, WHITE, INK), 540, 430, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(cut("telescope", height=400), 260, 760, S(k) + 0.2, enter="pop", dur_in=0.25, rot=-4)
    R.add(text("A VISION\nWORTH BUILDING", 80, INK, spacing=0), 720, 740, w(k, "vision") - 0.1, enter="stamp",
          dur_in=0.22)
    R.add(cut("rocket", height=380), 820, 1110, w(k, "guts") - 0.3, enter="pop", dur_in=0.25, rot=8)
    R.add(text("THE GUTS\nTO SHIP IT", 80, ACCENT, spacing=0), 360, 1110, w(k, "guts") - 0.1, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 4 THE TURN: Flayel holds the vision; the best AI of the day builds it with you
    k = 4
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=560, height=380)
    R.add(text("FLAYEL HOLDS\nTHE VISION", 120, INK, spacing=0), 540, 620, t2 - 0.35, enter="stamp", dur_in=0.22)
    R.add(box(440, 170, "YOUR VISION", 64, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 270, 950,
          max(t2 - 0.3, w(k, "vision") - 0.1), enter="pop", dur_in=0.2)
    R.add(kit.arrow(80, 0, color=INK), 540, 950, max(t2, w(k, "best") - 0.1), enter="wipe", dur_in=0.2)
    R.add(box(440, 170, "TODAY'S BEST AI", 64, kind="display", bg=INK, fg=WHITE, outline=INK), 810, 950,
          max(t2 + 0.1, w(k, "best") - 0.05), enter="pop", dur_in=0.2)
    R.add(stamp("BUILT WITH YOU", 80, rot=-6), 540, 1180, max(t2 + 0.4, w(k, "with") - 0.05), enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.04, 540, 900))

    # 5 this whole series was made that way
    k = 5
    R.beat(k)
    R.add(label("THIS SERIES WAS MADE THAT WAY", 34, WHITE, INK), 540, 440, S(k) + 0.03, enter="pop", dur_in=0.2)
    t = R.add(kit.terminal(940, 300, "claude code · flayel mcp"), 540, 680, S(k) + 0.1, enter="drop", dur_in=0.22,
              sfx="paper", rot=-1)
    R.typed("> get_project_context Flayel\n  vision · stack · decisions ...", -420, -60, w(k, "read") - 0.4, 0.9, size=36,
            color=(120, 214, 140), parent=t)
    R.counter(["1", "9", "17", "27"], 540, 1030, w(k, "videos") - 0.4, 0.5, size=200, color=INK, last_color=ACCENT)
    R.add(label("REELS, FROM ONE FOUNDER'S FLAYEL", 32, WHITE, ACCENT), 540, 1200, w(k, "videos"), enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 now it's out in the world, where ideas count
    k = 6
    R.beat(k)
    R.add(cut("globe", height=500), 380, 760, S(k) + 0.03, enter="pop", dur_in=0.25, rot=4)
    R.add(cut("megaphone", width=420), 780, 640, w(k, "world") - 0.3, enter="pop", dur_in=0.22, rot=-10)
    R.add(stamp("OUT IN THE WORLD", 84, rot=-6), 540, 1150, w(k, "world") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 7 models change, your vision stays, ship it
    k = 7
    R.beat(k, "accent")
    R.add(text("MODELS CHANGE.", 130, WHITE), 540, 520, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(text("YOUR VISION STAYS.", 110, INK), 540, 700, w(k, "vision") - 0.1, enter="stamp", dur_in=0.22)
    R.add(stamp("SHIP IT.", 170, rot=-6, color=WHITE), 540, 980, w(k, "Ship") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 780))
    return R.finish(drops=[S(4), S(7)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
