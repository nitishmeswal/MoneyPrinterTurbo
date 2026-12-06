"""PAIN POINT 06: too many AIs (Inflection AI 2026 survey of ~1,000 weekly chatbot users: 91/64/29%)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    k = 1
    R.beat(k, "accent")
    R.add(text("ONE ASSISTANT?", 140, WHITE), 540, 620, 0, depth=0.8, boil=0.2)
    R.add(L.scribble_line(820, color=INK, width=16), 540, 620, w(k, "stick") - 0.1, enter="wipe", dur_in=0.25)
    R.add(stamp("NOPE", 140, rot=-8, color=INK), 540, 900, w(k, "assistant") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))

    k = 2
    R.beat(k)
    R.add(label("WEEKLY CHATBOT USERS WHO USED...", 34, WHITE, INK), 540, 430, S(k) + 0.03, enter="pop", dur_in=0.2)
    rows = [("ChatGPT", 0.91, "91%", "ninety-one"), ("Gemini", 0.64, "64%", "sixty-four"),
            ("Claude", 0.29, "29%", "twenty-nine")]
    for i, (n, frac, pct, cue) in enumerate(rows):
        y = 600 + i * 190
        R.add(L.text_img(n, L.font("display", 60), INK + (255,), pad=0), 170, y - 70, w(k, cue) - 0.3, enter="fade",
              dur_in=0.15, sfx=False)
        R.grow_bar(80, y, 760, 64, frac, w(k, cue) - 0.2, dur=0.5)
        R.add(text(pct, 80, ACCENT), 960, y, w(k, cue) + 0.2, enter="pop", dur_in=0.2)
    R.source(S(k) + 0.3, y=1210)
    R.end(k, (1.0, 1.04, 540, 820))

    k = 3
    R.beat(k)
    R.add(box(420, 170, "ONE PROJECT", 70, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 540, 470, S(k) + 0.03,
          enter="drop", dur_in=0.22)
    for i, n in enumerate(["ChatGPT", "Gemini", "Claude"]):
        x = 200 + i * 340
        R.add(kit.arrow(110, -90 - (i - 1) * 25, color=INK), x * 0.6 + 540 * 0.4, 650, S(k) + 0.3 + 0.1 * i, enter="fade",
              dur_in=0.15)
        R.add(box(300, 140, n, 56, kind="display"), x, 830, S(k) + 0.35 + 0.1 * i, enter="pop", dur_in=0.2)
        R.add(stamp("AGAIN", 60, rot=(-8, 6, -4)[i]), x, 980, w(k, "over") + 0.15 * i, enter="stamp", dur_in=0.18)
    R.add(label("EXPLAINED OVER AND OVER", 36, WHITE, INK), 540, 1150, w(k, "over", 2) - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    k = 4
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=560, height=360)
    R.add(text("THE BIRD\nCARRIES IT", 110, INK, spacing=0), 540, 560, t2 - 0.35, enter="stamp", dur_in=0.22)
    for i, n in enumerate(["ChatGPT", "Gemini", "Claude"]):
        y = 850 + i * 175
        R.add(box(560, 150, n, 66, kind="display"), 420, y, t2 - 0.2 + 0.1 * i,
              enter=("slide", "left"), dist=700, dur_in=0.22)
        R.add(kit.bird(110), 820, y, max(t2 + 0.2, w(k, "carries") - 0.1) + 0.12 * i, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 860))

    k = 5
    R.beat(k, "accent")
    R.add(text("ONE MEMORY.", 160, WHITE), 540, 620, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(stamp("EVERY ASSISTANT.", 80, rot=-6, color=INK), 540, 880, w(k, "Every") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 760))
    return R.finish(drops=[S(4)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
