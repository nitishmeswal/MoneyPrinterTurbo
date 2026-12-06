"""TOKEN BY TOKEN, day 5 (EXPLAINED): your AI has goldfish memory - stateless calls + the context window."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, text  # noqa: E402
import look as L  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

CHAT = ["you: hey, I'm Sam", "ai: hi Sam!", "you: I'm building an app", "ai: nice, what kind?",
        "you: a budget tracker", "ai: got it"]


def chat_panel(lines=CHAT, w=460, h=560, seed=12):
    p = panel(w, h, WHITE, seed=seed)
    y = 30 + 40
    for i, s in enumerate(lines):
        mine = s.startswith("you")
        t = L.text_img(s, L.font("mono", 26), (WHITE if mine else INK) + (255,), pad=10)
        bub = Image.new("RGBA", (t.width + 8, t.height + 4))
        ImageDraw.Draw(bub).rounded_rectangle((0, 0, bub.width - 1, bub.height - 1), radius=14,
                                              fill=(ACCENT if mine else (232, 226, 214)) + (255,))
        bub.alpha_composite(t, (4, 2))
        p.alpha_composite(bub, (30 + (w - bub.width - 24 if mine else 24), y))
        y += bub.height + 22
    return p


def window_frame(w, h):
    im = Image.new("RGBA", (w + 20, h + 20))
    d = ImageDraw.Draw(im)
    for i in range(0, w, 28):                                    # dashed frame
        d.line((10 + i, 10, 10 + min(i + 16, w), 10), fill=ACCENT + (255,), width=8)
        d.line((10 + i, 10 + h, 10 + min(i + 16, w), 10 + h), fill=ACCENT + (255,), width=8)
    for i in range(0, h, 28):
        d.line((10, 10 + i, 10, 10 + min(i + 16, h)), fill=ACCENT + (255,), width=8)
        d.line((10 + w, 10 + i, 10 + w, 10 + min(i + 16, h)), fill=ACCENT + (255,), width=8)
    return im


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: your AI doesn't remember you
    k = 1
    R.beat(k, "accent")
    R.add(text("YOUR AI DOESN'T", 104, WHITE), 540, 440, 0, boil=0.2)
    R.add(text("REMEMBER YOU", 132, WHITE), 540, 570, 0, boil=0.2)
    R.add(cut("goldfish", height=560), 540, 940, 0, rot=-4)
    R.add(stamp("NOT EVEN YOUR LAST MESSAGE", 46, rot=-6, color=WHITE), 540, 1250, w(k, "Not") - 0.05, enter="stamp",
          dur_in=0.22)
    R.end(k, (1.0, 1.06, 540, 880))

    # 2 the secret: every send ships the WHOLE conversation back, from the top
    k = 2
    R.beat(k)
    R.add(label("THE SECRET", 36, WHITE, ACCENT), 540, 440, S(k) + 0.02, enter="pop", dur_in=0.2)
    cp = chat_panel()
    R.add(cp, 290, 820, S(k) + 0.08, enter="drop", dur_in=0.25, sfx="paper", rot=-2)
    R.add(chip("SEND", 44, WHITE, INK), 290, 1150, w(k, "send") - 0.05, enter="stamp", dur_in=0.18)
    R.add(L.ring(520, 640, seed=5), 290, 820, w(k, "entire") - 0.05, enter="sweep", dur_in=0.5, boil=0)
    R.add(kit.arrow(120, 0), 640, 820, w(k, "back") - 0.05, enter="wipe", dur_in=0.2)
    R.add(box(260, 200, "MODEL", 60, kind="display"), 870, 820, w(k, "model") - 0.1, enter="pop", dur_in=0.2)
    R.add(stamp("FROM THE TOP. EVERY TIME.", 44, rot=-5), 540, 1250, w(k, "top") - 0.1, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 3 it reads it all, writes one reply, forgets everything
    k = 3
    R.beat(k)
    R.add(box(300, 200, "MODEL", 64, kind="display"), 540, 560, S(k) + 0.02, sfx=False)
    cp = chat_panel(w=420, h=520)
    R.add(cp, 540, 1000, S(k) + 0.05, enter="drop", dur_in=0.2, sfx="paper", ghost_img=L.ghost(cp),
          t1=w(k, "forgets") - 0.05, exit="ghost", dur_out=0.6)
    R.add(chip("1 reply", 44, WHITE, ACCENT, outline=ACCENT), 860, 560, w(k, "writes"), enter="pop", dur_in=0.2)
    R.add(stamp("NO MEMORY", 84, rot=-8), 540, 1000, w(k, "No") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 4 the context window: 262,144 tokens on my PC, about two novels
    k = 4
    R.beat(k)
    R.add(text("CONTEXT WINDOW", 104, ACCENT), 540, 450, w(k, "context") - 0.1, enter="stamp", dur_in=0.22)
    R.add(window_frame(900, 330), 540, 700, w(k, "window") - 0.05, enter="wipe", dur_in=0.35)
    for i in range(12):
        R.add(chip("tok", 30), 140 + (i % 6) * 160, 620 + (i // 6) * 150, w(k, "counted") + 0.05 * i, enter="pop",
              dur_in=0.15, sfx=i % 4 == 0 and "pop")
    R.add(label("THE MODEL ON MY PC", 30, WHITE, INK), 540, 950, w(k, "model") - 0.05, enter="pop", dur_in=0.2)
    R.counter(["0", "9,000", "64,000", "180,000", "262,144"], 540, 1080, w(k, "two") - 0.1, 0.9, size=150, color=INK,
              last_color=ACCENT)
    R.add(cut("books", height=210), 240, 1230, w(k, "novels") - 0.25, enter="pop", dur_in=0.2)
    R.add(label("≈ 2 NOVELS", 40, WHITE, ACCENT), 560, 1240, w(k, "novels") - 0.1, enter="pop", dur_in=0.2, rot=-2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 5 past the window, the oldest messages fall off the edge
    k = 5
    R.beat(k)
    R.add(window_frame(900, 160), 540, 800, S(k) + 0.02, sfx=False)
    R.add(label("WINDOW", 30, WHITE, ACCENT), 160, 680, S(k) + 0.02, sfx=False)
    msgs = ["msg 1", "msg 2", "msg 3", "msg 4", "msg 5"]
    fall = w(k, "fall") - 0.1
    for i, m in enumerate(msgs):
        R.add(chip(m, 34), 180 + i * 180, 800, S(k) + 0.05 + 0.06 * i, enter="pop", dur_in=0.15,
              t1=fall + 0.12 * i if i < 2 else None, exit=("slide", "down", 900) if i < 2 else None, dur_out=0.5)
    for i, m in enumerate(["msg 6", "msg 7"]):
        R.add(chip(m, 34, WHITE, ACCENT, outline=ACCENT), 720 + i * 180, 1000, fall + 0.3 + 0.15 * i,
              enter=("slide", "right"), dist=500, dur_in=0.25)
    R.add(text("OLDEST FALLS OFF", 80, INK), 540, 520, w(k, "oldest") - 0.05, enter="stamp", dur_in=0.2)
    R.add(stamp("\"WHAT DID I SAY AN HOUR AGO?\"", 40, rot=-4), 540, 1210, w(k, "forgets") - 0.05, enter="stamp",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 840))

    # 6 new chat: window empty, blank slate, your project + vibe gone
    k = 6
    R.beat(k)
    R.add(chip("+ New chat", 54, WHITE, INK), 540, 460, S(k) + 0.02, enter="stamp", dur_in=0.2)
    R.add(window_frame(900, 420), 540, 800, w(k, "Window") - 0.1, enter="wipe", dur_in=0.25)
    R.add(text("(EMPTY)", 90, (180, 172, 160)), 540, 800, w(k, "empty") - 0.05, enter="fade", dur_in=0.2)
    for i, (s, cue) in enumerate([("your project", "project"), ("your vibe", "vibe")]):
        c = chip(s, 42)
        R.add(c, 300 + i * 440, 1130, w(k, cue) - 0.3, enter="pop", dur_in=0.15, ghost_img=L.ghost(c),
              t1=w(k, "gone") - 0.1 + 0.1 * i, exit="ghost", dur_out=0.4)
    R.add(stamp("GONE", 90, rot=-8), 540, 1240, w(k, "gone") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 7 memory features: a trick - saved notes quietly pasted into the window
    k = 7
    R.beat(k)
    R.add(text("\"MEMORY\" = A TRICK", 96, INK), 540, 450, w(k, "trick") - 0.15, enter="stamp", dur_in=0.2)
    R.add(cut("notes", height=320), 250, 760, w(k, "saves") - 0.1, enter="pop", dur_in=0.22, rot=-8)
    note = R.add(panel(380, 200, (255, 236, 150), seed=7), 290, 1030, w(k, "notes") - 0.05, enter="drop", dur_in=0.2,
                 rot=-3, sfx="paper")
    R.typed("name: Sam\nbuilding: budget app\nlikes: short answers", -170, -75, w(k, "notes"), 1.0, size=26,
            parent=note)
    R.add(kit.arrow(120, 0), 560, 900, w(k, "quietly"), enter="wipe", dur_in=0.2)
    R.add(window_frame(300, 420), 840, 900, w(k, "pastes") - 0.3, enter="wipe", dur_in=0.25)
    R.add(chip("notes", 36, WHITE, ACCENT, outline=ACCENT), 840, 760, w(k, "pastes"), enter=("slide", "left"),
          dist=400, dur_in=0.25)
    for i in range(3):
        R.add(chip("chat", 32), 840, 860 + i * 90, w(k, "window") + 0.05 * i, enter="pop", dur_in=0.15)
    R.end(k, (1.0, 1.05, 540, 860))

    R.teaser(8, "engine", "WE OPEN THE HOOD", prop_h=330, rot=0)
    return R.finish(drops=[S(2), S(6)], calm=[(S(3), R.E(3))])


if __name__ == "__main__":
    print(len(build().layers))
