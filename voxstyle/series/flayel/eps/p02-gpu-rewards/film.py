"""In Flayel: GPU-REWARDS (idle-GPU network; facts from its Flayel session + gpu-rewards/BRAIN.md)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, panel, stamp, text, ui  # noqa: E402
import look as L  # noqa: E402

STILLS = r"C:\AI\realdrama-raw\powerlevel4-ep02\stills"


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: 1 second of AI video = 23.5 seconds of GPU
    k = 1
    R.beat(k, "accent")
    R.add(text("1 SECOND OF\nAI VIDEO", 130, WHITE, spacing=0), 540, 500, 0, depth=0.8, boil=0.2)
    R.add(text("=", 120, INK), 540, 730, w(k, "costs") - 0.05, enter="pop", dur_in=0.2)
    R.counter(["1 s", "6 s", "12 s", "19 s", "23.5 s"], 540, 900, w(k, "costs"), 0.7, size=200, color=WHITE,
              last_color=INK)
    R.add(label("OF GPU, ON THIS PC", 40, INK, WHITE), 540, 1080, w(k, "GPU") - 0.05, enter="pop", dur_in=0.2)
    R.add(cut("gpu", width=420), 540, 1260, w(k, "GPU") + 0.1, enter=("slide", "up"), dist=400, dur_in=0.25, rot=-3)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 a ten-minute episode keeps the card at 80+ degrees for hours
    k = 2
    R.beat(k)
    R.add(text("10-MINUTE\nEPISODE", 110, INK, spacing=0), 360, 520, S(k) + 0.03, enter="drop", dur_in=0.22)
    R.add(kit.thermometer(520, 0.88), 860, 640, w(k, "eighty-plus") - 0.4, enter="pop", dur_in=0.25)
    R.add(text("80+ °C", 120, ACCENT), 860, 960, w(k, "degrees") - 0.1, enter="stamp", dur_in=0.22)
    R.add(cut("hourglass", height=360), 330, 1020, w(k, "hours") - 0.3, enter="pop", dur_in=0.25, rot=-5)
    R.add(stamp("FOR HOURS", 90, rot=-6), 540, 1250, w(k, "hours") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))

    # 3 THE TURN: gpu-rewards: rent idle gaming GPUs from friends, overnight
    k = 3
    R.beat(k)
    t2 = R.sting(S(k) + 0.02, y=600, height=380)
    R.add(text("GPU-REWARDS", 140, INK), 540, 860, max(t2 - 0.3, w(k, "fix") - 0.2), enter="stamp", dur_in=0.22)
    for i in range(3):
        R.add(cut("gpu", width=280), 200 + i * 340, 1070, max(t2, w(k, "idle") - 0.1) + 0.1 * i, enter="pop",
              dur_in=0.2, rot=(-6, 3, -2)[i])
        R.add(label(["FRIEND 1", "FRIEND 2", "FRIEND 3"][i], 28, WHITE, INK), 200 + i * 340, 1190,
              max(t2 + 0.2, w(k, "friends") - 0.05) + 0.1 * i, enter="pop", dur_in=0.18)
    R.add(chip("overnight", 44, WHITE, ACCENT, outline=ACCENT), 540, 1300, max(t2 + 0.5, w(k, "overnight") - 0.05),
          enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.04, 540, 900))

    # 4 proof of GPU, signed receipts, random chunks re-checked
    k = 4
    R.beat(k)
    R.add(box(440, 170, "PROOF OF GPU", 52, kind="display"), 280, 500, w(k, "proves") - 0.1, enter="pop", dur_in=0.22,
          rot=-3)
    R.add(kit.receipt(["JOB RECEIPT", "host: friend-2", "work: 1 clip", "sig: ed25519"], width=420, size=30,
                      total="SIGNED"), 800, 700, w(k, "signed") - 0.2, enter="drop", dur_in=0.22, sfx="paper", rot=4)
    R.add(kit.dots(10, 4, cell=40, gap=8, color=(200, 192, 178), accent_n=0), 300, 1060, w(k, "Random") - 0.2,
          enter="fade", dur_in=0.2, boil=0, sfx=False)
    for i, (c, r) in enumerate([(1, 0), (6, 1), (3, 2), (8, 3), (4, 0)]):
        R.add(kit.dots(1, 1, cell=40, gap=0, color=ACCENT), 84 + c * 48, 988 + r * 48,
              w(k, "chunks") + 0.08 * i, enter="pop", dur_in=0.15, boil=0)
    R.add(label("RANDOM CHUNKS, RE-CHECKED", 30, WHITE, INK), 300, 1210, w(k, "re-checked") - 0.1, enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 840))

    # 5 caught and rejected a fake host
    k = 5
    R.beat(k)
    R.add(label("FIRST END-TO-END TEST · RTX 5070", 30, WHITE, INK), 540, 450, S(k) + 0.03, enter="pop", dur_in=0.2)
    R.add(box(620, 300, "FAKE HOST", 110, kind="display"), 540, 780, w(k, "fake") - 0.15, enter="drop", dur_in=0.22,
          rot=-2)
    R.add(stamp("REJECTED", 130, rot=-9), 560, 1020, w(k, "rejected") - 0.05, enter="stamp", dur_in=0.22)
    R.add(label("CAUGHT BY THE PROOF CHECK", 32, WHITE, ACCENT), 540, 1220, w(k, "caught") + 0.2, enter="pop",
          dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 800))

    # 6 the first renter is the founder's own film studio
    k = 6
    R.beat(k)
    R.add(kit.photo(None, 760, seed=17, path=os.path.join(STILLS, "s014_a.png")), 540, 700, S(k) + 0.03, enter="drop",
          dur_in=0.22, sfx="paper", rot=-2)
    R.add(cut("projector", height=260), 850, 1000, w(k, "film") - 0.2, enter="pop", dur_in=0.22, rot=6)
    R.add(stamp("FIRST RENTER", 96, rot=-6), 470, 1150, w(k, "renter") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 800))

    # 7 next step in Flayel
    k = 7
    R.beat(k, "accent")
    R.add(label("NEXT STEP IN FLAYEL", 40, ACCENT, WHITE), 540, 520, S(k) + 0.02, enter="pop", dur_in=0.2)
    R.add(text("ONE REAL CLIP", 130, WHITE), 540, 720, w(k, "clip") - 0.15, enter="stamp", dur_in=0.22)
    R.add(text("ON A FRIEND'S GPU", 92, INK), 540, 880, w(k, "friend's") - 0.1, enter="fade", dur_in=0.2)
    R.add(stamp("END TO END", 96, rot=-6, color=WHITE), 540, 1080, w(k, "end") - 0.05, enter="stamp", dur_in=0.22)
    R.end(k, (1.0, 1.05, 540, 820))
    return R.finish(drops=[S(3)])


if __name__ == "__main__":
    f = build()
    print(f"{len(f.layers)} layers, {f.duration:.1f}s")
