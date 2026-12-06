"""FLAYEL, EXPLAINED 06: your IDE reads it (Flayel's MCP server; this series was planned through it).
The terminal lines are the real list_projects output read on 2026-11-28."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402

GREEN = (120, 214, 140)
GREY = (170, 176, 190)


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: this series was planned by an AI reading Flayel (real MCP output)
    k = 1
    R.beat(k, "night")
    R.add(text("THIS SERIES WAS\nPLANNED BY AN AI", 96, WHITE, spacing=0), 540, 480, 0, depth=0.8, boil=0.2)
    term = R.add(kit.terminal(940, 520, "claude code · flayel mcp"), 540, 950, 0, depth=1.0, rot=-1)
    R.typed("> list_projects", -440, -170, 0.5, 0.5, size=36, color=GREEN, parent=term)
    lines = "Match Match   building  28\nFlayel        beta      57\nSkill repo    idea      18\ngpu-rewards   building  27"
    R.typed(lines, -440, -110, w(k, "read") - 0.6, 1.2, size=34, color=GREY, parent=term, sfx=False)
    R.add(label("THAT READ ONE FOUNDER'S FLAYEL", 32, INK, WHITE), 540, 1280, w(k, "read") - 0.05, enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 900))

    # 2 no intro call, no context dump, it just read
    k = 2
    R.beat(k)
    for i, (name, cue) in enumerate([("INTRO CALL", "intro"), ("15-MIN CONTEXT DUMP", "fifteen")]):
        y = 520 + i * 230
        R.add(box(820, 170, name, 70, kind="display"), 540, y, w(k, cue) - 0.1, enter="pop", dur_in=0.22,
              rot=(-3, 2)[i])
        R.add(L.scribble_line(860, width=16, seed=i + 2), 540, y, w(k, cue) + 0.35, enter="wipe", dur_in=0.25)
    R.add(stamp("IT JUST READ", 110, rot=-6), 540, 1120, w(k, "just") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 THE TURN: bird, then MCP = the plug for outside data
    k = 3
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=700, height=420)
    R.add(text("MCP", 240, INK), 540, 640, max(t2 - 0.35, w(k, "MCP") - 0.1), enter="stamp", dur_in=0.22)
    R.add(kit.usbc_plug(520), 540, 900, max(t2 - 0.1, w(k, "plug") - 0.1), enter=("slide", "left"), dist=600,
          dur_in=0.3)
    R.add(label("HOW AI TOOLS PLUG INTO OUTSIDE DATA", 32, WHITE, ACCENT), 540, 1120, max(t2 + 0.1, w(k, "outside") - 0.1),
          enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 880))

    # 4 a personal token, then the tools: list, read, open
    k = 4
    R.beat(k)
    R.add(cut("keys", height=260), 230, 480, S(k) + 0.03, enter="pop", dur_in=0.22, rot=-8)
    R.add(label("ONE PERSONAL TOKEN", 36, WHITE, ACCENT), 650, 470, w(k, "token") - 0.05, enter="pop", dur_in=0.2)
    R.add(box(760, 150, "Claude Code · Cursor", 50, kind="bold"), 540, 680, w(k, "Claude") - 0.1, enter="drop",
          dur_in=0.22)
    tools = [("list_projects", "list"), ("get_project_context", "read"), ("list_drafts", "open"),
             ("get_draft", "draft")]
    for i, (n, cue) in enumerate(tools):
        R.add(chip(n, 40, WHITE if i == 1 else INK, ACCENT if i == 1 else WHITE, outline=ACCENT if i == 1 else INK),
              540, 880 + i * 115, w(k, cue) - 0.05, enter=("slide", "left" if i % 2 else "right"), dist=600,
              dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 860))

    # 5 drop an idea from your phone -> the IDE's inbox
    k = 5
    R.beat(k)
    R.add(cut("phone", height=420), 230, 760, S(k) + 0.03, enter=("slide", "left"), dist=600, rot=-6)
    R.add(chip("idea card", 36, WHITE, ACCENT, outline=ACCENT), 230, 1010, w(k, "idea") - 0.05, enter="pop",
          dur_in=0.2, t1=w(k, "shows") - 0.05, exit=("slide", "right", 600), dur_out=0.3)
    R.add(kit.arrow(200, 0, color=INK), 520, 760, w(k, "shows") - 0.1, enter="wipe", dur_in=0.22)
    R.add(cut("laptop", width=420), 820, 760, S(k) + 0.15, enter=("slide", "right"), dist=600, rot=3)
    R.add(chip("check_inbox", 38), 820, 1010, w(k, "inbox") - 0.1, enter="pop", dur_in=0.2)
    R.add(chip("idea card", 36, WHITE, ACCENT, outline=ACCENT), 820, 1110, w(k, "inbox") + 0.1, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 the AI logs the session back
    k = 6
    R.beat(k)
    R.add(chip("log_session", 56, WHITE, ACCENT, outline=ACCENT), 540, 470, w(k, "logs") - 0.05, enter="stamp",
          dur_in=0.22)
    card = R.add(panel(880, 520, WHITE, seed=21), 540, 860, S(k) + 0.1, enter="drop", dur_in=0.25, sfx="paper", rot=-1)
    R.add(L.text_img("SESSION", L.font("mono", 30), ACCENT + (255,), pad=0), -330, -200, S(k) + 0.2, parent=card,
          boil=0, sfx=False)
    R.typed("summary: what was built\ndecisions: what was chosen\nblockers: what's stuck\nnext_action: the next step",
            -400, -150, w(k, "work"), we(k, "Flayel") - w(k, "work") + 0.2, size=38, parent=card)
    R.add(L.text_img("(the real log_session fields)", L.font("mono", 24), INK + (255,), pad=2), 540, 1180,
          w(k, "Flayel"), enter="fade", dur_in=0.3, sfx=False)
    R.end(k, (1.0, 1.05, 540, 860))

    # 7 the next tool starts where the last one stopped
    k = 7
    R.beat(k, "accent")
    R.add(box(400, 220, "LAST TOOL", 64, kind="display"), 280, 640, S(k) + 0.03, enter="pop", dur_in=0.22, rot=-3)
    R.add(box(400, 220, "NEXT TOOL", 64, kind="display", bg=INK, fg=WHITE, outline=INK), 800, 920, w(k, "next") - 0.1,
          enter="pop", dur_in=0.22, rot=3)
    R.add(kit.arrow(150, -30, color=WHITE), 540, 780, w(k, "starts") - 0.05, enter="wipe", dur_in=0.22)
    R.add(stamp("NO RESTART", 100, rot=-6, color=WHITE), 540, 1200, w(k, "stopped") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 860))
    return R.finish(drops=[S(3)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
