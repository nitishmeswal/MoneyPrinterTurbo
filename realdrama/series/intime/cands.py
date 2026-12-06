"""Extra still candidates for stubborn shots (the engine paints a/b only).

.venv\\Scripts\\python.exe realdrama\\series\\intime\\cands.py e01 s003 s006 [--n 4]
Paints c, d, e, f... with new seeds, writes <raw>/cands_<ids>.jpg (all candidates side by side, labelled) for review;
then `build.py intime.e01 pick s003=d` like any other candidate.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "realdrama", "engine"), os.path.join(ROOT, "realdrama", "series")]
from PIL import Image, ImageDraw  # noqa: E402

import build as B  # noqa: E402
import comfy  # noqa: E402


def main():
    args = sys.argv[1:]
    n = int(args[args.index("--n") + 1]) if "--n" in args else 4
    args = [a for i, a in enumerate(args) if a != "--n" and (i == 0 or args[i - 1] != "--n")]
    ep = B.Ep(f"intime.{args[0]}")
    rows = []
    for sid in args[1:]:
        s = ep.shot(sid)
        letters = []
        for j in range(n):
            c = "cdefghij"[j]
            out = ep.still_cand(sid, c)
            if not os.path.exists(out):
                comfy.still(ep.prompt(s), out, seed=50000 + j * 7919 + int(sid[1:]) * 31, **ep.still_size())
            letters.append(c)
        rows.append((sid, ["a", "b"] + letters))
    tw = 220
    th = int(tw * ep.still_size()["h"] / ep.still_size()["w"])
    sheet = Image.new("RGB", (tw * max(len(r[1]) for r in rows), th * len(rows)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for r, (sid, ls) in enumerate(rows):
        for c_i, c in enumerate(ls):
            p = ep.still_cand(sid, c)
            if os.path.exists(p):
                sheet.paste(Image.open(p).convert("RGB").resize((tw, th)), (c_i * tw, r * th))
            d.text((c_i * tw + 6, r * th + 6), f"{sid}_{c}", fill=(255, 255, 0))
    path = os.path.join(ep.raw, f"cands_{'_'.join(args[1:])}.jpg")
    sheet.save(path, quality=85)
    print(path)


if __name__ == "__main__":
    main()
