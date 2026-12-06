"""Studio-audience reaction bank, made locally by LTX-2.5 (it generates the sound with the picture; we keep the sound).

.venv\\Scripts\\python.exe voxstyle\\series\\whatif\\laughs.py          -> D:\\whatif-raw\\laughs\\<kind>_<seed>.wav
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "realdrama", "engine"))
import comfy  # noqa: E402

OUT = r"D:\whatif-raw\laughs"
STILL = os.path.join(OUT, "audience.png")
AUD = ("A live television studio audience of about two hundred people in tiered dark seats under warm stage spill light, "
       "seen from the stage, everyone facing forward. ")
TAIL = " The sound is a real studio audience recorded by overhead microphones in a large room. No music. No one speaks words."
KINDS = {
    "laugh": (AUD + "The whole audience bursts into warm hearty laughter together, big group laughter rolling through the room, "
              "a few people clap, then the laughter settles down and fades." + TAIL, 5),
    "laugh_big": (AUD + "The audience explodes into roaring belly laughter and loud applause, people slapping their knees, a "
                  "few whistles, the huge laugh rolls on and slowly fades." + TAIL, 6),
    "laugh_small": (AUD + "A soft ripple of light chuckles passes through the audience, a few people giggle, then it is quiet."
                    + TAIL, 3),
    "ooh": (AUD + "The whole audience goes oooooh together in one long rising surprised ooh, like something scandalous just "
            "happened, then a few laughs." + TAIL, 4),
    "aww": (AUD + "The whole audience says awwww together in one long soft sympathetic aww, then a couple of chuckles." + TAIL, 4),
    "gasp": (AUD + "The whole audience gasps sharply at the same moment in shock, then nervous murmuring and a few uneasy laughs."
             + TAIL, 4),
}
SEEDS = (5, 6)


def ff():
    p = r"C:\AI\tools\ffmpeg\bin\ffmpeg.exe"
    return p if os.path.exists(p) else "ffmpeg"


def main():
    os.makedirs(OUT, exist_ok=True)
    if not os.path.exists(STILL):
        comfy.still(AUD + "Wide photograph, realistic, people smiling and laughing.", STILL, w=1280, h=704, seed=3)
    for k, (p, s) in KINDS.items():
        comfy.encode(p)
    comfy.encode(comfy.LTX_NEG)
    comfy.restart()                      # frees all RAM: the 18 GB DiT streams from disk and needs it
    for k, (p, s) in KINDS.items():
        for seed in SEEDS:
            wav = os.path.join(OUT, f"{k}_{seed}.wav")
            if os.path.exists(wav):
                continue
            mp4 = os.path.join(OUT, f"{k}_{seed}.mp4")
            if not os.path.exists(mp4):
                comfy.av_clip(STILL, p, mp4, seconds=s, seed=seed, w=768, h=448)
            subprocess.run([ff(), "-y", "-loglevel", "error", "-i", mp4, "-vn", "-ac", "2", "-ar", "44100", wav], check=True)
            print("ok", k, seed, flush=True)
    comfy.free()


if __name__ == "__main__":
    main()
