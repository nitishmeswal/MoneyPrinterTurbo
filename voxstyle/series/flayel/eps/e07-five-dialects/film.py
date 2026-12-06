"""FLAYEL, EXPLAINED 07: one brain, five dialects. The three snippets are the real first lines of Flayel's own
context block in the claude / cursor / gpt formats (MCP get_project_context, 2026-11-28)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402

XML = '<project-context source="Flayel">\n  <name>Flayel</name>\n  <ship_score>57/100</ship_score>\n  <stage>beta</stage>'
MD = "# Project context (Flayel)\n- **Project**: Flayel\n- **Ship Score**: 57/100\n- **Stage / Status**: beta"
PROSE = "You are helping me on my project.\nUse the context below before\nanswering. Project: Flayel |\nStage: beta | Ship Score: 57/100"


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: every AI reads context differently
    k = 1
    R.beat(k, "accent")
    R.add(text("EVERY AI READS\nCONTEXT\nDIFFERENTLY", 110, WHITE, spacing=0), 540, 560, 0, depth=0.8, boil=0.2)
    for i, n in enumerate(["Claude", "Cursor", "ChatGPT", "Gemini"]):
        R.add(chip(n, 42), 160 + i * 253, 1000, 0.3 + 0.1 * i, enter="pop", dur_in=0.2, rot=(-5, 4, -3, 6)[i])
    R.end(k, (1.0, 1.05, 540, 820))

    # 2 XML for Claude, bullets for Cursor, prose for ChatGPT / Gemini (real snippets)
    k = 2
    R.beat(k)
    rows = [("CLAUDE: XML TAGS", XML, "Claude", 520), ("CURSOR: MARKDOWN", MD, "Cursor", 830),
            ("CHATGPT + GEMINI: PROSE", PROSE, "ChatGPT", 1140)]
    for i, (name, snip, cue, y) in enumerate(rows):
        R.add(label(name, 30, WHITE, ACCENT), 540, y - 150, w(k, cue) - 0.1, enter="pop", dur_in=0.2)
        card = R.add(panel(940, 220, WHITE, seed=30 + i, torn=False), 540, y, w(k, cue) - 0.05, enter="drop",
                     dur_in=0.2, sfx="paper", rot=(-1, 1, -1)[i])
        R.add(L.text_img(snip, L.font("mono", 30), INK + (255,), pad=0, spacing=8), 0, 0, w(k, cue) + 0.05,
              parent=card, boil=0, sfx=False)
    R.end(k, (1.0, 1.04, 540, 830))

    # 3 THE TURN: bird, then "five ways"
    k = 3
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=700, height=420)
    R.add(text("5 WAYS", 170, INK), 540, 560, max(t2 - 0.35, w(k, "five") - 0.05), enter="stamp", dur_in=0.22)
    fmts = [("UNIVERSAL", "Universal", 540, 790), ("CLAUDE", "Claude", 300, 930), ("GPT", "GPT", 780, 930),
            ("CURSOR", "Cursor", 300, 1070), ("GEMINI", "Gemini", 780, 1070)]
    for i, (n, cue, x, y) in enumerate(fmts):
        R.add(chip(n, 48, WHITE if i == 0 else INK, ACCENT if i == 0 else WHITE, kind="bold",
                   outline=ACCENT if i == 0 else INK), x, y, max(t2 - 0.2, w(k, cue) - 0.05), enter="pop", dur_in=0.2)
    R.add(label("ONE CONTEXT BLOCK", 34, WHITE, INK), 540, 1220, max(t2 + 0.3, w(k, "block") - 0.05), enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 880))

    # 4 the same brain underneath
    k = 4
    R.beat(k)
    R.add(cut("brain", height=330), 540, 820, S(k) + 0.03, enter="pop", dur_in=0.25)
    parts = [("VISION", "Vision", 200, 520), ("STACK", "stack", 880, 520), ("DECISIONS", "decisions", 170, 820),
             ("PROGRESS", "progress", 900, 820), ("LAST SESSION", "session", 250, 1130), ("SHIP SCORE", "Ship", 830, 1130)]
    for i, (n, cue, x, y) in enumerate(parts):
        R.add(chip(n, 36, INK, WHITE, kind="bold"), x, y, w(k, cue) - 0.05, enter="pop", dur_in=0.2,
              rot=(-4, 3, -2, 4, -3, 2)[i])
    R.end(k, (1.0, 1.05, 540, 820))

    # 5 one click copies the right version (real context builder)
    k = 5
    R.beat(k)
    R.add(ui("format_claude", 960, crop=(0.47, 0.02, 1.0, 0.72)), 540, 800, S(k) + 0.03, enter="drop", dur_in=0.22, sfx="paper", rot=-1)
    R.add(stamp("ONE CLICK", 100, rot=-7), 540, 1240, w(k, "click") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 one brain, five dialects
    k = 6
    R.beat(k, "accent")
    R.add(text("ONE BRAIN.", 170, WHITE), 540, 640, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(text("FIVE DIALECTS.", 140, INK), 540, 840, w(k, "Five") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))
    return R.finish(drops=[S(3)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
