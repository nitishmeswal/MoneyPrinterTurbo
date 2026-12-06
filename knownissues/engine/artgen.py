"""Paints the art for KNOWN ISSUES on the local GPU, reusing the FLUX loader from panchtantra/engine/imagegen.py.

  python  artgen.py job e01            list what is missing and write the job files
  D:env   artgen.py encode <job.json>  text encoders   (run with D:\\panchtantra-env\\Scripts\\python.exe)
  D:env   artgen.py paint  <job.json>  painter
  python  artgen.py accept e01         copy single-candidate scenes into art/final
  python  artgen.py choose char__juno=1 ...   pick a candidate for a model sheet (then cut it with sprites.py)
  python  artgen.py sheet <job.json>   contact sheet of the candidates
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RAW = os.environ.get("KI_RAW", r"D:\knownissues-raw")
ARTDIR = os.path.join(RAW, "art")
FINAL = os.path.join(ARTDIR, "final")
JOBS = os.path.join(ARTDIR, "jobs")
for d in (FINAL, JOBS):
    os.makedirs(d, exist_ok=True)

# Prompts stay under about 190 words: the text encoder reads 256 tokens and drops the rest.
LINE = "thick black ink outlines, flat saturated colours, simple cel shading, slightly wobbly hand-drawn lines"
BG = ("Background painting for a 2D adult animated sci-fi sitcom, no people, no characters: {p}. Wide eye-level shot with a "
      "clear empty floor across the lower third. " + LINE + ", detailed and lived-in. No text, no watermark.")
INS = ("Still frame from a 2D adult animated sci-fi sitcom: {p}. Cinematic composition, " + LINE + ". No text, no watermark.")
CHAR = ("Character model sheet on a plain pure white background. The same single cartoon character drawn exactly four times in a row, full "
        "body from head to feet, wide white gaps between them, not touching, identical face, hair, clothes and colours "
        "every time: {p}. Poses from left to right: standing relaxed; one hand raised "
        "explaining; arms thrown up in shock; arms folded and frowning. Mouth closed. Three-quarter view facing right. "
        "Modern adult animated sci-fi sitcom style, " + LINE + ", big round white eyes with small black dot pupils, rubbery "
        "limbs. No text, no labels, no ground shadow.")


def _seed(s):
    return zlib.crc32(s.encode()) % 100000


def items(ep):
    import script as S
    from cast import CAST
    sc = S.parse(ep)
    chars, scenes = [], []
    names = {c["name"] for e in sc["events"] if e["k"] == "cast" for c in e["who"]}
    names |= {e["who"]["name"] for e in sc["events"] if e["k"] == "enter"}
    for n in sorted(names):
        look = (CAST.get(n) or sc["guests"].get(n) or {}).get("look")
        if look and not os.path.exists(os.path.join(FINAL, f"char__{n}.png")):
            chars.append(dict(job="ki", id=f"char__{n}", prompt=CHAR.format(p=look), shape="wide", seed=_seed(n)))
    for k, p in sc["bg"].items():
        if not os.path.exists(os.path.join(FINAL, f"bg__{k}.png")):
            scenes.append(dict(job="ki", id=f"bg__{k}", prompt=BG.format(p=p), shape="wide", seed=_seed(k)))
    for k, p in sc["ins"].items():
        if not os.path.exists(os.path.join(FINAL, f"ins__{k}.png")):
            scenes.append(dict(job="ki", id=f"ins__{k}", prompt=INS.format(p=p), shape="wide", seed=_seed(k)))
    return chars, scenes


def _imagegen():
    os.environ["PANCH_RAW"] = ARTDIR
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "panchtantra", "engine"))
    import imagegen
    imagegen.full_prompt = lambda s: s["prompt"]
    imagegen.SIZES["wide"] = (1600, 896)
    return imagegen


def cand(i, k):
    return os.path.join(ARTDIR, "cand", f"ki__{i}__{k}.png")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "job":
        ep = sys.argv[2]
        if ep == "all":
            chars, scenes, seen = [], [], set()
            for n in range(1, 13):
                c, s = items(f"e{n:02d}")
                for lst, src in ((chars, c), (scenes, s)):
                    for it in src:
                        if it["id"] not in seen:
                            seen.add(it["id"])
                            lst.append(it)
        else:
            chars, scenes = items(ep)
        for name, lst, n in (("chars", chars, 2), ("scenes", scenes, 1)):
            with open(os.path.join(JOBS, f"{ep}-{name}.json"), "w", encoding="utf-8") as f:
                json.dump(dict(name=f"{ep}-{name}", candidates=n, scenes=lst), f, indent=1)
            print(f"{ep}-{name}: {len(lst)} to paint x{n}:", " ".join(s["id"] for s in lst))
    elif cmd in ("encode", "paint"):
        ig = _imagegen()
        job = ig.load_job(sys.argv[2])
        ig.encode(job) if cmd == "encode" else ig.paint(job, n_cand=int(job.get("candidates", 1)))
    elif cmd == "accept":
        ep = sys.argv[2]
        with open(os.path.join(JOBS, f"{ep}-scenes.json"), encoding="utf-8") as f:
            job = json.load(f)
        for s in job["scenes"]:
            dst = os.path.join(FINAL, s["id"] + ".png")
            if os.path.exists(cand(s["id"], 0)) and not os.path.exists(dst):
                shutil.copyfile(cand(s["id"], 0), dst)
                print("accepted", s["id"])
    elif cmd == "choose":
        for pair in sys.argv[2:]:
            i, k = pair.split("=")
            shutil.copyfile(cand(i, int(k)), os.path.join(FINAL, i + ".png"))
            print("chose", pair)
    elif cmd == "reroll":
        ig = _imagegen()
        ig.reroll([f"ki__{i}" for i in sys.argv[2:]])
        for i in sys.argv[2:]:
            p = os.path.join(FINAL, i + ".png")
            if os.path.exists(p):
                os.remove(p)
    elif cmd == "sheet":
        from PIL import Image, ImageDraw
        with open(sys.argv[2], encoding="utf-8") as f:
            job = json.load(f)
        tiles = []
        for s in job["scenes"]:
            for k in range(int(job.get("candidates", 1))):
                if os.path.exists(cand(s["id"], k)):
                    im = Image.open(cand(s["id"], k)).convert("RGB").resize((640, 358))
                    ImageDraw.Draw(im).text((8, 6), f"{s['id']} = {k}", fill=(255, 0, 0), stroke_width=3, stroke_fill=(255, 255, 255))
                    tiles.append(im)
        cols = 3
        out = Image.new("RGB", (640 * cols, 358 * ((len(tiles) + cols - 1) // cols)), (40, 40, 40))
        for i, t in enumerate(tiles):
            out.paste(t, ((i % cols) * 640, (i // cols) * 358))
        p = sys.argv[2].replace(".json", "-sheet.jpg")
        out.save(p, quality=86)
        print(p)
