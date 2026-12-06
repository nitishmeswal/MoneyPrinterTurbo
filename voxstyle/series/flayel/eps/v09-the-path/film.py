"""THE VISION 09: the path, not just the plan (sessions + captures in order are real; Retrace = IN THE WORKS)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: a plan says where you want to go
    k = 1
    R.beat(k, "accent")
    R.add(text("A PLAN", 180, WHITE), 540, 430, 0, depth=0.8, boil=0.2)
    R.add(cut("oldmap", width=700), 540, 860, 0.15, enter="drop", dur_in=0.25, rot=-3, sfx="paper")
    R.add(label("WHERE YOU WANT TO GO", 40, INK, WHITE), 540, 1220, w(k, "go") - 0.3, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 2 vision is also how you got here: turns, reasons, calls
    k = 2
    R.beat(k)
    R.add(text("HOW YOU\nGOT HERE", 120, INK, spacing=0), 540, 500, S(k) + 0.03, enter="drop", dur_in=0.22)
    steps = [("every turn", "turn", 260, 760), ("every reason", "reason", 600, 900), ("every call", "call", 330, 1050),
             ("in the real world", "real", 680, 1200)]
    for i, (n, cue, x, y) in enumerate(steps):
        R.add(chip(n, 42, WHITE if i == 3 else INK, ACCENT if i == 3 else WHITE, outline=ACCENT if i == 3 else INK), x, y,
              w(k, cue) - 0.1, enter="pop", dur_in=0.2, rot=(-4, 3, -2, 2)[i])
    R.end(k, (1.0, 1.05, 540, 860))

    # 3 that's the part AI tools throw away
    k = 3
    R.beat(k)
    for i, n in enumerate(["every turn", "every reason", "every call"]):
        R.add(chip(n, 46), 420 + i * 120, 640 + i * 120, S(k) + 0.03, sfx=False, t1=w(k, "throw") + 0.1 * i,
              exit=("slide", "down", 1400), dur_out=0.45)
    R.add(text("AI TOOLS", 140, INK), 540, 450, S(k) + 0.03, enter="drop", dur_in=0.22)
    R.add(stamp("THROW IT AWAY", 100, rot=-7), 540, 1000, w(k, "away") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 4 THE TURN: Flayel logs it, in order
    k = 4
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=560, height=360)
    log = [("session", "session"), ("thought", "thought"), ("paper ship", "paper"), ("session", "order")]
    for i, (n, cue) in enumerate(log):
        R.add(chip(f"{i + 1}. {n}", 46, WHITE if i % 2 else INK, ACCENT if i % 2 else WHITE,
                   outline=ACCENT if i % 2 else INK), 360 + i * 70, 860 + i * 120, max(t2 - 0.2, w(k, cue) - 0.1) + 0.05 * i,
              enter=("slide", "left"), dist=500, dur_in=0.2)
    R.add(label("IN ORDER", 40, WHITE, INK), 800, 1310, max(t2 + 0.3, w(k, "order") - 0.05), enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 900))

    # 5 Retrace (in the works) will replay it: how you think
    k = 5
    R.beat(k)
    R.add(cut("filmreel", height=340), 280, 560, S(k) + 0.03, enter="pop", dur_in=0.25, rot=6)
    R.add(text("RETRACE", 140, INK), 720, 520, w(k, "Retrace") - 0.1, enter="stamp", dur_in=0.22)
    R.add(stamp("IN THE WORKS", 64, rot=-6), 720, 660, w(k, "works") - 0.1, enter="stamp", dur_in=0.2)
    R.add(chip("not just what you built", 42), 540, 960, w(k, "built") - 0.6, enter="pop", dur_in=0.2)
    R.add(text("HOW YOU THINK", 120, ACCENT), 540, 1140, w(k, "think") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 your path is the proof of your vision
    k = 6
    R.beat(k, "ink")
    R.add(text("YOUR PATH", 160, WHITE), 540, 640, S(k) + 0.03, enter="stamp", dur_in=0.22)
    R.add(text("IS THE PROOF", 120, ACCENT), 540, 860, w(k, "proof") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))

    # 7 keep the path, not just the plan
    k = 7
    R.beat(k, "accent")
    R.add(text("KEEP THE PATH.", 140, WHITE), 540, 640, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(text("NOT JUST\nTHE PLAN.", 140, INK, spacing=0), 540, 900, w(k, "plan") - 0.3, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 780))
    return R.finish(drops=[S(4)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
