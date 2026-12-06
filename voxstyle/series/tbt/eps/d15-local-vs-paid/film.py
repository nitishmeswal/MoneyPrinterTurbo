"""TOKEN BY TOKEN, day 15 (TRY IT): I let a free local AI make my video. Measured 2026-11-27 (voxstyle/films/
flayel-v2-local/llm_log): brief 24,732 prompt tokens; attempt 1 wrote 11,946 tokens in 427 s; 490/495 non-blank lines
(99%) identical to the reference film; 4 attempts, 0 frames rendered."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, terminal, text  # noqa: E402
import look as L  # noqa: E402
from PIL import Image  # noqa: E402

DRAGON = os.path.join(kit.HERE, "..", "..", "films", "pl4-prenup", "frames", "cut", "dragon.png")


def code_panel(lines, hot_rows=(), seed=1, w=430):
    p = panel(w, 520, WHITE, seed=seed, torn=False)
    f = L.font("mono", 20)
    from PIL import ImageDraw
    d = ImageDraw.Draw(p)
    for i, s in enumerate(lines):
        y = 30 + 24 + i * 34
        if i in hot_rows:
            d.rectangle((30 + 10, y - 4, 30 + w - 10, y + 26), fill=ACCENT + (60,))
        d.text((30 + 18, y), s, font=f, fill=INK + (255,))
    return p


REF = ["def build():", "  # 1. the dragon prenup", "  doc = prenup()", "  tape_on(f, doc, t)", "  cut(\"jade\")",
       "  # 2. go back to 1974", "  still(\"s021\")", "  text(\"1974\")", "  # 3. Hiro, seven pearls", "  pearls()",
       "  ...", "  f.end_beat(C.end(k))", "  return f"]


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: replaced a paid AI with a free local one - it copied 99% of its homework
    k = 1
    R.beat(k, "ink")
    R.add(text("I LET A FREE AI", 110, WHITE), 540, 440, 0, boil=0.2)
    R.add(text("MAKE MY VIDEO", 130, WHITE), 540, 570, 0, boil=0.2)
    R.add(cut("kid", height=430), 540, 860, 0.15, enter="pop", dur_in=0.25)
    R.counter(["0%", "40%", "80%", "97%", "99%"], 540, 1140, w(k, "ninety-nine") - 0.1, 0.6, size=180, color=WHITE,
              last_color=ACCENT)
    R.add(stamp("COPIED ITS HOMEWORK", 48, rot=-6, color=WHITE), 540, 1270, w(k, "homework") - 0.1, enter="stamp",
          dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 880))

    # 2 the job: one explainer video's code, ~500 lines, from a 25,000-token brief
    k = 2
    R.beat(k, "kraft")
    R.add(label("THE JOB", 40, WHITE, ACCENT), 540, 450, w(k, "job") - 0.1, enter="pop", dur_in=0.2)
    R.add(cut("laptop", width=480), 300, 760, S(k) + 0.2, enter="pop", dur_in=0.2, rot=-4)
    R.add(box(420, 150, "film.py", 64, kind="mono", sub="~500 lines", sub_size=30), 780, 680, w(k, "five") - 0.1,
          enter="pop", dur_in=0.2)
    R.add(box(420, 150, "THE BRIEF", 56, kind="display", sub="25,000 tokens", sub_size=30, bg=INK, fg=WHITE,
              outline=INK), 780, 900, w(k, "twenty-five") - 0.1, enter="pop", dur_in=0.2)
    R.add(label("LOCAL 9B MODEL · MY RTX 5070", 32, WHITE, INK), 540, 1150, w(k, "brief"), enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 3 wrote for 7 minutes -> 99% identical to my example: a dragon story in a software video
    k = 3
    R.beat(k, "kraft")
    R.counter(["0:00", "1:30", "3:00", "4:30", "6:00", "7:07"], 540, 470, S(k) + 0.15,
              w(k, "minutes") - S(k) + 0.05, size=130, color=INK, last_color=ACCENT)
    hot = tuple(range(13))
    R.add(code_panel(REF), 290, 830, w(k, "result") - 0.1, enter="drop", dur_in=0.2, rot=-2, sfx="paper")
    R.add(code_panel(REF, hot_rows=hot, seed=2), 790, 830, w(k, "identical") - 0.3, enter="drop", dur_in=0.2, rot=2,
          sfx="paper")
    R.add(label("MY EXAMPLE", 28, WHITE, INK), 290, 560, w(k, "result"), enter="pop", dur_in=0.2)
    R.add(label("ITS ANSWER", 28, WHITE, ACCENT), 790, 560, w(k, "identical") - 0.2, enter="pop", dur_in=0.2)
    R.add(stamp("99% IDENTICAL", 70, rot=-8), 540, 830, w(k, "identical") - 0.05, enter="stamp", dur_in=0.2)
    if os.path.exists(DRAGON):
        dragon = L.sticker(L.print_look(Image.open(DRAGON), width=620, keep_red=False), border=6)
        R.add(dragon, 540, 1180, w(k, "dragon") - 0.2, enter=("slide", "left"), dist=900, dur_in=0.35)
    R.add(label("A DRAGON STORY IN A SOFTWARE VIDEO", 28, WHITE, INK), 540, 1290, w(k, "software") - 0.1, enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 860))

    # 4 four attempts, zero frames rendered
    k = 4
    R.beat(k, "ink")
    for i in range(4):
        R.add(box(200, 200, f"#{i + 1}", 80, kind="display"), 180 + i * 240, 640, w(k, "Four") + 0.12 * i, enter="pop",
              dur_in=0.15)
        R.add(text("✗", 160, ACCENT, kind="sans"), 180 + i * 240, 640, w(k, "attempts") + 0.12 * i, enter="stamp",
              dur_in=0.15)
    R.add(text("0 FRAMES", 190, WHITE), 540, 1000, w(k, "Zero") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.02, 1.07, 540, 820))

    # 5 small models: great at short jobs; long complex work = where paid models earn their price
    k = 5
    R.beat(k)
    R.add(label("SMALL LOCAL MODELS", 36, WHITE, INK), 540, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(text("GREAT AT SHORT JOBS", 90, INK), 540, 560, w(k, "short") - 0.1, enter="stamp", dur_in=0.2)
    for i, (s, cue) in enumerate([("titles", "titles"), ("summaries", "summaries"), ("keywords", "keywords"),
                                  ("private notes", "private")]):
        R.add(chip(s, 40), 280 + (i % 2) * 520, 700 + (i // 2) * 120, w(k, cue) - 0.05, enter="pop", dur_in=0.15)
    R.add(box(860, 200, "LONG, COMPLEX WORK", 64, kind="display", sub="where big paid models earn their price",
              sub_size=28, bg=ACCENT, fg=WHITE, outline=ACCENT), 540, 1080, w(k, "Long") - 0.1, enter="drop",
          dur_in=0.2, sfx="paper")
    R.end(k, (1.0, 1.05, 540, 840))

    # 6 local wins / paid wins
    k = 6
    R.beat(k)
    R.add(cut("house", width=300), 270, 520, w(k, "Local") - 0.1, enter="pop", dur_in=0.2)
    R.add(label("LOCAL WINS", 38, WHITE, INK), 270, 680, w(k, "Local"), enter="pop", dur_in=0.2)
    for i, (s, cue) in enumerate([("privacy", "privacy"), ("offline", "offline"), ("no bill per msg", "bill")]):
        R.add(chip(s, 34), 270, 800 + i * 110, w(k, cue) - 0.05, enter="pop", dur_in=0.15)
    R.add(cut("servers", height=300), 810, 520, w(k, "Paid") - 0.1, enter="pop", dur_in=0.2)
    R.add(label("PAID WINS", 38, WHITE, ACCENT), 810, 680, w(k, "Paid"), enter="pop", dur_in=0.2)
    for i, (s, cue) in enumerate([("reasoning", "reasoning"), ("long context", "long"),
                                  ("complex instructions", "complicated")]):
        R.add(chip(s, 34, WHITE, ACCENT, outline=ACCENT), 810, 800 + i * 110, w(k, cue) - 0.05, enter="pop", dur_in=0.15)
    R.end(k, (1.0, 1.05, 540, 820))

    # 7 the hacker mindset: routing, not loyalty
    k = 7
    R.beat(k, "ink")
    R.add(text("HACKER MINDSET", 110, WHITE), 540, 450, w(k, "hacker") - 0.1, enter="stamp", dur_in=0.2)
    R.add(label("NOT LOYALTY. ROUTING.", 40, INK, WHITE), 540, 580, w(k, "routing") - 0.1, enter="pop", dur_in=0.2)
    R.add(box(300, 140, "YOUR TASK", 46, kind="display"), 540, 760, w(k, "routing"), enter="pop", dur_in=0.2)
    R.add(kit.arrow(160, 225, color=WHITE), 380, 920, w(k, "cloud") - 0.1, enter="fade", dur_in=0.15)
    R.add(kit.arrow(160, 315, color=WHITE), 700, 920, w(k, "local") - 0.1, enter="fade", dur_in=0.15)
    R.add(box(400, 190, "BIG BRAIN\n(CLOUD)", 50, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT,
              sub="hard thinking", sub_size=26), 260, 1130, w(k, "cloud") - 0.05, enter="pop", dur_in=0.2)
    R.add(box(400, 190, "LOCAL\nMODELS", 50, kind="display", sub="bulk + private", sub_size=26), 820, 1130,
          w(k, "local") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 880))

    R.teaser(8, "thinker", "MODELS THAT THINK BEFORE THEY SPEAK", prop_h=420, rot=0)
    return R.finish(drops=[S(2), S(7)], calm=[(S(4), R.E(4))])


if __name__ == "__main__":
    print(len(build().layers))
