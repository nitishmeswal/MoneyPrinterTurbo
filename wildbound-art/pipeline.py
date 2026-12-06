"""Wildbound art pipeline: creature lines (egg + 4 forms) and player avatars on the local GPU via ComfyUI.

Stages (all resumable; existing files are skipped):
  base    [ids]       stage-1 creature + egg, Z-Image-Turbo text-to-image
  evolve  N [ids]     stage N (2..4) by Qwen-Image-Edit from stage N-1, so identity and palette carry over
  avatars             male/female base (Z-Image) + every outfit (Qwen-Image-Edit, same face and pose)
  cut     [keys]      background removal -> transparent PNGs
  sheet   NAME KEYS.. contact sheet for review (keys may be globs like creature__*__1)
  reroll  KEY [..]    delete a key's outputs and bump its seed (rerun the stage to redraw it)
  publish DIR         512px WebP + manifest.json into the game's public/assets
  status

Jobs come from the game repo: `pnpm art:jobs` writes jobs.json here.
Raw images live on the NVMe (C:\\AI\\wildbound-raw), never in git.
"""
from __future__ import annotations

import fnmatch
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "realdrama", "engine"))
import comfy  # noqa: E402

# ComfyUI answers status polls slowly while the 14 GB edit model streams; the driver's 10 s poll timeout
# killed an overnight run. Poll with a longer timeout here (realdrama keeps its own default).
_orig_get = comfy._get
comfy._get = lambda path, timeout=10: _orig_get(path, max(timeout, 90))
FAILED: list[str] = []


def attempt(key, fn, tries=3):
    """Runs one image job; transient ComfyUI/network errors are retried, then logged and skipped."""
    for n in range(1, tries + 1):
        try:
            fn()
            return True
        except Exception as e:  # noqa: BLE001 - keep the batch alive, report at the end
            log(f"{key} attempt {n} failed: {type(e).__name__}: {str(e)[:200]}")
            time.sleep(15 * n)
            if not comfy.alive():
                comfy.restart()
    FAILED.append(key)
    return False

RAW = r"C:\AI\wildbound-raw"
CUT = os.path.join(HERE, "out", "cut")
SHEETS = os.path.join(HERE, "out", "sheets")
SEEDS = os.path.join(HERE, "seeds.json")
JOBS = os.path.join(HERE, "jobs.json")

# ------------------------------------------------------------------ prompt building
STYLE = (
    "Official creature design for an original monster-collecting video game. {subject} "
    "One single creature, full body visible head to toe, centered, three-quarter view. "
    "Clean bold dark outlines, cel shading with crisp two-tone shadows and a soft rim light, saturated harmonious colours, "
    "appealing chunky silhouette, expressive eyes, polished hand-drawn 2D game illustration. "
    "Plain flat pure white background, nothing else in the image, no text, no frame."
)
KEEP = ("It must clearly be the same creature: same species, same face, same colour palette and markings. "
        "Keep exactly the same art style: clean bold dark outlines, cel shading, saturated colours. "
        "Full body, centered, three-quarter view, plain flat pure white background, only this one creature.")

BODY = {
    "quadruped": "a four-legged animal creature standing on all four legs, not humanoid, not standing upright",
    "biped": "a creature that stands and walks on two legs",
    "serpent": "a long legless serpent-like creature shown in a graceful S-curve",
    "avian": "a bird-like creature with wings",
    "aquatic": "a sea creature with fins, shown floating as if swimming, no legs",
    "insect": "an insect-like creature with six small legs",
    "blob": "a soft rounded creature with no legs or only tiny stubby feet",
    "floating": "a creature that floats in the air with nothing touching the ground",
    "crab": "a crab-like creature with two claws and several walking legs",
    "plant": "a plant creature that walks on small root feet",
}
MOTIF = {
    "pyre": {2: "its flames grow larger and a small crest of cooled lava rock appears",
             3: "glowing magma cracks run across its body and its flame features become big and wild",
             4: "obsidian armour plates, a crown of fire and molten-gold eyes"},
    "grove": {2: "more leaves and vines sprout from its body",
              3: "sturdy bark armour plates, blossoms and patches of moss grow on it",
              4: "flowering branches like a crown or antlers and softly glowing green rune markings"},
    "abyss": {2: "small frost crystals and little coral growths appear on its body",
              3: "thick coral and ice-crystal armour and glowing deep-sea dots along its body",
              4: "a glacier-crystal crown, long flowing fins or mantle and glowing abyss-blue markings"},
    "storm": {2: "its crest and tail grow into zigzag lightning shapes",
              3: "small arcs of electricity crackle between its horns, spikes or feathers",
              4: "a swirling storm-cloud mane, golden lightning sigils and glowing electric eyes"},
    "umbra": {2: "shadowy wisps trail from its body and its eyes glow violet",
              3: "curved horns or spines and glowing rune markings appear",
              4: "a flowing cloak of star-speckled shadow, a crown of horns and a void-purple glow"},
    "lumen": {2: "a small halo appears and crystal facets form on its body",
              3: "polished crystal plating and golden filigree markings appear",
              4: "a large radiant halo, prism wings or a crystal crest and a white-gold glow"},
}
SIZE = {2: "its second stage: an adolescent version, noticeably bigger and more confident",
        3: "its third stage: a powerful adult version, larger and stronger",
        4: "its final, fully evolved form: large, majestic and impressive"}
