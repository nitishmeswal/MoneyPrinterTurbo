"""TOKEN BY TOKEN, day 11 (TRY IT): run your own AI in 3 steps. Terminal output is from this PC (2026-11-27):
ollama list qwen3:8b 5.2 GB; Modelfile FROM/PARAMETER; SHA256 b4363b57...7a65 matched Hugging Face after a mangled
download had grown to 6,650,705,370 bytes; ollama ps -> 6.6 GB, 100% GPU, 40960."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, terminal, text  # noqa: E402
import look as L  # noqa: E402

GREEN = (110, 210, 120)


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: run an AI on your own computer tonight. free, offline, private. 3 steps.
    k = 1
    R.beat(k, "ink")
    R.add(text("RUN YOUR OWN AI", 120, WHITE), 540, 450, 0, boil=0.2, z=2)
    R.add(text("TONIGHT", 150, ACCENT), 540, 580, 0, boil=0.2, z=2)
    R.add(cut("laptop", width=560), 540, 890, 0, rot=-3)
    for i, (s, cue) in enumerate([("FREE", "Free"), ("OFFLINE", "offline"), ("PRIVATE", "private")]):
        R.add(chip(s, 44, INK, WHITE), 220 + i * 320, 1120, w(k, cue) - 0.05, enter="stamp", dur_in=0.18)
    R.add(stamp("3 STEPS", 70, rot=-7, color=WHITE), 540, 1250, w(k, "Three") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 STEP 1 install Ollama from ollama.com
    k = 2
    R.beat(k)
    R.chapter("STEP 1", "INSTALL OLLAMA", S(k) + 0.02)
    R.add(cut("llama", height=520), 300, 930, w(k, "Ollama") - 0.1, enter=("slide", "left"), dist=600)
    R.add(chip("ollama.com", 50, WHITE, ACCENT, outline=ACCENT), 760, 820, w(k, "ollama", 2) - 0.05, enter="pop",
          dur_in=0.2)
    R.add(label("LOADS + RUNS MODELS", 32, WHITE, INK), 760, 960, w(k, "loads") - 0.05, enter="pop", dur_in=0.2)
    R.add(mono("(a real llama, not their logo)", 22), 300, 1230, w(k, "app"), enter="fade", dur_in=0.2, sfx=False)
    R.end(k, (1.0, 1.05, 540, 860))

    # 3 STEP 2 ollama run qwen3:8b -> downloads ~5 GB -> chat
    k = 3
    R.beat(k, "kraft")
    R.chapter("STEP 2", "OPEN A TERMINAL", S(k) + 0.02)
    term = R.add(terminal(940, 520, "terminal"), 540, 920, w(k, "terminal") - 0.1, enter="drop", dur_in=0.22)
    R.typed("> ollama run qwen3:8b", -440, -150, w(k, "ollama"), we(k, "8b") - w(k, "ollama"), size=40, color=WHITE,
            parent=term)
    R.typed("pulling manifest\npulling 5.2 GB  ############ 100%", -440, -60, w(k, "downloads"), 1.2, size=30,
            color=GREEN, parent=term)
    R.typed(">>> Send a message (/? for help)", -440, 90, w(k, "chat") - 0.2, 0.5, size=32, color=WHITE, parent=term)
    R.end(k, (1.0, 1.05, 540, 880))

    # 4 STEP 3 talk to it - no internet, nothing leaves your machine
    k = 4
    R.beat(k, "kraft")
    R.chapter("STEP 3", "TALK TO IT", S(k) + 0.02)
    term = R.add(terminal(940, 380, "qwen3:8b"), 540, 800, S(k) + 0.1, enter="drop", dur_in=0.2)
    R.typed(">>> explain tokens like I'm 12", -440, -100, S(k) + 0.25, 0.8, size=34, color=WHITE, parent=term)
    R.typed("Tokens are little chunks of text\nthe AI reads, like puzzle pieces...", -440, 0, w(k, "talk") + 0.2, 1.2,
            size=32, color=GREEN, parent=term)
    R.add(cut("house", width=300), 220, 1150, w(k, "internet") - 0.1, enter="pop", dur_in=0.2)
    R.add(stamp("NO INTERNET NEEDED", 54, rot=-6), 650, 1110, w(k, "internet") - 0.05, enter="stamp", dur_in=0.2)
    R.add(label("NOTHING LEAVES YOUR MACHINE", 30, WHITE, INK), 650, 1240, w(k, "Nothing") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 5 any GGUF from Hugging Face: two-line Modelfile + ollama create
    k = 5
    R.beat(k, "kraft")
    R.add(label("NOT IN THE LIBRARY?", 36, WHITE, INK), 540, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(chip("model.gguf  <- Hugging Face", 40, WHITE, ACCENT, outline=ACCENT), 540, 570, w(k, "GGUF") - 0.1,
          enter="pop", dur_in=0.2)
    mf = R.add(panel(800, 190, WHITE, seed=8), 540, 760, w(k, "Modelfile") - 0.3, enter="drop", dur_in=0.2, sfx="paper")
    R.add(L.text_img("Modelfile", L.font("bold", 28), INK + (255,), pad=0), -300, -60, w(k, "Modelfile") - 0.3,
          parent=mf, sfx=False)
    R.typed("FROM ./model.gguf\nPARAMETER num_ctx 40960", -360, -20, w(k, "two-line"), 0.9, size=34, parent=mf)
    term = R.add(terminal(940, 250, "terminal"), 540, 1080, w(k, "create") - 0.5, enter="drop", dur_in=0.2)
    R.typed("> ollama create my-model -f Modelfile\nsuccess", -440, -40, w(k, "create") - 0.3, 0.9, size=32,
            color=WHITE, parent=term)
    R.end(k, (1.0, 1.05, 540, 860))

    # 6 pro tip: checksum - my download got mangled; the SHA-256 told me it was fixed
    k = 6
    R.beat(k, "kraft")
    R.add(label("PRO TIP", 36, WHITE, ACCENT), 540, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(text("CHECK THE CHECKSUM", 92, INK), 540, 560, S(k) + 0.2, enter="stamp", dur_in=0.2)
    R.add(chip("my file: 6.65 GB ?!", 40), 300, 700, w(k, "mangled") - 0.1, enter="stamp", dur_in=0.2, rot=-4)
    term = R.add(terminal(940, 330, "sha256"), 540, 950, w(k, "mangled") + 0.4, enter="drop", dur_in=0.2)
    R.typed("hugging face  b4363b57…3fd7a65\nmy file       b4363b57…3fd7a65", -440, -50, w(k, "checksum", 2) - 0.2, 1.1,
            size=32, color=WHITE, parent=term)
    R.add(stamp("MATCH = FIXED", 64, rot=-6), 540, 1220, w(k, "fixed") - 0.1, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 7 ollama ps: 100% GPU = flying (real output)
    k = 7
    R.beat(k, "kraft")
    term = R.add(terminal(960, 330, "ollama ps"), 540, 700, S(k) + 0.03, enter="drop", dur_in=0.2)
    R.typed("> ollama ps\nNAME                    SIZE    PROCESSOR\ndsv4-qwen35-9b-heretic  6.6 GB  100% GPU", -450, -80,
            S(k) + 0.1, 1.3, size=28, color=WHITE, parent=term)
    R.add(L.ring(220, 80, seed=6), 660, 700, w(k, "GPU") - 0.1, enter="sweep", dur_in=0.4, boil=0)
    R.add(text("100% GPU", 160, ACCENT), 540, 1000, w(k, "One") - 0.05, enter="stamp", dur_in=0.2)
    R.add(stamp("YOU'RE FLYING", 72, rot=-6), 540, 1200, w(k, "flying") - 0.1, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    R.teaser(8, "dice", "SAME QUESTION, DIFFERENT ANSWERS", prop_h=320, rot=-8)
    return R.finish(drops=[S(2), S(7)])


if __name__ == "__main__":
    print(len(build().layers))
