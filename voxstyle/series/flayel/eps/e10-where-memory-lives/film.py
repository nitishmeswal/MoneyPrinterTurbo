"""FLAYEL, EXPLAINED 10: where your memory lives (BFF, no keys in the browser, API-only DB access, RLS,
separate bird session, device list, per-IDE token: all from Flayel's architecture/decisions via MCP)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402


def browser(w=820, h=520):
    im = Image.new("RGBA", (w + 12, h + 12))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, 6 + w, 6 + h), radius=22, fill=WHITE + (255,), outline=INK + (255,), width=6)
    d.rectangle((6, 70, 6 + w, 76), fill=INK + (255,))
    for i, c in enumerate(((236, 95, 86), (240, 190, 70), (98, 200, 110))):
        d.ellipse((30 + i * 36, 28, 52 + i * 36, 50), fill=c + (255,))
    d.rounded_rectangle((170, 24, w - 30, 54), radius=14, fill=(236, 231, 220, 255))
    t = L.text_img("flayel.com", L.font("mono", 24), INK + (255,), pad=0)
    im.alpha_composite(t, (190, 26))
    return L.sticker(im, border=0, shadow=(5, 8), blur=7, shadow_alpha=0.28)


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: where does your memory actually live?
    k = 1
    R.beat(k, "accent")
    R.add(text("YOUR PROJECT\nMEMORY IS\nYOUR EDGE", 110, WHITE, spacing=0), 540, 560, 0, depth=0.8, boil=0.2)
    R.add(cut("safe", height=380), 540, 1010, w(k, "where") - 0.3, enter="pop", dur_in=0.25, rot=-4)
    R.add(stamp("WHERE?", 110, rot=-8, color=WHITE), 760, 1220, w(k, "live") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 THE TURN: not in your browser: no keys, no tokens, no config
    k = 2
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=640, height=380)
    br = R.add(browser(), 540, 900, max(t2 - 0.4, w(k, "browser") - 0.2), enter="drop", dur_in=0.22, sfx="paper")
    for i, (n, cue) in enumerate([("KEYS", "keys"), ("TOKENS", "tokens"), ("CONFIG", "config")]):
        c = R.add(chip(n, 44, kind="bold"), -260 + i * 260, 60, max(t2, w(k, cue) - 0.15), enter="pop", dur_in=0.18,
                  parent=br)
        R.add(L.scribble_line(220, width=12, seed=i), -260 + i * 260, 60, max(t2 + 0.2, w(k, cue) + 0.05), enter="wipe",
              dur_in=0.2, parent=br, boil=0)
    R.add(stamp("NONE IN HERE", 84, rot=-6), 540, 1250, max(t2 + 0.5, we(k, "config")), enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.04, 540, 900))

    # 3 it only talks to its own server: session in a sealed cookie
    k = 3
    R.beat(k)
    R.add(box(380, 170, "BROWSER", 64, kind="display"), 270, 520, S(k) + 0.03, enter="pop", dur_in=0.22)
    R.add(kit.arrow(160, 0, color=INK), 540, 520, w(k, "own") - 0.1, enter="wipe", dur_in=0.22)
    R.add(box(380, 170, "ITS OWN\nSERVER", 56, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 810, 520,
          w(k, "server") - 0.15, enter="pop", dur_in=0.22)
    R.add(cut("padlock", height=300), 330, 950, w(k, "sealed") - 0.15, enter="pop", dur_in=0.25, rot=-6)
    R.add(chip("httpOnly cookie", 42, WHITE, INK, outline=INK), 730, 930, w(k, "cookie") - 0.1, enter="pop", dur_in=0.2)
    R.add(label("YOUR SESSION, SEALED", 32, WHITE, ACCENT), 730, 1060, w(k, "cookie") + 0.1, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 760))

    # 4 only the API touches the database; every table checks row by row
    k = 4
    R.beat(k)
    R.add(box(360, 160, "FLAYEL API", 58, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 260, 470, S(k) + 0.03,
          enter="pop", dur_in=0.22)
    R.add(kit.arrow(160, 0, color=INK), 520, 470, w(k, "database") - 0.3, enter="wipe", dur_in=0.22)
    R.add(cut("servers", height=300), 800, 520, w(k, "database") - 0.15, enter="pop", dur_in=0.25)
    R.add(label("ONLY THE API", 34, WHITE, INK), 800, 700, w(k, "database"), enter="pop", dur_in=0.2)
    for i in range(4):
        y = 860 + i * 95
        R.add(box(560, 80, f"row {i + 1}", 34, kind="mono"), 420, y, w(k, "table") + 0.08 * i, enter="pop", dur_in=0.18)
        R.add(chip("YOURS?", 30, WHITE, ACCENT, kind="bold", outline=ACCENT), 830, y, w(k, "row") + 0.12 * i,
              enter="pop", dur_in=0.18)
    R.end(k, (1.0, 1.05, 540, 860))

    # 5 bird session, device list, IDE token
    k = 5
    R.beat(k)
    items = [(kit.bird(180), "THE BIRD:\nITS OWN SESSION", "bird", 520), (cut("phone", height=190), "EVERY DEVICE:\nONE LIST",
             "device", 830), (cut("keys", height=170), "EVERY IDE:\nITS OWN TOKEN", "IDE", 1130)]
    for i, (img, name, cue, y) in enumerate(items):
        R.add(img, 230, y, w(k, cue) - 0.1, enter="pop", dur_in=0.22, rot=(-5, 4, -3)[i])
        R.add(text(name, 64, INK, kind="display", spacing=0, align="left"), 640, y, w(k, cue) - 0.02,
              enter=("slide", "right"), dist=500, dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 locked where it lives
    k = 6
    R.beat(k, "accent")
    R.add(cut("safe", height=360), 540, 640, S(k) + 0.02, enter="pop", dur_in=0.22, rot=4)
    R.add(text("MEMORY YOU\nCAN TRUST", 110, WHITE, spacing=0), 540, 960, w(k, "trust") - 0.2, enter="stamp",
          dur_in=0.22)
    R.add(stamp("LOCKED WHERE IT LIVES", 64, rot=-6, color=WHITE), 540, 1190, w(k, "locked") - 0.05, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))
    return R.finish(drops=[S(2)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
