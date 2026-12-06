"""THE VISION 05: best model x best vision (carriers: the bird, context block, MCP - all real)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: best model, no vision = generic
    k = 1
    R.beat(k, "accent")
    R.add(box(620, 200, "BEST MODEL", 100, kind="display"), 540, 540, 0, depth=0.9, rot=-2)
    R.add(text("+ NO VISION", 100, WHITE), 540, 760, w(k, "no") - 0.1, enter="fade", dur_in=0.2)
    R.add(stamp("= GENERIC", 120, rot=-7, color=WHITE), 540, 1010, w(k, "generic") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 2 best vision, no model = stays in your head
    k = 2
    R.beat(k)
    R.add(box(620, 200, "BEST VISION", 100, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 540, 470,
          S(k) + 0.03, enter="drop", dur_in=0.22, rot=2)
    R.add(text("+ NO MODEL", 100, INK), 540, 660, w(k, "no") - 0.1, enter="fade", dur_in=0.2)
    R.add(cut("brain", height=300), 540, 930, w(k, "head") - 0.4, enter="pop", dur_in=0.25)
    R.add(stamp("STAYS IN YOUR HEAD", 72, rot=-6), 540, 1180, w(k, "head") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 the next big project needs both at once
    k = 3
    R.beat(k)
    R.add(box(420, 180, "MODEL", 96, kind="display"), 280, 700, S(k) + 0.03, enter=("slide", "left"), dist=600,
          dur_in=0.3)
    R.add(box(420, 180, "VISION", 96, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 800, 700, S(k) + 0.1,
          enter=("slide", "right"), dist=600, dur_in=0.3)
    R.add(stamp("BOTH. AT ONCE.", 96, rot=-6), 540, 1000, w(k, "both") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 4 THE TURN: Flayel is the part in the middle
    k = 4
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=600, height=380)
    R.add(text("THE PART IN\nTHE MIDDLE", 120, INK, spacing=0), 540, 640, t2 - 0.35, enter="stamp", dur_in=0.22)
    R.add(box(280, 150, "MODEL", 72, kind="display"), 180, 960, t2 - 0.3, enter="pop", dur_in=0.2)
    R.add(chip("FLAYEL", 54, WHITE, ACCENT, kind="bold", outline=ACCENT), 540, 960, max(t2, w(k, "middle") - 0.1),
          enter="stamp", dur_in=0.22)
    R.add(box(280, 150, "VISION", 72, kind="display", bg=INK, fg=WHITE, outline=INK), 900, 960, t2 - 0.2, enter="pop",
          dur_in=0.2)
    R.add(label("CARRIES YOUR VISION INTO ANY MODEL", 30, WHITE, INK), 540, 1170, max(t2 + 0.3, w(k, "carries")),
          enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 900))

    # 5 Claude, ChatGPT, Cursor, Gemini via the bird, a context block, or MCP
    k = 5
    R.beat(k)
    for i, n in enumerate(["Claude", "ChatGPT", "Cursor", "Gemini"]):
        R.add(chip(n, 44), 160 + i * 253, 520, w(k, n) - 0.05, enter="pop", dur_in=0.2)
    R.add(kit.arrow(110, -90, color=INK), 540, 660, w(k, "Through") - 0.1, enter="wipe_down", dur_in=0.2)
    for i, (n, cue) in enumerate([("the bird", "bird"), ("a context block", "context"), ("MCP", "MCP")]):
        y = 820 + i * 150
        R.add(kit.bird(90) if i == 0 else chip(n, 44, WHITE, ACCENT, outline=ACCENT), 540 if i else 300, y,
              w(k, cue) - 0.1, enter="pop", dur_in=0.2)
        if i == 0:
            R.add(chip(n, 44, WHITE, ACCENT, outline=ACCENT), 600, y, w(k, cue) - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 upgrade the model whenever; the vision comes along
    k = 6
    R.beat(k)
    R.counter(["MODEL 1", "MODEL 2", "MODEL 3", "MODEL 4"], 540, 520, w(k, "Upgrade") - 0.05, 0.8, size=140, color=INK,
              last_color=ACCENT)
    R.add(box(620, 220, "YOUR VISION", 100, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 540, 860,
          S(k) + 0.1, enter="drop", dur_in=0.22, rot=-1)
    R.add(stamp("COMES ALONG", 96, rot=-6), 540, 1130, w(k, "comes") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 800))

    # 7 best model x best vision
    k = 7
    R.beat(k, "accent")
    R.add(text("BEST MODEL", 140, WHITE), 540, 560, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(text("×", 160, INK), 540, 730, w(k, "times") - 0.05, enter="pop", dur_in=0.2)
    R.add(text("BEST VISION", 140, WHITE), 540, 900, w(k, "vision") - 0.1, enter="stamp", dur_in=0.22)
    R.add(stamp("THE NEXT BIG THING", 76, rot=-6, color=WHITE), 540, 1150, w(k, "next") - 0.05, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))
    return R.finish(drops=[S(4)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
