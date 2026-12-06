"""In Flayel: MATCH MATCH (the AI video studio on one PC). Stills are real POWER LEVEL: 4 ep02 frames."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402

STILLS = r"C:\AI\realdrama-raw\powerlevel4-ep02\stills"
GREEN, GREY, AMBER = (120, 214, 140), (170, 176, 190), (240, 190, 70)


def still(shot, width, seed=7):
    return kit.photo(None, width, seed=seed, path=os.path.join(STILLS, shot))


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: a whole film studio on one gaming PC
    k = 1
    R.beat(k, "accent")
    R.add(text("A WHOLE\nFILM STUDIO", 130, WHITE, spacing=0), 540, 520, 0, depth=0.8, boil=0.2)
    R.add(cut("projector", height=330), 300, 900, 0.15, enter="pop", dur_in=0.25, rot=-6)
    R.add(cut("gpu", width=420), 760, 960, w(k, "gaming") - 0.2, enter="pop", dur_in=0.25, rot=5)
    R.add(stamp("ON ONE PC", 100, rot=-7, color=WHITE), 540, 1220, w(k, "PC") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 THE TURN: Match Match, Ship Score 28 in Flayel
    k = 2
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=640, height=400)
    R.add(text("MATCH MATCH", 150, INK), 540, 930, max(t2 - 0.3, w(k, "Match") - 0.1), enter="stamp", dur_in=0.22)
    R.counter(["0", "9", "19", "28"], 540, 1130, max(t2, w(k, "Score") - 0.2), 0.45, size=170, color=INK,
              last_color=ACCENT)
    R.add(label("SHIP SCORE IN FLAYEL", 30, WHITE, INK), 540, 1280, max(t2 + 0.5, w(k, "twenty-eight")), enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 900))

    # 3 one 12 GB card: Z-Image stills, LTX-2.5 video + voices in one pass
    k = 3
    R.beat(k)
    R.add(cut("gpu", width=420), 260, 480, S(k) + 0.03, enter="pop", dur_in=0.22, rot=-4)
    R.add(label("12 GB", 50, WHITE, ACCENT), 260, 620, w(k, "twelve-gigabyte") - 0.05, enter="pop", dur_in=0.2)
    R.add(still("s014_a.png", 460, seed=3), 790, 560, w(k, "Stills") - 0.1, enter="drop", dur_in=0.22, sfx="paper", rot=3)
    R.add(chip("Z-Image: the still", 36), 790, 760, w(k, "Z-Image") - 0.05, enter="pop", dur_in=0.2)
    R.add(chip("LTX-2.5", 52, WHITE, ACCENT, outline=ACCENT), 540, 950, w(k, "LTX") - 0.05, enter="pop", dur_in=0.2)
    for i, (n, cue) in enumerate([("VIDEO", "video"), ("+ THE ACTORS' VOICES", "voices")]):
        R.add(label(n, 38, WHITE, INK), 540, 1070 + i * 90, w(k, cue) - 0.05, enter=("slide", "up"), dist=200,
              dur_in=0.2)
    R.add(stamp("ONE PASS", 80, rot=-7), 820, 1260, w(k, "pass") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 860))

    # 4 Whisper checks every clip against the script; bad takes get re-rendered
    k = 4
    R.beat(k)
    R.add(text("WHISPER CHECKS\nEVERY CLIP", 100, INK, spacing=0), 540, 500, S(k) + 0.03, enter="drop", dur_in=0.22)
    term = R.add(kit.terminal(960, 460, "build.py powerlevel4.ep02 check"), 540, 930, w(k, "transcribes") - 0.1,
                 enter="drop", dur_in=0.22, sfx="paper", rot=-1)
    R.typed("s014  heard = script   PASS\ns027  heard = script   PASS\ns063  heard != script  RECLIP\ns064  heard = script   PASS",
            -440, -130, w(k, "checks"), we(k, "script") - w(k, "checks") + 0.3, size=36, color=GREY, parent=term)
    R.add(stamp("RENDERED AGAIN", 70, rot=-6), 540, 1260, w(k, "rendered") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 860))

    # 5 first show: POWER LEVEL: 4, a ten-minute AI drama, cut into shorts
    k = 5
    R.beat(k)
    R.add(text("POWER LEVEL: 4", 130, INK), 540, 450, w(k, "POWER") - 0.1, enter="stamp", dur_in=0.22)
    for i, (shot, x, y, r) in enumerate([("s021_a.png", 300, 760, -4), ("s027_a_f.png", 780, 760, 3),
                                         ("s056_b.png", 540, 1060, -2)]):
        R.add(still(shot, 470 if i < 2 else 520, seed=11 + i), x, y, w(k, "first") + 0.15 * i, enter="drop", dur_in=0.22,
              sfx="paper", rot=r)
    R.add(label("10-MINUTE AI DRAMA", 34, WHITE, INK), 540, 1210, w(k, "ten-minute") - 0.05, enter="pop", dur_in=0.2)
    R.add(chip("INTO SHORTS", 44, WHITE, ACCENT, kind="bold", outline=ACCENT), 540, 1300, w(k, "shorts") - 0.05,
          enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 the live studio viewer: the founder approves instead of asking
    k = 6
    R.beat(k)
    term = R.add(kit.terminal(960, 620, "studio viewer"), 540, 760, S(k) + 0.03, enter="drop", dur_in=0.22, sfx="paper",
                 rot=-1)
    rows = [("stills ........ done", GREEN), ("face pass ..... done", GREEN), ("clips ........ 61/106", AMBER),
            ("whisper check . waiting", GREY), ("final cut ..... waiting", GREY)]
    for i, (line, col) in enumerate(rows):
        R.add(L.text_img(line, L.font("mono", 38), col + (255,), pad=0), -60, -180 + i * 70, w(k, "stage") - 0.3 + 0.12 * i,
              enter="fade", dur_in=0.12, parent=term, boil=0, sfx="key")
    R.add(chip("[a] approve", 50, WHITE, ACCENT, outline=ACCENT), 540, 1180, w(k, "approves") - 0.1, enter="stamp",
          dur_in=0.22)
    R.add(label("INSTEAD OF ASKING", 34, WHITE, INK), 540, 1290, w(k, "asking") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 860))

    # 7 next step in Flayel
    k = 7
    R.beat(k, "accent")
    R.add(label("NEXT STEP IN FLAYEL", 40, ACCENT, WHITE), 540, 560, S(k) + 0.02, enter="pop", dur_in=0.2)
    R.add(text("WEB SERIES\nTWO", 170, WHITE, spacing=0), 540, 840, w(k, "web") - 0.1, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))
    return R.finish(drops=[S(2)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
