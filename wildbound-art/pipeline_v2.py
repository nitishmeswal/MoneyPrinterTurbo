"""Wildbound art v2: every creature form drawn fresh from its lore (design context), in the v2 style.

v1 (pipeline.py, C:\\AI\\wildbound-raw, out/) is preserved untouched. v2 lives in its own folders:
  raw   C:\\AI\\wildbound-raw-v2      cut/sheets   out_v2/
Eggs are not redrawn (the user kept the v1 eggs).

  python pipeline_v2.py draw [ids or elements]    missing forms only (resumable)
  python pipeline_v2.py cut                       background removal
  python pipeline_v2.py sheet ELEMENT|all         review sheet, one evolution line per row
  python pipeline_v2.py reroll KEY [..]           redraw one form with a new seed (only that form)
  python pipeline_v2.py prompt ID N               print the prompt for one form
  python pipeline_v2.py status
  python pipeline_v2.py all                       draw + cut + sheet, one element at a time

Spec: dragonvillageXmiscrit/docs/design/art-direction.md
"""
from __future__ import annotations

import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pipeline as v1  # noqa: E402  (reuses the patched ComfyUI driver, cutout, palette and body plans)

comfy = v1.comfy
RAW = r"C:\AI\wildbound-raw-v2"
OUT = os.path.join(HERE, "out_v2")
CUT = os.path.join(OUT, "cut")
SHEETS = os.path.join(OUT, "sheets")
SEEDS = os.path.join(HERE, "seeds_v2.json")
ELEMENT_ORDER = ["pyre", "grove", "abyss", "storm", "umbra", "lumen"]
FAILED: list[str] = []

STYLE = (
    "Official creature artwork for an original monster-collecting fantasy video game, in the style of classic Flash-era "
    "browser monster-taming games, not anime: polished vector illustration with smooth airbrushed gradients on every shape, "
    "glossy vinyl-like specular highlights, deep rich shadows, thin dark-tinted line art, bold saturated colours, a strong "
    "readable silhouette and a characterful face with attitude. "
    "{form} Body plan: {anatomy}. {identity} Element look: {material}; {growth} Colour palette: {palette}. "
    "Expression: {temper}, eyes in proportion to its head. {gear}{notes} "
    "{anchor} Dynamic three-quarter pose, full body visible, centered. Plain flat pure white background, only this one "
    "creature, no text."
)
# Each form has its own proportions and pose (a lesson from the reference study): the silhouette must change, not just the size.
STAGE = {
    1: ("Form 1 of 4, a young creature: a big head on a small body with short legs, simple rounded shapes and small features, "
        "alert and full of personality."),
    2: ("Form 2 of 4, an adolescent: lanky and agile, long legs and a slimmer body, its features starting to grow longer and "
        "sharper, caught mid-action in a dynamic leaping or lunging pose."),
    3: ("Form 3 of 4, a powerful adult: a broad, heavy body with thick limbs and a head that is small for its body, its own "
        "signature features from the species design grown bigger and sharper, in a low aggressive battle stance."),
    4: ("Form 4 of 4, the final evolution: a big, powerful, majestic body with a proportionally smaller head, its own "
        "signature features from the species design grown much bigger and more numerous, in a dramatic powerful pose. "
        "It looks clearly older and stronger than a young one."),
}
# Baby words in a concept make every form redraw a baby; later forms describe the grown animal instead.
BABY_WORDS = [(r"\bbaby\s+", ""), (r"\byoung\s+", ""), (r"\b(small|tiny|little)\s+", ""), (r"\bkitten\b", "cat"),
              (r"\bpup\b", ""), (r"\bcub\b", ""), (r"\bkit\b", ""), (r"\bchick\b", "bird"), (r"\bfoal\b", "horse"),
              (r"\bfawn\b", "deer"), (r"\blamb\b", "ram"), (r"\bcygnet\b", "swan"), (r"\bcalf\b", ""), (r"\s{2,}", " ")]
