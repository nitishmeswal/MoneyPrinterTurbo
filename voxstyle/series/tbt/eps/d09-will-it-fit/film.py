"""TOKEN BY TOKEN, day 9 (TRY IT): will this model fit on my GPU? Real numbers: 9.2B params, RTX 5070 12 GB,
Q4_K_M file 5.38 GB, ollama ps 6.6 GB at a 40,960-token context, 100% GPU (2026-11-27)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, terminal, text  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

TANK_H = 620          # px for 12 GB
GB = TANK_H / 12


def tank(label_txt="12 GB VRAM"):
    im = Image.new("RGBA", (300, TANK_H + 90))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 40, 280, 40 + TANK_H), radius=18, outline=INK + (255,), width=8)
    f = L.font("mono", 22)
    for g in (4, 8, 12):
        y = 40 + TANK_H - g * GB
        d.line((20, y, 44, y), fill=INK + (255,), width=4)
        d.text((50, y - 12), f"{g}", font=f, fill=INK + (255,))
    t = L.text_img(label_txt, L.font("bold", 26), INK + (255,), pad=0)
    im.alpha_composite(t, ((300 - t.width) // 2, 0))
    return im


def block(gb, name, color=None, fg=WHITE):
    h = int(gb * GB)
    im = Image.new("RGBA", (236, h))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 235, h - 1), radius=12, fill=(color or ACCENT) + (255,))
    t = L.text_img(name, L.font("bold", 30), fg + (255,), pad=0, align="center")
    im.alpha_composite(t, ((236 - t.width) // 2, max(4, (h - t.height) // 2)))
    return im


TANK_X, TANK_BOTTOM = 820, 1240


def put_block(R, gb, name, t0, base_gb=0.0, color=None, fg=WHITE, **kw):
    """Drop a block into the tank, resting on base_gb."""
    im = block(gb, name, color, fg)
    y = TANK_BOTTOM - base_gb * GB - im.height / 2
    return R.add(im, TANK_X, y, t0, enter=("slide", "down"), dist=500, dur_in=0.3, sfx="paper", **kw)


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: 10-second math before any download (saves a 17 GB mistake)
    k = 1
    R.beat(k, "ink")
    R.add(text("BEFORE YOU DOWNLOAD", 96, WHITE), 540, 440, 0, boil=0.2)
    R.add(text("ANY AI MODEL", 130, WHITE), 540, 560, 0, boil=0.2)
    term = R.add(terminal(900, 300, "download"), 540, 850, 0)
    R.typed("> downloading model-f16.gguf\n  17.14 GB  [#######.....]", -420, -50, w(k, "download"), 1.2, size=34,
            color=WHITE, parent=term)
    R.add(stamp("DO THE 10-SECOND MATH", 54, rot=-5, color=WHITE), 540, 1100, w(k, "ten-second") - 0.05, enter="stamp",
          dur_in=0.2)
    R.add(stamp("17 GB MISTAKE", 64, rot=6), 540, 1240, w(k, "mistake") - 0.1, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 the rule: GB = params (billions) x bytes per param
    k = 2
    R.beat(k)
    R.add(label("THE RULE", 36, WHITE, ACCENT), 540, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    parts = [("SIZE (GB)", "Size", INK), ("=", "equals", INK), ("PARAMS (B)", "parameters", INK), ("x", "times", INK),
             ("BYTES / PARAM", "bytes", ACCENT)]
    for i, (s, cue, col) in enumerate(parts):
        R.add(text(s, 110 if len(s) > 2 else 120, col), 540, 600 + i * 140, w(k, cue) - 0.08, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 3 16-bit = 2 bytes: 9B -> ~18 GB; my card has 12. doesn't fit.
    k = 3
    R.beat(k)
    R.add(tank(), TANK_X, TANK_BOTTOM - TANK_H / 2 - 25, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(chip("16-bit = 2 bytes", 42), 320, 480, w(k, "sixteen") - 0.1, enter="pop", dur_in=0.2)
    R.add(text("9.2 x 2", 110, INK), 320, 650, w(k, "nine") - 0.1, enter="stamp", dur_in=0.2)
    R.add(text("= 18.4 GB", 100, ACCENT), 320, 790, w(k, "eighteen") - 0.1, enter="stamp", dur_in=0.2)
    over = block(18.4, "FP16\n18.4 GB", INK)
    R.add(over, TANK_X, TANK_BOTTOM - over.height / 2, w(k, "eighteen"), enter=("slide", "down"), dist=600, dur_in=0.35,
          sfx="paper")
    R.add(label("MY CARD: 12 GB", 34, WHITE, INK), 320, 960, w(k, "twelve") - 0.1, enter="pop", dur_in=0.2)
    R.add(stamp("DOESN'T FIT", 72, rot=-8), 330, 1150, w(k, "Doesn't") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 600, 860))

    # 4 8-bit ~9 GB, 4-bit ~5 GB; the real file was 5.4
    k = 4
    R.beat(k)
    R.add(tank(), TANK_X, TANK_BOTTOM - TANK_H / 2 - 25, S(k), sfx=False)
    rows = [("8-bit = 1 byte", "~9 GB", "Eight", "nine"), ("4-bit = ½ byte", "~5 GB", "Four", "five")]
    for i, (a, b, cue, cue2) in enumerate(rows):
        y = 500 + i * 220
        R.add(chip(a, 40), 320, y, w(k, cue) - 0.08, enter="pop", dur_in=0.2)
        R.add(text(b, 90, INK), 320, y + 100, w(k, cue2) - 0.05, enter="stamp", dur_in=0.2)
    b8 = put_block(R, 9.2, "8-BIT\n9.2 GB", w(k, "nine") - 0.1, color=(150, 142, 130),
                   t1=w(k, "Four") - 0.1, exit=("slide", "up", 900), dur_out=0.3)
    put_block(R, 5.38, "Q4_K_M\n5.4 GB", w(k, "five") - 0.1)
    R.add(label("THE REAL FILE: 5.38 GB", 34, WHITE, ACCENT), 320, 1000, w(k, "real") - 0.05, enter="pop", dur_in=0.2)
    R.add(mono("Hugging Face listing, Q4_K_M", 24), 320, 1080, w(k, "downloaded"), enter="fade", dur_in=0.2, sfx=False)
    R.end(k, (1.0, 1.05, 600, 860))

    # 5 + room for the context (working memory): Ollama loaded it at 6.6 GB
    k = 5
    R.beat(k)
    R.add(tank(), TANK_X, TANK_BOTTOM - TANK_H / 2 - 25, S(k), sfx=False)
    R.add(block(5.38, "Q4_K_M\n5.4 GB"), TANK_X, TANK_BOTTOM - 5.38 * GB / 2, S(k), sfx=False)
    put_block(R, 1.2, "CONTEXT", w(k, "context") - 0.05, base_gb=5.38, color=INK)
    R.add(label("+ CONTEXT = WORKING MEMORY", 30, WHITE, INK), 340, 500, w(k, "working") - 0.1, enter="pop", dur_in=0.2)
    term = R.add(terminal(620, 260, "ollama ps"), 340, 760, w(k, "forty") - 0.2, enter="drop", dur_in=0.2)
    R.typed("SIZE     CONTEXT\n6.6 GB   40960", -270, -30, w(k, "forty"), 0.8, size=34, color=WHITE, parent=term)
    R.counter(["5.4", "5.8", "6.2", "6.6 GB"], 340, 1060, w(k, "six") - 0.1, 0.8, size=130, color=INK, last_color=ACCENT)
    R.end(k, (1.0, 1.05, 600, 860))

    # 6 it fits - the whole model should sit in VRAM; spill to RAM and speed falls off a cliff
    k = 6
    R.beat(k)
    R.add(tank(), TANK_X, TANK_BOTTOM - TANK_H / 2 - 25, S(k), sfx=False)
    R.add(block(5.38, "MODEL"), TANK_X, TANK_BOTTOM - 5.38 * GB / 2, S(k), sfx=False)
    R.add(block(1.2, "CONTEXT", INK), TANK_X, TANK_BOTTOM - 5.38 * GB - 0.6 * GB, S(k), sfx=False)
    R.add(stamp("FITS", 110, rot=-8), 330, 500, w(k, "fits") - 0.05, enter="stamp", dur_in=0.2)
    R.add(chip("VRAM = fast", 44, WHITE, ACCENT, outline=ACCENT), 330, 700, w(k, "VRAM") - 0.05, enter="pop", dur_in=0.2)
    R.add(chip("RAM = slow", 44), 330, 820, w(k, "RAM") - 0.05, enter="pop", dur_in=0.2)
    cliff = Image.new("RGBA", (480, 260))
    d = ImageDraw.Draw(cliff)
    d.line((10, 40, 240, 40, 270, 230, 470, 230), fill=ACCENT + (255,), width=10, joint="curve")
    d.text((10, 0), "speed", font=L.font("mono", 26), fill=INK + (255,))
    R.add(cliff, 330, 1060, w(k, "speed") - 0.1, enter="wipe", dur_in=0.5)
    R.add(label("OFF A CLIFF", 30, WHITE, INK), 450, 1220, w(k, "cliff") - 0.1, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 600, 860))

    # 7 rule 2: every token reads every weight once -> smaller files are faster
    k = 7
    R.beat(k)
    R.add(label("RULE 2", 36, WHITE, ACCENT), 540, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(text("EVERY TOKEN READS\nEVERY WEIGHT ONCE", 84, INK, spacing=0), 540, 600, S(k) + 0.2,
          enter="stamp", dur_in=0.2)
    R.add(box(420, 200, "17 GB", 90, kind="display"), 280, 900, w(k, "smaller") - 0.1, enter="pop", dur_in=0.2)
    R.add(box(260, 130, "5.4 GB", 60, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 800, 900,
          w(k, "smaller") + 0.05, enter="pop", dur_in=0.2)
    R.add(mono("slower", 30), 280, 1040, w(k, "faster") - 0.3, enter="fade", dur_in=0.2, sfx=False)
    R.add(mono("faster", 30), 800, 1010, w(k, "faster") - 0.3, enter="fade", dur_in=0.2, sfx=False)
    R.add(stamp("SMALLER = FASTER", 64, rot=-6), 540, 1200, w(k, "faster") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    R.teaser(8, "suitcase", "SHRINK A MODEL TO A THIRD", prop_h=330, rot=-4)
    return R.finish(drops=[S(3), S(6)])


if __name__ == "__main__":
    print(len(build().layers))
