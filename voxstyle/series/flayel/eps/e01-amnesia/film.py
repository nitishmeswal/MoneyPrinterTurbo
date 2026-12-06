"""FLAYEL, EXPLAINED 01: your AI has amnesia (the problem, then Flayel)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: a brand-new AI chat, stamped AMNESIA
    k = 1
    R.beat(k, "accent")
    R.add(text("EVERY NEW AI CHAT", 92, WHITE), 540, 450, 0, depth=0.8, boil=0.2)
    R.add(ui("bird_empty", 860), 540, 860, 0, rot=-3, depth=1.0)
    R.add(stamp("AMNESIA", 120, rot=-9, color=WHITE), 560, 1180, w(k, "amnesia") - 0.05, enter="stamp", dur_in=0.22,
          depth=1.1)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 it knows nothing: vision? stack? last week's decision?
    k = 2
    R.beat(k)
    R.add(text("IT DOESN'T KNOW", 110, INK), 540, 450, S(k) + 0.03, enter="drop", dur_in=0.25)
    items = [("THE VISION", "vision", 300, 720, -4), ("THE STACK", "stack", 780, 760, 3),
             ("LAST WEEK'S\nDECISION", "decided", 540, 1080, -2)]
    for name, cue, x, y, r in items:
        c = R.add(box(400, 210, name, 50, kind="display", sub="?", sub_size=44), x, y, w(k, cue) - 0.08, enter="pop",
                  dur_in=0.25, rot=r)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 the 15-minute context dump, every chat
    k = 3
    R.beat(k)
    for i, cue in enumerate(["again", "again"]):
        R.add(stamp("AGAIN", 70 + 14 * i, rot=(-8, 6)[i]), (300, 780)[i], (470, 560)[i], w(k, "again", i + 1) - 0.05,
              enter="stamp", dur_in=0.2)
    ch = R.add(panel(860, 430, WHITE, seed=7), 540, 900, S(k) + 0.05, enter="drop", dur_in=0.25, sfx="paper", rot=-1)
    R.typed("So, I'm building a habit app.\nNext.js, Supabase, Stripe.\nLast week we decided to drop\nthe free tier because...",
            -390, -170, S(k) + 0.2, w(k, "fifteen") - S(k) - 0.2, size=36, parent=ch)
    R.counter(["00:00", "03:00", "07:00", "11:00", "15:00"], 540, 1210, w(k, "fifteen") - 0.3, 0.6, size=130,
              color=INK, last_color=ACCENT)
    R.add(label("EVERY SINGLE CHAT", 36, WHITE, ACCENT), 540, 1320, w(k, "every"), enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 880))

    # 4 most thinking never reaches the tool: notes, DMs, your head
    k = 4
    R.beat(k)
    R.add(cut("laptop", width=430), 760, 520, S(k) + 0.05, enter=("slide", "right"), dist=700, rot=3)
    R.add(label("THE AI TOOL", 32, WHITE, INK), 760, 700, S(k) + 0.25, enter="pop", dur_in=0.2)
    srcs = [("postits", "notes", "NOTES", 230, 980, -6), ("phone", "DMs", "DMS", 540, 1060, 4),
            ("brain", "head", "YOUR HEAD", 850, 980, -3)]
    for prop, cue, name, x, y, r in srcs:
        R.add(cut(prop, height=230 if prop != "brain" else 190), x, y, w(k, cue) - 0.1, enter="pop", dur_in=0.25, rot=r)
        R.add(label(name, 30, INK, WHITE), x, y + 160, w(k, cue), enter="pop", dur_in=0.2)
    R.add(stamp("NEVER REACHES IT", 58, rot=-6), 540, 820, w(k, "never") + 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 860))

    # 5 projects don't die loudly, they go quiet
    k = 5
    R.beat(k, "ink")
    R.add(text("PROJECTS DON'T DIE", 92, WHITE), 540, 460, S(k) + 0.03, enter="fade", dur_in=0.2)
    R.add(text("LOUDLY.", 150, WHITE), 540, 600, w(k, "loudly") - 0.05, enter="stamp", dur_in=0.22)
    days = ["MON", "TUE", "WED", "", "", "", "", ""]
    for i, d in enumerate(days):
        on = bool(d)
        c = kit.chip(d or "·", 34, INK if on else (120, 120, 128), WHITE if on else (60, 60, 68),
                     outline=WHITE if on else (90, 90, 98))
        R.add(c, 110 + i * 123, 900, S(k) + 0.1 + 0.08 * i, enter="pop", dur_in=0.2)
    R.add(text("THEY GO QUIET.", 110, ACCENT), 540, 1130, w(k, "quiet") - 0.1, enter="fade", dur_in=0.45)
    R.end(k, (1.0, 1.04, 540, 860))

    # 6 THE TURN: the shiny bird, then "the memory layer"
    k = 6
    R.beat(k)
    t_after = R.sting(S(k) + 0.02, y=760, height=480)
    stack = [("CLAUDE · CHATGPT · CURSOR · GEMINI", INK, WHITE, 470), ("FLAYEL: MEMORY", WHITE, ACCENT, 650),
             ("YOUR PROJECT", INK, WHITE, 830)]
    for i, (name, fg, bgc, y) in enumerate(stack):
        R.add(box(900, 150, name, 50 if i else 40, kind="display" if i else "bold", fg=fg, bg=bgc,
                  outline=ACCENT if i == 1 else INK), 540, y, t_after - 0.35 + 0.12 * (2 - i), enter="drop", dur_in=0.22,
              sfx="paper")
    R.add(text("THE MEMORY LAYER", 110, INK), 540, 1080, max(t_after, w(k, "memory") - 0.05), enter="stamp",
          dur_in=0.25)
    R.add(label("FOR BUILDING WITH AI", 40, WHITE, ACCENT), 540, 1210, max(t_after + 0.2, w(k, "building")),
          enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.03, 540, 900))

    # 7 it holds your project and hands it to any AI (real Project Brain screenshot)
    k = 7
    R.beat(k)
    R.add(ui("brain", 900), 540, 640, S(k) + 0.03, enter="drop", dur_in=0.25, sfx="paper", rot=-1)
    for i, (name, cue) in enumerate([("VISION", "vision"), ("STACK", "stack"), ("DECISIONS", "decisions"),
                                     ("PROGRESS", "progress")]):
        R.add(chip(name, 34, WHITE, INK, kind="bold", outline=INK), 150 + i * 260 - (20 if i == 3 else 0), 960,
              w(k, cue) - 0.05, enter="pop", dur_in=0.2)
    R.add(kit.arrow(90, -90, color=ACCENT), 540, 1060, w(k, "hands") - 0.05, enter="wipe_down", dur_in=0.2)
    for i, (name, cue) in enumerate([("Claude", "Claude"), ("ChatGPT", "ChatGPT"), ("Cursor", "Cursor"),
                                     ("Gemini", "Gemini")]):
        R.add(chip(name, 38, WHITE, ACCENT, outline=ACCENT), 160 + i * 253, 1200, w(k, cue) - 0.05, enter="pop",
              dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 760))

    # 8 the line
    k = 8
    R.beat(k, "accent")
    R.add(text("YOUR AI TOOLS", 110, WHITE), 540, 560, S(k) + 0.02, enter="fade", dur_in=0.15)
    fg = R.add(text("FORGET.", 170, WHITE), 540, 720, w(k, "forget") - 0.05, enter="stamp", dur_in=0.22)
    R.add(L.scribble_line(560, color=INK, width=14), 540, 725, w(k, "Flayel") - 0.1, enter="wipe", dur_in=0.25)
    R.add(text("FLAYEL", 110, INK), 540, 950, w(k, "Flayel") - 0.05, enter="pop", dur_in=0.22)
    R.add(stamp("REMEMBERS.", 96, rot=-6, color=WHITE), 540, 1110, w(k, "remembers") - 0.05, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 860))
    return R.finish(drops=[S(6)], calm=[(S(5), S(6))])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