EMBLEM = {"pyre": "flame", "grove": "leaf", "abyss": "wave droplet", "storm": "lightning bolt", "umbra": "crescent moon", "lumen": "sunburst star"}


def base_prompt(sp):
    subject = (f"{sp['concept'][0].upper()}{sp['concept'][1:]}. This is the baby first-stage form: small, round, cute proportions "
               f"with big eyes. Body plan: {BODY[sp['body']]}.")
    return STYLE.format(subject=subject)


def palette_of(concept):
    """The trailing '..., crimson, gold and white palette' clause of a concept (short colour parts only)."""
    parts = concept.split(", ")
    out = []
    for part in reversed(parts):
        if not out:
            if "palette" not in part:
                break
            out.append(part)
        elif len(part.split()) <= 2:
            out.append(part)
        else:
            break
    return ", ".join(reversed(out)) or "soft pastel palette"


def egg_prompt(sp):
    # Describe only colours + emblem: any creature wording makes the model paint the creature onto the shell.
    return ("Official item art for an original monster-collecting video game: one single smooth rounded egg standing upright "
            f"with a glossy highlight. The eggshell is decorated in a {palette_of(sp['concept'])} with abstract stripes and spots "
            f"and one bold {EMBLEM[sp['element']]} emblem in the middle. A plain decorative egg with abstract patterns only. "
            "Clean bold dark outlines, cel shading. Plain flat pure white background, only the egg.")


def evolve_prompt(sp, stage):
    return (f"Evolve this creature into {SIZE[stage]}; {MOTIF[sp['element']][stage]}. "
            f"Body plan stays the same: {BODY[sp['body']]}. {KEEP}")


AVATAR = ("Official full-body character art for an original monster-collecting video game: a friendly young {who}, about 18 years "
          "old, a creature tamer, standing in a relaxed confident pose, front three-quarter view, whole body from head to shoes "
          "visible, {look}. Clean bold dark outlines, cel shading with crisp two-tone shadows, polished hand-drawn 2D game "
          "illustration. Plain flat pure white background, only this one person.")
WHO = {"male": "man with short tousled dark-brown hair", "female": "woman with shoulder-length chestnut hair tied in a half ponytail"}


# ------------------------------------------------------------------ bookkeeping
def jobs():
    with open(JOBS, encoding="utf-8") as f:
        return json.load(f)


def load_seeds():
    if os.path.exists(SEEDS):
        with open(SEEDS) as f:
            return json.load(f)
    return {}


def seed_for(key):
    seeds = load_seeds()
    if key not in seeds:
        h = 2166136261
        for ch in key:
            h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
        seeds[key] = h & 0x7FFFFFFF
        with open(SEEDS, "w") as f:
            json.dump(seeds, f, indent=1, sort_keys=True)
    return seeds[key]


def raw(key):
    return os.path.join(RAW, key + ".png")


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def _select(items, ids):
    return [s for s in items if not ids or s["id"] in ids]


# ------------------------------------------------------------------ stages
def stage_base(ids):
    for sp in _select(jobs()["species"], ids):
        for key, prompt in ((f"creature__{sp['id']}__1", base_prompt(sp)), (f"egg__{sp['id']}", egg_prompt(sp))):
            if os.path.exists(raw(key)):
                continue
            t = time.time()
            if attempt(key, lambda: comfy.still(prompt, raw(key), w=1024, h=1024, seed=seed_for(key), steps=9)):
                log(f"{key} {time.time() - t:.0f}s")


