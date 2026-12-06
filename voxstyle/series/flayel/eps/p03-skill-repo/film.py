"""In Flayel: SKILL REPO (learning receipts; receipt #1 content from its Flayel session, 2026-11-25)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402

SKILLS = [("video direction", "video"), ("prompting video models", "prompting"), ("GPU literacy", "GPU"),
          ("growth experiments", "growth"), ("product taste", "taste"), ("honest feasibility", "feasibility")]


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: you're learning skills right now
    k = 1
    R.beat(k, "accent")
    R.add(text("YOU'RE LEARNING\nSKILLS", 120, WHITE, spacing=0), 540, 500, 0, depth=0.8, boil=0.2)
    R.add(cut("brain", height=380), 540, 900, 0.15, enter="pop", dur_in=0.25, rot=-4)
    R.add(stamp("RIGHT NOW", 100, rot=-7, color=WHITE), 540, 1180, w(k, "now") - 0.1, enter="stamp", dur_in=0.22)
    R.add(label("AND YOU DON'T KNOW IT", 34, ACCENT, WHITE), 540, 1300, w(k, "know") - 0.1, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 THE TURN: Skill repo, an idea in Flayel: plug into your AI tools, surface the skills
    k = 2
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=560, height=360)
    R.add(text("SKILL REPO", 170, INK), 540, 600, max(t2 - 0.35, w(k, "Skill") - 0.1), enter="stamp", dur_in=0.22)
    R.add(label("AN IDEA IN FLAYEL", 34, WHITE, INK), 540, 740, max(t2 - 0.1, w(k, "idea") - 0.05), enter="pop",
          dur_in=0.2)
    for i, n in enumerate(["Claude", "ChatGPT", "Cursor"]):
        R.add(chip(n, 42), 200 + i * 340, 900, max(t2 + 0.1, w(k, "Plug") - 0.05) + 0.1 * i, enter="pop", dur_in=0.2)
    R.add(kit.arrow(90, -90, color=ACCENT), 540, 1010, max(t2 + 0.4, w(k, "shows") - 0.1), enter="wipe_down",
          dur_in=0.2)
    R.add(chip("YOUR HIDDEN SKILLS", 48, WHITE, ACCENT, kind="bold", outline=ACCENT), 540, 1140,
          max(t2 + 0.5, w(k, "skills") - 0.05), enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 860))

    # 3 the first output, made by hand: a learning receipt
    k = 3
    R.beat(k)
    R.add(text("FIRST OUTPUT", 120, INK), 540, 450, S(k) + 0.03, enter="drop", dur_in=0.22)
    rc = kit.receipt(["LEARNING RECEIPT #1", "1 month of a founder's", "AI work, Nov 2026"], width=640, size=36)
    R.add(rc, 540, 760, w(k, "receipt") - 0.3, enter="drop", dur_in=0.25, sfx="paper", rot=-3)
    R.add(stamp("MADE BY HAND", 84, rot=-8), 560, 1130, w(k, "hand") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.04, 540, 800))

    # 4 the receipt prints each hidden skill as it is named
    k = 4
    R.beat(k)
    R.add(label("HIDDEN SKILLS FOUND", 34, WHITE, ACCENT), 540, 410, S(k) + 0.03, enter="pop", dur_in=0.2)
    size = 34
    lh = int(size * 1.55)
    tall = kit.receipt(["LEARNING RECEIPT #1", "1 month of AI work"] + [""] * 6, width=820, size=size,
                       total="PATTERN: LOOP + REVIEW")
    rec = R.add(tall, 540, 860, S(k) + 0.05, enter="drop", dur_in=0.22, sfx="paper", rot=-1)
    top = 40 + lh + 6 + 18 + lh             # first blank line, in receipt pixels (see kit.receipt)
    for i, (n, cue) in enumerate(SKILLS):
        R.typed("+ " + n, 28 - tall.width / 2 + 12, top + i * lh - tall.height / 2 + 12, w(k, cue) - 0.05, 0.45,
                size=size, parent=rec)
    R.end(k, (1.0, 1.04, 540, 860))

    # 5 the pattern behind them: idea -> loop -> brutal review -> write the rule down
    k = 5
    R.beat(k)
    R.add(text("THE PATTERN", 120, INK), 540, 440, S(k) + 0.03, enter="drop", dur_in=0.22)
    steps = [("IDEA", "Idea", 300, 680), ("LOOP UNTIL\nIT WORKS", "Loop", 780, 680),
             ("BRUTAL\nREVIEW", "Brutal", 780, 1060), ("WRITE THE\nRULE DOWN", "Write", 300, 1060)]
    for i, (n, cue, x, y) in enumerate(steps):
        R.add(box(400, 220, n, 56, kind="display", bg=ACCENT if i == 3 else WHITE, fg=WHITE if i == 3 else INK,
                  outline=ACCENT if i == 3 else INK), x, y, w(k, cue) - 0.1, enter="pop", dur_in=0.22)
    for (x, y, a, cue) in [(540, 680, 0, "Loop"), (780, 870, -90, "Brutal"), (540, 1060, 180, "Write"),
                           (300, 870, 90, "Write")]:
        R.add(kit.arrow(60, a, color=INK, width=8, head=24), x, y, w(k, cue) - 0.2 + (0.3 if a == 90 else 0), enter="fade",
              dur_in=0.15)
    R.end(k, (1.0, 1.05, 540, 860))

    # 6 next step in Flayel: history in, receipt out, 5 builders
    k = 6
    R.beat(k, "accent")
    R.add(label("NEXT STEP IN FLAYEL", 40, ACCENT, WHITE), 540, 480, S(k) + 0.02, enter="pop", dur_in=0.2)
    R.add(box(420, 170, "HISTORY IN", 64, kind="display"), 280, 720, w(k, "history") - 0.1, enter="pop", dur_in=0.22)
    R.add(kit.arrow(110, 0, color=WHITE), 540, 720, w(k, "receipt") - 0.2, enter="wipe", dur_in=0.2)
    R.add(box(420, 170, "RECEIPT OUT", 64, kind="display", bg=INK, fg=WHITE), 800, 720, w(k, "receipt") - 0.05,
          enter="pop", dur_in=0.22)
    R.add(stamp("TEST ON 5 BUILDERS", 76, rot=-6, color=WHITE), 540, 1000, w(k, "builders") - 0.3, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))
    return R.finish(drops=[S(2)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
