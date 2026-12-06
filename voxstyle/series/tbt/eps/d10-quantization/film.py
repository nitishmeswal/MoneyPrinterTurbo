"""TOKEN BY TOKEN, day 10 (UNDER THE HOOD): quantization. Real file sizes of the same model on Hugging Face
(mradermacher/...-heretic-GGUF): f16 17.14, Q8_0 9.11, Q6_K 7.04, Q4_K_M 5.38, Q2_K 3.65 GB."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, terminal, text  # noqa: E402
import look as L  # noqa: E402

SIZES = [("F16", 17.14, None), ("Q8_0", 9.11, "Eight"), ("Q6_K", 7.04, "Six"), ("Q4_K_M", 5.38, "Four"),
         ("Q2_K", 3.65, "Two")]


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: 17 GB vs 5 GB, same model, same brain. what happened?
    k = 1
    R.beat(k, "accent")
    R.add(box(420, 300, "17 GB", 130, kind="display"), 280, 560, 0, rot=-3)
    R.add(box(300, 210, "5 GB", 100, kind="display", bg=INK, fg=WHITE, outline=INK), 820, 600, w(k, "five") - 0.1,
          enter="pop", dur_in=0.22, rot=4)
    R.add(text("SAME MODEL.\nSAME BRAIN.", 110, WHITE, spacing=0), 540, 920, w(k, "Same") - 0.05, enter="stamp",
          dur_in=0.2)
    R.add(stamp("WHAT HAPPENED?", 70, rot=-6, color=WHITE), 540, 1200, w(k, "happened") - 0.15, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 quantization = careful rounding
    k = 2
    R.beat(k)
    R.add(text("QUANTIZATION", 130, ACCENT), 540, 480, S(k) + 0.02, enter="stamp", dur_in=0.22)
    R.add(cut("suitcase", width=700), 540, 860, S(k) + 0.15, enter="drop", dur_in=0.25, sfx="paper", rot=-3)
    R.add(label("= ROUNDING, VERY CAREFULLY", 38, WHITE, INK), 540, 1200, w(k, "rounding") - 0.05, enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 16-bit 3.14159 -> fewer bits 3.14
    k = 3
    R.beat(k)
    R.add(label("ONE WEIGHT", 34, WHITE, INK), 540, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(chip("16 bits", 40), 200, 600, w(k, "sixteen") - 0.05, enter="pop", dur_in=0.2)
    R.add(kit.dots(16, 1, cell=34, gap=8, color=INK), 640, 600, w(k, "sixteen"), enter="wipe", dur_in=0.3)
    R.add(text("3.14159", 220, INK), 540, 800, w(k, "three") - 0.05, enter="stamp", dur_in=0.2)
    R.add(chip("fewer bits", 40, WHITE, ACCENT, outline=ACCENT), 200, 1010, w(k, "fewer") - 0.05, enter="pop", dur_in=0.2)
    R.add(kit.dots(4, 1, cell=34, gap=8, color=ACCENT), 470, 1010, w(k, "fewer"), enter="wipe", dur_in=0.2)
    R.add(L.scribble_line(330, width=14, seed=4), 700, 815, w(k, "three", 2) - 0.1, enter="wipe", dur_in=0.25, boil=0)
    R.add(text("3.14", 200, ACCENT), 540, 1180, w(k, "three", 2), enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 4 real sizes: 8-bit 9.1, 6-bit 7.0, 4-bit 5.4, 2-bit 3.7 (vs 17.1)
    k = 4
    R.beat(k)
    R.add(label("SAME MODEL, REAL FILE SIZES", 32, WHITE, INK), 540, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    for i, (name, gb, cue) in enumerate(SIZES):
        y = 600 + i * 135
        t = S(k) + 0.1 if cue is None else w(k, cue) - 0.1
        hot = name == "Q4_K_M"
        R.add(chip(name, 34, WHITE if hot else INK, ACCENT if hot else WHITE, outline=ACCENT if hot else None), 140, y, t,
              enter="pop", dur_in=0.18)
        R.grow_bar(260, y, 560, 46, gb / 17.14, t + 0.05, dur=0.35, color=ACCENT if hot else INK)
        R.add(L.text_img(f"{gb:.2f} GB", L.font("bold", 30), INK + (255,), pad=2), 940, y, t + 0.3, enter="fade",
              dur_in=0.15, sfx=False)
    R.add(label("ALMOST IDENTICAL", 26, WHITE, INK), 700, 735, w(k, "almost") - 0.05, enter="pop", dur_in=0.2, rot=-3)
    R.add(mono("Hugging Face · mradermacher GGUF", 22), 540, 1270, w(k, "Two"), enter="fade", dur_in=0.2, sfx=False)
    R.end(k, (1.0, 1.05, 540, 860))

    # 5 rounded in small groups, each with its own scale
    k = 5
    R.beat(k)
    R.add(text("THE CLEVER PART", 96, INK), 540, 470, S(k) + 0.03, enter="stamp", dur_in=0.2)
    vals = ["0.12", "-0.08", "0.31", "0.05", "-1.4", "2.2", "0.9", "-3.1"]
    for i, v in enumerate(vals):
        x = 140 + (i % 4) * 135 + (i // 4) * 0
        y = 720 if i < 4 else 1000
        R.add(chip(v, 34), x + (0 if i < 4 else 260), y, w(k, "groups") - 0.2 + 0.04 * i, enter="pop", dur_in=0.15,
              sfx=i % 4 == 0 and "pop")
    R.add(label("GROUP 1 · scale x0.03", 30, WHITE, ACCENT), 360, 620, w(k, "scale") - 0.1, enter="pop", dur_in=0.2)
    R.add(label("GROUP 2 · scale x0.25", 30, WHITE, ACCENT), 620, 900, w(k, "scale"), enter="pop", dur_in=0.2)
    R.add(stamp("DETAIL SURVIVES", 64, rot=-6), 540, 1200, w(k, "survives") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 6 too far = dumb (2-bit slurs); 4-bit is the sweet spot
    k = 6
    R.beat(k)
    meter = [("16-bit", 0.98, INK), ("8-bit", 0.97, INK), ("4-bit", 0.92, ACCENT), ("2-bit", 0.6, INK)]
    R.add(label("QUALITY (ROUGH GUIDE)", 32, WHITE, INK), 540, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    for i, (name, q, col) in enumerate(meter):
        y = 600 + i * 140
        R.add(chip(name, 38), 160, y, S(k) + 0.1 + 0.08 * i, enter="pop", dur_in=0.15)
        R.grow_bar(300, y, 640, 48, q, S(k) + 0.2 + 0.08 * i, dur=0.4, color=col)
    R.add(stamp("SLUR", 70, rot=8, color=INK), 860, 1020, w(k, "slur") - 0.1, enter="stamp", dur_in=0.2)
    R.add(L.ring(900, 130, seed=3), 560, 880, w(k, "sweet") - 0.1, enter="sweep", dur_in=0.45, boil=0)
    R.add(text("SWEET SPOT", 110, ACCENT), 540, 1200, w(k, "sweet") , enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 7 the codes on Hugging Face: Q8, Q4_K_M, Q2_K = the bit depth
    k = 7
    R.beat(k, "kraft")
    term = R.add(terminal(940, 420, "huggingface.co · files"), 540, 700, S(k) + 0.03, enter="drop", dur_in=0.2)
    lines = ["...heretic.Q8_0.gguf     9.11 GB", "...heretic.Q4_K_M.gguf   5.38 GB", "...heretic.Q2_K.gguf     3.65 GB"]
    for i, (s, cue) in enumerate(zip(lines, ["Q8", "Q4", "Q2"])):
        R.typed(s, -440, -90 + i * 80, w(k, cue) - 0.2, 0.4, size=32, color=WHITE, parent=term)
    R.add(cut("magnifier", height=230), 940, 1070, w(k, "bit") - 0.3, enter=("slide", "right"), dist=500, rot=-20)
    R.add(text("= BIT DEPTH", 120, INK), 470, 1060, w(k, "bit") - 0.05, enter="stamp", dur_in=0.2)
    R.add(label("NOW YOU CAN READ THEM", 38, WHITE, ACCENT), 540, 1220, w(k, "read") - 0.1, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    R.teaser(8, "laptop", "RUN ONE ON YOUR OWN PC", prop_h=320, rot=-3)
    return R.finish(drops=[S(2), S(6)])


if __name__ == "__main__":
    print(len(build().layers))