def stage_evolve(stage, ids):
    for sp in _select(jobs()["species"], ids):
        src = raw(f"creature__{sp['id']}__{stage - 1}")
        key = f"creature__{sp['id']}__{stage}"
        if os.path.exists(raw(key)):
            continue
        if not os.path.exists(src):
            log(f"skip {key}: stage {stage - 1} missing")
            continue
        t = time.time()
        if attempt(key, lambda: comfy.edit([src], evolve_prompt(sp, stage), raw(key), seed=seed_for(key), size=(1024, 1024))):
            log(f"{key} {time.time() - t:.0f}s")


def stage_avatars():
    j = jobs()["avatars"]
    base_outfit = j["outfits"][0]
    for body in j["bodies"]:
        base_key = f"avatar__{body}__{base_outfit['id']}"
        if not os.path.exists(raw(base_key)):
            comfy.still(AVATAR.format(who=WHO[body], look=f"wearing {base_outfit['look']}"), raw(base_key),
                        w=832, h=1216, seed=seed_for(base_key), steps=9)
            log(base_key)
        for outfit in j["outfits"][1:]:
            key = f"avatar__{body}__{outfit['id']}"
            if os.path.exists(raw(key)):
                continue
            comfy.edit([raw(base_key)],
                       f"Change only the clothes of this person to {outfit['look']}. Keep the same person: same face, same hair, "
                       "same body, same pose and the same art style with clean bold outlines and cel shading. Plain flat pure white "
                       "background, whole body visible.", raw(key), seed=seed_for(key), size=(832, 1216))
            log(key)