MATERIAL = {
    "pyre": "embers, smoke, cracked cooled lava rock, black obsidian glass and flickering flames that grow out of its own body",
    "grove": "leaves, bark, moss, vines, thorns, blossoms and seed pods growing out of its own body",
    "abyss": "sea foam, coral, brine-ice crystals, pearl and glossy wet skin or shell",
    "storm": "static-charged fur or feathers, cloud wisps, zigzag lightning arcs and crackling sparks",
    "umbra": "drifting shadow smoke, violet glow, star specks, ink and a moonlit sheen",
    "lumen": "soft golden light, crystal facets, pearl-white sheen and a gentle radiance",
}
GROWTH = {
    1: "its element shows only as small hints.",
    2: "its element features are growing larger and wilder.",
    3: "its element features are bold and powerful.",
    4: "its element features are at their most dramatic and shape its silhouette.",
}
NOT_HUMANOID = {"quadruped", "serpent", "avian", "aquatic", "insect", "blob", "floating", "crab"}
# Concepts that deliberately include worn or held items keep them; everyone else gets the no-gear rule.
GEAR_WORDS = ("armour", "cape", "robe", "helmet", "shield", "hat", "saddle", "mirror", "quill", "crown", "rod", "kettle",
              "mask", "watch", "scarecrow", "paper", "candle", "cloth")
NO_GEAR = "No crown, no cape, no clothing, no armour, no weapons, tools or props, nothing on the ground beside it. "
# Gear concepts keep their worn item but still get no loose props (review: a leaf-hat gourd grew a pumpkin prop).
NO_PROPS = "No extra held props or objects and nothing on the ground beside it, only what its design describes. "
# Stage-3/4 "thick limbs, battle stance" turned fish and jellies legged and bipeds into bodybuilders (review 2026-11-24).
LIMBLESS = {"serpent", "aquatic", "floating", "blob"}
# Bipeds/plants: the generic lanky -> heavy wording reads as a human build, and Z-Image-Turbo ignores negatives
# ("no six-pack" summoned six-packs), so these bodies get their own positive wording that keeps the creature build.
SQUAT_STAGE = {
    2: ("Form 2 of 4, an adolescent: a little bigger and quicker than its young form with the same squat creature build "
        "and short legs, its own features starting to grow longer and sharper, caught mid-action in a dynamic pose."),
    3: ("Form 3 of 4, an adult: the same squat, short-legged creature build as its young form but larger and sturdier, "
        "its rounded body shaped by its species design and materials, its own signature features grown bigger and "
        "sharper, in a low ready stance."),
    4: ("Form 4 of 4, the final evolution: still a squat, short-limbed creature built from its species design, now "
        "bigger, older and grander, its own signature features much bigger and more numerous and shaping its "
        "silhouette, in a dramatic powerful pose."),
}


def jobs():
    with open(v1.JOBS, encoding="utf-8") as f:
        return json.load(f)


def raw(key):
    return os.path.join(RAW, key + ".png")


def seed_for(key):
    seeds = json.load(open(SEEDS)) if os.path.exists(SEEDS) else {}
    if key not in seeds:
        h = 2166136261
        for ch in "v2:" + key:
            h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
        seeds[key] = h & 0x7FFFFFFF
        with open(SEEDS, "w") as f:
            json.dump(seeds, f, indent=1, sort_keys=True)
    return seeds[key]


def clean_concept(c):
    """Removes the v1 cute-bait words; everything else in the concept is identity and stays."""
    return re.sub(r"\b(cute|cheerful|happy|adorable)\s+", "", c)


def prompt(sp, n):
    concept = clean_concept(sp["concept"])
    body = v1.BODY[sp["body"]]
    anatomy = body + (", not humanoid" if sp["body"] in NOT_HUMANOID and "humanoid" not in body else "")
    if n == 1:
        identity = f"Species design: {concept}."
    else:
        grown = concept
        for pat, rep in BABY_WORDS:
            grown = re.sub(pat, rep, grown)
        identity = f"Fully grown version of this species, keeping its colours and markings: {grown.strip()}."
    gear = NO_PROPS if any(w in sp["concept"] for w in GEAR_WORDS) else NO_GEAR
    form = STAGE[n]
    if n >= 2 and sp["body"] in ("biped", "plant"):
        form = SQUAT_STAGE[n]
    elif sp["body"] == "insect":
        form = form.replace(" with thick limbs", " on six jointed insect legs")
    elif sp["body"] in LIMBLESS:
        form = (form.replace(" with thick limbs", "").replace("long legs and a slimmer body", "a longer, sleeker body")
                .replace("in a low aggressive battle stance", "in a powerful threatening pose"))
    notes = ""
    if sp.get("forms"):
        notes = ("Character notes, for mood and visible traits only (draw only the creature itself; no people, buildings, "
                 f"other creatures or scenery): {sp['forms'][n - 1]}")
    # Repeat the identity at the end: final forms otherwise drift into generic dragons, demons or humanoids.
    head = re.split(r",| with | whose | made of | shaped like ", concept, maxsplit=1)[0].strip()
    if n > 1:
        for pat, rep in BABY_WORDS:
            head = re.sub(pat, rep, head)
    anchor = f"It is unmistakably still {head.strip()}, and its body plan is still: {body}."
    return STYLE.format(form=form, anatomy=anatomy, identity=identity, material=MATERIAL[sp["element"]],
                        growth=GROWTH[n], palette=v1.palette_of(sp["concept"]),
                        temper=(sp.get("temperament") or "confident").lower(), gear=gear, notes=notes, anchor=anchor)


