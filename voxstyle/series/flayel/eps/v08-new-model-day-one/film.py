"""THE VISION 08: new model, day one (context block copy or MCP get_project_context - both real)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: a new model just dropped
    k = 1
    R.beat(k, "accent")
    R.add(box(700, 240, "NEW MODEL", 140, kind="display"), 540, 560, 0, depth=0.9, rot=-2)
    R.add(stamp("JUST DROPPED", 100, rot=-8, color=WHITE), 560, 800, w(k, "dropped") - 0.05, enter="stamp", dur_in=0.22)
    R.add(text("EVERYONE'S\nSWITCHING", 110, INK, spacing=0), 540, 1080, w(k, "switching") - 0.15, enter="fade",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 2 day one, usually: explain the whole project again
    k = 2
    R.beat(k)
    R.add(label("DAY ONE, USUALLY", 40, WHITE, INK), 540, 440, S(k) + 0.03, enter="pop", dur_in=0.2)
    ch = R.add(panel(880, 460, WHITE, seed=99), 540, 780, S(k) + 0.1, enter="drop", dur_in=0.22, sfx="paper", rot=-1)
    R.typed("So, my project is...\nthe stack is...\nwe decided last week...\nwhat broke was...\nwhere was I?", -390,
            -190, w(k, "explain") - 0.3, we(k, "again") - w(k, "explain") + 0.3, size=40, parent=ch)
    R.add(stamp("AGAIN", 120, rot=-8), 760, 1160, w(k, "again") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 THE TURN: with Flayel, day one is one step
    k = 3
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=600, height=400)
    R.add(text("ONE STEP.", 200, INK), 540, 760, max(t2 - 0.35, w(k, "step") - 0.1), enter="stamp", dur_in=0.22)
    R.add(label("WITH FLAYEL", 44, WHITE, ACCENT), 540, 960, max(t2 - 0.1, w(k, "Flayel") - 0.05), enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 860))

    # 4 paste the context block, or let it read your project through MCP
    k = 4
    R.beat(k)
    R.add(chip("copy context block", 52, WHITE, ACCENT, outline=ACCENT), 540, 560, w(k, "Paste") - 0.05, enter="pop",
          dur_in=0.2)
    R.add(text("OR", 110, INK), 540, 760, w(k, "or") - 0.05, enter="stamp", dur_in=0.2)
    t = R.add(kit.terminal(900, 260, "your IDE · flayel mcp"), 540, 1020, w(k, "MCP") - 0.4, enter="drop", dur_in=0.22,
              sfx="paper", rot=-1)
    R.typed("> get_project_context", -400, -30, w(k, "MCP") - 0.2, 0.6, size=40, color=(120, 214, 140), parent=t)
    R.end(k, (1.0, 1.05, 540, 820))

    # 5 what it gets: vision, stack, decisions, progress, last session
    k = 5
    R.beat(k)
    R.add(box(560, 200, "NEW MODEL", 100, kind="display", bg=INK, fg=WHITE, outline=INK), 540, 1100, S(k) + 0.03,
          enter="pop", dur_in=0.22)
    for i, (n, cue) in enumerate([("VISION", "Vision"), ("STACK", "stack"), ("DECISIONS", "decisions"),
                                  ("PROGRESS", "progress"), ("LAST SESSION", "session")]):
        R.add(chip(n, 42, WHITE, ACCENT, kind="bold", outline=ACCENT), 270 + (i % 2) * 540, 470 + (i // 2) * 150,
              w(k, cue) - 0.05, enter=("slide", "up"), dist=200, dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 up to speed before your coffee is
    k = 6
    R.beat(k)
    R.add(cut("coffee", height=460), 540, 760, S(k) + 0.03, enter="pop", dur_in=0.25, rot=-3)
    R.add(stamp("UP TO SPEED", 110, rot=-6), 540, 1100, w(k, "speed") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 7 new model, same founder, no restart
    k = 7
    R.beat(k, "accent")
    R.add(text("NEW MODEL.", 150, WHITE), 540, 560, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(text("SAME FOUNDER.", 140, INK), 540, 760, w(k, "Same") - 0.05, enter="stamp", dur_in=0.22)
    R.add(stamp("NO RESTART", 110, rot=-6, color=WHITE), 540, 1000, w(k, "restart") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 780))
    return R.finish(drops=[S(3)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