# ------------------------------------------------------------------ background removal
def cutout(src, dst):
    """White-background removal: flood-fill near-white/light-grey pixels connected to the border (the dark outline stops
    the fill, so white parts *inside* a creature survive), then feather the edge and remove the white fringe."""
    import numpy as np
    from PIL import Image, ImageFilter
    from scipy import ndimage

    im = Image.open(src).convert("RGB")
    a = np.asarray(im).astype(np.int16)
    mx, mn = a.max(axis=2), a.min(axis=2)
    bgish = (mn > 178) & ((mx - mn) < 42)          # white paper and the soft grey/blue-grey floor shadow
    # The model sometimes draws a faint frame line at the very edge; seed the fill from a band a few pixels inside
    # the border as well, and treat that outer band as background.
    band = 6
    bgish[:band, :] = True
    bgish[-band:, :] = True
    bgish[:, :band] = True
    bgish[:, -band:] = True
    labels, _ = ndimage.label(bgish)
    edge = np.concatenate([labels[:band].ravel(), labels[-band:].ravel(), labels[:, :band].ravel(), labels[:, -band:].ravel()])
    border = set(np.unique(edge)) - {0}
    bg = np.isin(labels, list(border))
    alpha = (~bg).astype(np.uint8) * 255
    alpha_img = Image.fromarray(alpha).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    al = np.asarray(alpha_img).astype(np.float32) / 255.0
    # un-premultiply against white so edges don't keep a white halo
    rgb = a.astype(np.float32)
    safe = np.clip(al, 0.05, 1.0)[..., None]
    rgb = np.clip((rgb - 255.0 * (1 - safe)) / safe, 0, 255)
    out = Image.fromarray(np.dstack([rgb.astype(np.uint8), (al * 255).astype(np.uint8)]))
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    side = int(max(out.size) * 1.08)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(out, ((side - out.width) // 2, (side - out.height) // 2))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    canvas.save(dst)
    return dst


def stage_cut(patterns):
    for f in sorted(os.listdir(RAW)):
        key = f[:-4]
        if patterns and not any(fnmatch.fnmatch(key, p) for p in patterns):
            continue
        dst = os.path.join(CUT, key + ".png")
        if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(raw(key)):
            continue
        cutout(raw(key), dst)
    log("cut done")


# ------------------------------------------------------------------ review + publish
def stage_sheet(name, patterns):
    sys.path.insert(0, HERE)
    from sheet import sheet
    keys = sorted(k[:-4] for k in os.listdir(RAW) if any(fnmatch.fnmatch(k[:-4], p) for p in patterns))
    paths = [os.path.join(CUT, k + ".png") if os.path.exists(os.path.join(CUT, k + ".png")) else raw(k) for k in keys]
    out = sheet(os.path.join(SHEETS, name + ".png"), paths, cell=220, cols=6)
    log(out)


def stage_reroll(keys):
    seeds = load_seeds()
    expanded = []
    for key in keys:
        expanded.append(key)
        parts = key.split("__")
        if parts[0] == "creature":  # later stages were drawn from this one, so they go too
            expanded += [f"creature__{parts[1]}__{n}" for n in range(int(parts[2]) + 1, 5)]
        if parts[0] == "avatar" and parts[2] == jobs()["avatars"]["outfits"][0]["id"]:
            expanded += [f"avatar__{parts[1]}__{o['id']}" for o in jobs()["avatars"]["outfits"][1:]]
    for key in expanded:
        seeds[key] = seeds.get(key, seed_for(key)) + 1000003
        for p in (raw(key), os.path.join(CUT, key + ".png")):
            if os.path.exists(p):
                os.remove(p)
        log(f"reroll {key} -> seed {seeds[key]}")
    with open(SEEDS, "w") as f:
        json.dump(seeds, f, indent=1, sort_keys=True)


def stage_publish(dest):
    from PIL import Image
    manifest_path = os.path.join(dest, "manifest.json")
    manifest = {}
    if os.path.exists(manifest_path):
        with open(manifest_path, encoding="utf-8") as f:
            manifest = json.load(f)
    n = 0
    for f in sorted(os.listdir(CUT)):
        key = f[:-4]
        parts = key.split("__")
        if parts[0] == "creature":
            rel, art_key, size = f"creatures/{parts[1]}-{parts[2]}.webp", f"creature/{parts[1]}/{parts[2]}", 512
        elif parts[0] == "egg":
            rel, art_key, size = f"eggs/{parts[1]}.webp", f"egg/{parts[1]}", 384
        elif parts[0] == "avatar":
            rel, art_key, size = f"avatars/{parts[1]}-{parts[2]}.webp", f"avatar/{parts[1]}/{parts[2]}", 768
        else:
            continue
        out = os.path.join(dest, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        im = Image.open(os.path.join(CUT, f))
        im.thumbnail((size, size), Image.LANCZOS)
        im.save(out, "WEBP", quality=88, method=6)
        manifest[art_key] = rel
        n += 1
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(manifest.items())), f, indent=1)
    log(f"published {n} images to {dest}")


def stage_status():
    j = jobs()
    have = set(k[:-4] for k in os.listdir(RAW)) if os.path.exists(RAW) else set()
    for label, keys in [("stage 1", [f"creature__{s['id']}__1" for s in j["species"]]),
                        ("eggs", [f"egg__{s['id']}" for s in j["species"]]),
                        ("stage 2", [f"creature__{s['id']}__2" for s in j["species"]]),
                        ("stage 3", [f"creature__{s['id']}__3" for s in j["species"]]),
                        ("stage 4", [f"creature__{s['id']}__4" for s in j["species"]]),
                        ("avatars", [f"avatar__{b}__{o['id']}" for b in j["avatars"]["bodies"] for o in j["avatars"]["outfits"]])]:
        print(f"{label:8} {sum(k in have for k in keys):4}/{len(keys)}")


if __name__ == "__main__":
    os.makedirs(RAW, exist_ok=True)
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "base":
        stage_base(set(args))
    elif cmd == "evolve":
        stage_evolve(int(args[0]), set(args[1:]))
    elif cmd == "avatars":
        stage_avatars()
    elif cmd == "cut":
        stage_cut(args)
    elif cmd == "sheet":
        stage_sheet(args[0], args[1:])
    elif cmd == "reroll":
        stage_reroll(args)
    elif cmd == "publish":
        stage_publish(args[0])
    elif cmd == "status":
        stage_status()
    elif cmd == "all":
        # Everything missing, cheapest stages first so reviewable art appears early. args[0] = game assets dir.
        stage_base(set())
        stage_avatars()
        for n in (2, 3, 4):
            stage_evolve(n, set())
            stage_cut([])
            if args:
                stage_publish(args[0])
        stage_status()
        if FAILED:
            log(f"FAILED ({len(FAILED)}), run `all` again to retry: {' '.join(FAILED)}")
    else:
        raise SystemExit(__doc__)
