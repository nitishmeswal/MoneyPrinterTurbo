"""FLAYEL, EXPLAINED 05: the bird (the Chrome extension: inject + insight). Real screenshots from flayel-videos."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: your project lives in one place, your work in fifty tabs
    k = 1
    R.beat(k, "accent")
    R.add(text("YOUR PROJECT:\nONE PLACE", 110, WHITE, spacing=0), 540, 500, 0, depth=0.8, boil=0.2)
    names = ["docs", "Claude", "GitHub", "Stripe", "ChatGPT", "Figma", "mail", "Cursor", "Notion", "Gemini", "issues",
             "Slack"]
    for i, n in enumerate(names):
        x = 130 + (i % 4) * 273
        y = 820 + (i // 4) * 130
        R.add(chip(n, 34), x, y, w(k, "work") + 0.05 * i, enter="pop", dur_in=0.16, rot=(-4, 3, -2, 5)[i % 4])
    R.counter(["12 TABS", "24 TABS", "37 TABS", "50 TABS"], 540, 1250, w(k, "fifty") - 0.25, 0.4, size=110, color=WHITE,
              last_color=INK)
    R.end(k, (1.0, 1.06, 540, 900))

    # 2 THE TURN: "so Flayel has a bird"
    k = 2
    R.beat(k)
    R.sting(S(k) + 0.02, y=820, height=520, hold=0.6)
    R.end(k, (1.0, 1.02, 540, 860))

    # 3 a Chrome extension on every page (real: the bird on a Stripe docs page)
    k = 3
    R.beat(k)
    R.add(text("THE BIRD", 140, INK), 540, 450, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(ui("bird_insight", 940, crop=(0.0, 0.0, 1.0, 0.85)), 540, 860, S(k) + 0.15, enter="drop", dur_in=0.25,
          sfx="paper", rot=-1)
    R.add(label("A CHROME EXTENSION", 38, WHITE, ACCENT), 540, 1240, w(k, "Chrome") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 4 fresh AI chat -> tap -> your context drops into the prompt (real: empty chat, then injected)
    k = 4
    R.beat(k)
    R.add(label("A FRESH AI CHAT", 36, WHITE, INK), 540, 420, S(k) + 0.02, enter="pop", dur_in=0.2)
    t_tap = w(k, "tap")
    R.add(ui("bird_empty", 960), 540, 820, S(k) + 0.05, enter="drop", dur_in=0.25, sfx="paper", rot=-1,
          t1=w(k, "drops") - 0.1, exit="fade", dur_out=0.15)
    R.add(stamp("TAP", 110, rot=-8), 840, 560, t_tap - 0.05, enter="stamp", dur_in=0.2,
          t1=w(k, "drops") - 0.1, exit="fade", dur_out=0.1)
    R.add(ui("bird_injected", 960), 540, 820, w(k, "drops") - 0.05, enter="drop", dur_in=0.22, sfx="paper", rot=1)
    R.add(L.ring(900, 330, seed=3), 540, 930, w(k, "prompt") - 0.1, enter="sweep", dur_in=0.45, boil=0)
    R.add(label("YOUR PROJECT CONTEXT, PASTED", 32, WHITE, ACCENT), 540, 1240, w(k, "context") - 0.05, enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 5 reading docs? ask for an insight
    k = 5
    R.beat(k)
    R.add(text("READING DOCS?", 110, INK), 540, 440, S(k) + 0.02, enter="drop", dur_in=0.22)
    R.add(ui("bird_insight", 960, crop=(0.45, 0.62, 1.0, 1.0)), 540, 860, S(k) + 0.1, enter="drop", dur_in=0.25,
          sfx="paper", rot=1)
    R.add(stamp("INSIGHT", 96, rot=-7), 300, 590, w(k, "insight") - 0.05, enter="stamp", dur_in=0.2)
    R.add(L.ring(560, 190, seed=9), 775, 1005, w(k, "insight") + 0.15, enter="sweep", dur_in=0.4, boil=0)
    R.add(label("WITH YOUR PROJECT IN MIND", 34, WHITE, ACCENT), 540, 1210, w(k, "project") - 0.1, enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 560, 860))

    # 6 same bird everywhere
    k = 6
    R.beat(k)
    for i, (n, cue) in enumerate([("ChatGPT", "ChatGPT"), ("Claude", "Claude"), ("Gemini", "Gemini"),
                                  ("Perplexity", "Perplexity")]):
        y = 470 + i * 180
        R.add(box(640, 140, n, 70, kind="display"), 470, y, w(k, cue) - 0.08, enter=("slide", "left"), dist=800,
              dur_in=0.25, rot=(-2, 2, -1, 1)[i])
        R.add(kit.bird(110), 880, y, w(k, cue) + 0.05, enter="pop", dur_in=0.2, boil=0.2)
    R.add(stamp("SAME MEMORY", 90, rot=-6), 540, 1250, w(k, "memory") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.04, 540, 860))

    # 7 one tap away
    k = 7
    R.beat(k, "accent")
    R.add(text("YOUR MEMORY", 130, WHITE), 540, 600, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(stamp("ONE TAP AWAY", 100, rot=-6, color=WHITE), 540, 800, w(k, "tap") - 0.05, enter="stamp", dur_in=0.22)
    R.add(label("ON ANY PAGE", 44, ACCENT, WHITE), 540, 1000, w(k, "page") - 0.1, enter=("slide", "up"), dist=300,
          dur_in=0.25)
    R.end(k, (1.0, 1.05, 540, 820))
    return R.finish(drops=[S(2)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
