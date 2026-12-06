"""THE VISION 06: in your head isn't shipped. Numbers = the founder's real Flayel (MCP 2026-11-28/29):
16 drafts, 7 projects, 1 in beta, 0 launched; Flayel's Ship Score went 57 -> 58 when the last session was logged."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: one founder's Flayel, in numbers
    k = 1
    R.beat(k, "accent")
    R.add(text("ONE FOUNDER'S\nFLAYEL", 140, WHITE, spacing=0), 540, 620, 0, depth=0.8, boil=0.2)
    R.add(stamp("IN NUMBERS", 100, rot=-7, color=WHITE), 540, 960, w(k, "numbers") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 800))

    # 2 16 drafts, 7 projects, 1 in beta, 0 launched
    k = 2
    R.beat(k)
    rows = [("16", "DRAFT IDEAS", "Sixteen"), ("7", "PROJECTS", "Seven"), ("1", "IN BETA", "One"),
            ("0", "LAUNCHED", "Zero")]
    for i, (n, name, cue) in enumerate(rows):
        y = 470 + i * 210
        R.add(text(n, 190, ACCENT if i == 3 else INK), 300, y, w(k, cue) - 0.05, enter="stamp", dur_in=0.2)
        R.add(label(name, 44, WHITE, ACCENT if i == 3 else INK), 700, y, w(k, cue) + 0.05, enter=("slide", "right"),
              dist=500, dur_in=0.2)
    R.add(L.ring(260, 220, seed=4), 300, 1100, we(k, "launched"), enter="sweep", dur_in=0.35, boil=0)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 every idea feels finished in your head: the trap
    k = 3
    R.beat(k)
    R.add(cut("brain", height=420), 540, 680, S(k) + 0.03, enter="pop", dur_in=0.25)
    R.add(chip("feels finished", 50), 540, 960, w(k, "finished") - 0.05, enter="pop", dur_in=0.2)
    R.add(stamp("THE TRAP", 130, rot=-7), 540, 1180, w(k, "trap") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 4 an idea only counts when the world can see it
    k = 4
    R.beat(k, "ink")
    R.add(cut("globe", height=520), 540, 720, S(k) + 0.03, enter="pop", dur_in=0.25, rot=4)
    R.add(text("IT ONLY COUNTS WHEN\nTHE WORLD CAN SEE IT", 84, WHITE, spacing=0), 540, 1150, w(k, "counts") - 0.1,
          enter="fade", dur_in=0.25)
    R.end(k, (1.0, 1.05, 540, 800))

    # 5 THE TURN: Flayel tracks the climb (the real stages)
    k = 5
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=560, height=360)
    stages = [("IDEA", "Idea"), ("BUILDING", "building"), ("BETA", "beta"), ("LAUNCHED", "launched"),
              ("SCALING", "scaling")]
    for i, (n, cue) in enumerate(stages):
        R.add(box(380, 110, n, 52, kind="display", bg=ACCENT if i == 3 else WHITE, fg=WHITE if i == 3 else INK,
                  outline=ACCENT if i == 3 else INK), 260 + i * 140, 1280 - i * 140, max(t2 - 0.3, w(k, cue) - 0.1),
              enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 900))

    # 6 the Ship Score only climbs when you ship (Flayel today: 57 -> 58)
    k = 6
    R.beat(k)
    R.add(text("SHIP SCORE", 130, INK), 540, 480, S(k) + 0.03, enter="drop", dur_in=0.22)
    R.counter(["57", "58"], 540, 760, w(k, "climbs") - 0.1, 0.3, size=260, color=INK, last_color=ACCENT)
    R.add(label("FLAYEL'S OWN, AFTER TODAY'S SHIPPED SESSION", 28, WHITE, INK), 540, 960, w(k, "climbs") + 0.3,
          enter="pop", dur_in=0.2)
    R.add(stamp("ONLY WHEN YOU SHIP", 76, rot=-6), 540, 1180, w(k, "ship") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 800))

    # 7 present it to the world
    k = 7
    R.beat(k, "accent")
    R.add(text("DON'T JUST FINISH IT\nIN YOUR MIND.", 96, WHITE, spacing=0), 540, 520, S(k) + 0.02, enter="fade",
          dur_in=0.2)
    R.add(cut("megaphone", width=460), 540, 830, w(k, "Present") - 0.3, enter="pop", dur_in=0.25, rot=-6)
    R.add(stamp("PRESENT IT\nTO THE WORLD.", 90, rot=-6, color=WHITE), 540, 1150, w(k, "world") - 0.3, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))
    return R.finish(drops=[S(5)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
