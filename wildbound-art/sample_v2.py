"""Design v2 trial: one creature line drawn from per-form briefs (no edit-chaining), several seeds per form.

Usage: python sample_v2.py BRIEFS.json OUT_DIR [seeds]
BRIEFS.json = {"id": ..., "palette": ..., "signature": ..., "forms": ["brief 1", .., "brief 4"]}
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "realdrama", "engine"))
import comfy  # noqa: E402

_orig_get = comfy._get
comfy._get = lambda path, timeout=10: _orig_get(path, max(timeout, 90))

STYLE_V2 = (
    "Official creature artwork for an original monster-collecting fantasy video game, polished vector-painted style: "
    "smooth airbrushed gradient shading, glossy specular highlights, thin dark-tinted line art, rich saturated colours, "
    "strong readable silhouette. {form} Anatomy: {anatomy}. Signature features: {signature}. Colour palette: {palette}. "
    "Dynamic three-quarter action pose full of attitude, full body visible, centered. "
    "Plain flat pure white background, only this one creature, no text."
)

briefs = json.load(open(sys.argv[1], encoding="utf-8"))
out = sys.argv[2]
seeds = [int(s) for s in (sys.argv[3] if len(sys.argv) > 3 else "11,22,33").split(",")]
os.makedirs(out, exist_ok=True)
if not comfy.alive():
    comfy.restart()
for n, form in enumerate(briefs["forms"], start=1):
    prompt = STYLE_V2.format(form=form, anatomy=briefs["anatomy"], signature=briefs["signature"], palette=briefs["palette"])
    for s in seeds:
        path = os.path.join(out, f"{briefs['id']}__{n}__s{s}.png")
        if not os.path.exists(path):
            comfy.still(prompt, path, w=1024, h=1024, seed=s, steps=9)
            print("done", path, flush=True)
