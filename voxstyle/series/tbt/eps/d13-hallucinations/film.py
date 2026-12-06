"""TOKEN BY TOKEN, day 13 (EXPLAINED): why AI lies with a straight face.
Mata v. Avianca (S.D.N.Y. 2023): the brief cited invented cases incl. 'Varghese v. China Southern Airlines' and
'Shaboon v. Egyptair'; lawyers sanctioned $5,000. The fake book/citation on screen are labelled as made-up examples."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, text  # noqa: E402
import look as L  # noqa: E402


def card(R, s, x, y, t0, rot=0, w=460, h=140, seed=3, size=30):
    p = R.add(panel(w, h, WHITE, seed=seed), x, y, t0, enter="drop", dur_in=0.2, rot=rot, sfx="paper")
    R.add(L.text_img(s, L.font("type", size), INK + (255,), pad=2), 0, 0, t0 + 0.05, parent=p, sfx=False, boil=0)
    return p


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: invents a book, a quote, a court case - with total confidence
    k = 1
    R.beat(k, "accent")
    R.add(text("AI WILL MAKE IT UP", 104, WHITE), 540, 440, 0, boil=0.2)
    R.add(cut("crystalball", height=380), 300, 740, 0)
    card(R, "BOOK: \"The Silent\nAlgorithm\" (2019)", 270, 1010, w(k, "book") - 0.1, rot=-4, seed=4)
    card(R, "QUOTE: \"...\" — Einstein\n(he never said it)", 810, 1010, w(k, "quote") - 0.1, rot=3, seed=5)
    card(R, "CASE: Varghese v.\nChina Southern Airlines", 540, 1180, w(k, "court") - 0.1, rot=-1, seed=6, w=520)
    R.add(stamp("TOTAL CONFIDENCE", 48, rot=-7, color=WHITE), 760, 720, w(k, "confidence") - 0.1, enter="stamp",
          dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 880))

    # 2 2023: NY lawyers filed a brief of invented cases - fined
    k = 2
    R.beat(k)
    R.add(text("NEW YORK, 2023", 100, INK), 540, 450, S(k) + 0.03, enter="stamp", dur_in=0.2)
    R.add(cut("lawyer", height=640), 250, 900, w(k, "lawyers") - 0.1, enter=("slide", "left"), dist=600)
    brief = R.add(panel(520, 460, WHITE, seed=14), 760, 820, w(k, "brief") - 0.1, enter="drop", dur_in=0.2, sfx="paper",
                  rot=2)
    R.add(L.text_img("BRIEF", L.font("display", 60), INK + (255,), pad=0), 0, -170, w(k, "brief"), parent=brief,
          sfx=False)
    R.typed("Varghese v. China\nSouthern Airlines\n\nShaboon v. Egyptair\n\n...", -220, -110, w(k, "court") - 0.1, 1.2,
            size=30, parent=brief)
    R.add(stamp("MADE UP BY CHATGPT", 44, rot=-10), 760, 860, w(k, "made") - 0.1, enter="stamp", dur_in=0.2)
    R.add(cut("gavel", width=330), 840, 1180, w(k, "fined") - 0.25, enter="drop", dur_in=0.2, rot=-8)
    R.add(text("FINED $5,000", 84, ACCENT), 400, 1230, w(k, "fined") - 0.05, enter="stamp", dur_in=0.2)
    R.add(mono("Mata v. Avianca, S.D.N.Y., June 2023", 22), 540, 1300, w(k, "fined") + 0.2, enter="fade", dur_in=0.2,
          sfx=False)
    R.end(k, (1.0, 1.05, 540, 860))

    # 3 why: a next-token guesser, trained to sound right, not to be checked
    k = 3
    R.beat(k)
    R.add(chip("next-token guesser", 54, WHITE, ACCENT, outline=ACCENT), 540, 480, w(k, "next-token") - 0.1,
          enter="stamp", dur_in=0.2)
    R.add(box(420, 300, "SOUNDS\nRIGHT", 90, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 290, 820,
          w(k, "sounds") - 0.1, enter="pop", dur_in=0.2)
    R.add(text("✓", 140, ACCENT, kind="sans"), 290, 1060, w(k, "sounds") + 0.2, enter="stamp", dur_in=0.2)
    R.add(box(420, 300, "CHECKED", 90, kind="display"), 790, 820, w(k, "checked") - 0.15, enter="pop", dur_in=0.2)
    R.add(text("✗", 140, INK, kind="sans"), 790, 1060, w(k, "checked") + 0.05, enter="stamp", dur_in=0.2)
    R.add(label("TRAINED FOR ONE, NOT THE OTHER", 30, WHITE, INK), 540, 1230, w(k, "checked") + 0.2, enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 840))

    # 4 barely saw it -> no "I don't know" -> a citation-shaped thing
    k = 4
    R.beat(k)
    R.add(chip("\"I don't know\"", 58), 540, 470, w(k, "rarely") - 0.1, enter="pop", dur_in=0.2)
    R.add(L.scribble_line(460, width=12, seed=7), 540, 470, w(k, "know") + 0.1, enter="wipe", dur_in=0.25, boil=0)
    R.add(label("RARELY SAYS IT", 34, WHITE, INK), 540, 580, w(k, "rarely"), enter="pop", dur_in=0.2)
    c = card(R, "Smith, J. & Lee, K. (2021).\n\"Neural Pathways in\nModern Retail.\" Journal of\nApplied Things, 14(2), 44-61.",
             540, 860, w(k, "plausible-looking") - 0.2, rot=-2, w=760, h=260, seed=9, size=34)
    R.add(stamp("CITATION-SHAPED", 64, rot=-8), 560, 1130, w(k, "citation-shaped") - 0.05, enter="stamp", dur_in=0.2)
    R.add(mono("(made-up example: this paper does not exist)", 22), 540, 1250, w(k, "citation-shaped") + 0.2,
          enter="fade", dur_in=0.2, sfx=False)
    R.end(k, (1.0, 1.05, 540, 840))

    # 5 that's a hallucination: not a bug, a side effect
    k = 5
    R.beat(k, "ink")
    R.add(text("HALLUCINATION", 136, WHITE), 540, 600, w(k, "hallucination") - 0.1, enter="stamp", dur_in=0.22)
    R.add(label("NOT A BUG", 44, INK, WHITE), 540, 830, w(k, "bug") - 0.05, enter="pop", dur_in=0.2, rot=-3)
    R.add(label("A SIDE EFFECT OF HOW IT WORKS", 40, WHITE, ACCENT), 540, 980, w(k, "side") - 0.05, enter="pop",
          dur_in=0.2, rot=2)
    R.end(k, (1.02, 1.07, 540, 820))

    # 6 fix 1: give it the source / search first (RAG)
    k = 6
    R.beat(k)
    R.add(label("FIX 1", 36, WHITE, ACCENT), 540, 440, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(text("GIVE IT THE SOURCE", 100, INK), 540, 550, S(k) + 0.2, enter="stamp", dur_in=0.2)
    steps = [("QUESTION", "Paste", 200, 760), ("SEARCH", "searches", 540, 760), ("DOCS", "searches", 880, 760),
             ("MODEL", "answers", 380, 1000), ("ANSWER\n+ SOURCES", "found", 760, 1000)]
    for i, (name, cue, x, y) in enumerate(steps):
        hot = i == 4
        R.add(box(280, 150, name, 40, kind="display", bg=ACCENT if hot else WHITE, fg=WHITE if hot else INK,
                  outline=ACCENT if hot else INK), x, y, w(k, cue) - 0.1 + 0.15 * (i == 2), enter="pop", dur_in=0.2)
    for x, y, ang, cue in ((370, 760, 0, "searches"), (710, 760, 0, "first"), (630, 880, 225, "answers"),
                           (570, 1000, 0, "found")):
        R.add(kit.arrow(50, ang, color=INK, head=20, width=6), x, y, w(k, cue), enter="fade", dur_in=0.15)
    R.add(text("RAG", 120, ACCENT), 270, 1220, w(k, "RAG") - 0.05, enter="stamp", dur_in=0.2)
    R.add(mono("retrieval\naugmented\ngeneration", 28), 700, 1220, w(k, "retrieval"), enter="fade", dur_in=0.2,
          sfx=False)
    R.end(k, (1.0, 1.05, 540, 860))

    # 7 fix 2: ask for sources and click them; fix 3: never trust one answer
    k = 7
    R.beat(k)
    R.add(label("FIX 2", 36, WHITE, ACCENT), 300, 450, w(k, "two") - 0.1, enter="pop", dur_in=0.2)
    R.add(chip("ask for sources", 44), 300, 570, S(k) + 0.3, enter="pop", dur_in=0.2)
    R.add(chip("then CLICK them", 44, WHITE, INK), 300, 690, w(k, "click") - 0.05, enter="stamp", dur_in=0.2)
    R.add(cut("magnifier", height=330), 820, 620, S(k) + 0.4, enter=("slide", "right"), dist=500, rot=-15)
    R.add(label("FIX 3", 36, WHITE, ACCENT), 540, 880, w(k, "three") - 0.1, enter="pop", dur_in=0.2)
    R.add(text("NEVER TRUST\nONE ANSWER", 110, INK, spacing=0), 540, 1080, w(k, "never") - 0.05, enter="stamp",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    R.teaser(8, "padlock", "WHAT \"UNCENSORED\" AI REALLY MEANS", prop_h=340, rot=6)
    return R.finish(drops=[S(2), S(6)], calm=[(S(5), R.E(5))])


if __name__ == "__main__":
    print(len(build().layers))