def select(args):
    sp = jobs()["species"]
    if not args:
        return sorted(sp, key=lambda s: ELEMENT_ORDER.index(s["element"]))
    return [s for s in sp if s["id"] in args or s["element"] in args]


def draw(args):
    for sp in select(args):
        for n in (1, 2, 3, 4):
            key = f"creature__{sp['id']}__{n}"
            if os.path.exists(raw(key)):
                continue
            t = time.time()
            p = prompt(sp, n)

            def run(p=p, key=key):
                comfy.still(p, raw(key), w=1024, h=1024, seed=seed_for(key), steps=9)

            if v1.attempt(key, run):
                v1.log(f"v2 {key} {time.time() - t:.0f}s")
            else:
                FAILED.append(key)


def cut():
    for f in sorted(os.listdir(RAW)):
        key = f[:-4]
        dst = os.path.join(CUT, f)
        if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(raw(key)):
            continue
        v1.cutout(raw(key), dst)
    v1.log("v2 cut done")


def sheet(name):
    from sheet import sheet as make_sheet
    species = select([] if name == "all" else [name])
    paths = []
    for sp in species:
        for n in (1, 2, 3, 4):
            key = f"creature__{sp['id']}__{n}"
            c = os.path.join(CUT, key + ".png")
            paths.append(c if os.path.exists(c) else raw(key))
    paths = [p for p in paths if os.path.exists(p)]
    v1.log(make_sheet(os.path.join(SHEETS, f"v2_{name}.png"), paths, cell=220, cols=4))


def reroll(keys):
    seeds = json.load(open(SEEDS)) if os.path.exists(SEEDS) else {}
    for key in keys:
        seeds[key] = seed_for(key) + 1000003
        for p in (raw(key), os.path.join(CUT, key + ".png")):
            if os.path.exists(p):
                os.remove(p)
        v1.log(f"v2 reroll {key} -> seed {seeds[key]}")
    with open(SEEDS, "w") as f:
        json.dump(seeds, f, indent=1, sort_keys=True)


def status():
    have = set(k[:-4] for k in os.listdir(RAW)) if os.path.exists(RAW) else set()
    sp = jobs()["species"]
    for n in (1, 2, 3, 4):
        print(f"v2 stage {n}  {sum(f'creature__{s['id']}__{n}' in have for s in sp):4}/{len(sp)}")
    for e in ELEMENT_ORDER:
        of = [s for s in sp if s["element"] == e]
        done = sum(all(f"creature__{s['id']}__{n}" in have for n in (1, 2, 3, 4)) for s in of)
        print(f"  {e:6} lines {done:2}/{len(of)}")


if __name__ == "__main__":
    os.makedirs(RAW, exist_ok=True)
    os.makedirs(SHEETS, exist_ok=True)
    cmd, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("", [])
    if cmd == "draw":
        draw(set(args))
    elif cmd == "cut":
        cut()
    elif cmd == "sheet":
        sheet(args[0] if args else "all")
    elif cmd == "reroll":
        reroll(args)
    elif cmd == "prompt":
        print(prompt(next(s for s in jobs()["species"] if s["id"] == args[0]), int(args[1])))
    elif cmd == "status":
        status()
    elif cmd == "all":
        for e in ELEMENT_ORDER:  # one element at a time so each finished batch can be reviewed early
            draw({e})
            cut()
            sheet(e)
        status()
        if FAILED:
            v1.log(f"v2 FAILED ({len(FAILED)}): {' '.join(FAILED)}")
    else:
        raise SystemExit(__doc__)
