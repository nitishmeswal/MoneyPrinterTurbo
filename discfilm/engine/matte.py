"""MATTE: cut the new character out of Wan's output, so only he (not Wan's guessed background) goes into the film.

    python discfilm/engine/matte.py <project> [shot ...] [--force]

v2 (jitter fix): per-frame YOLO masks changed shape every frame (shimmering, half-transparent hair). Now YOLO only
finds the character once, on the first frame; SAM 2.1 then TRACKS that one object through the whole shot (one
consistent outline, hair included), a 5-frame majority vote removes single-frame pops, and the soft edge comes from
a guided filter on the frame itself, averaged over +-1 frame.
prep/<shot>/kai_alpha.mp4 (grey = alpha, workspace size) + matte_qc.jpg
"""
import json
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from common import ROOT, FrameWriter, load_manifest, proj_dir, read_frames

FORCE = "--force" in sys.argv


def first_box(yolo, frames, held):
    """Box + interior point of the person overlapping the hero region, from the first frame that has one."""
    for i, (f, hm) in enumerate(zip(frames[:12], held[:12])):
        r = yolo.predict(f[:, :, ::-1], imgsz=1024, classes=[0], conf=0.15, retina_masks=True, verbose=False)[0]
        if r.masks is None:
            continue
        h, w = hm.shape
        best, best_s = None, 0
        for mk in r.masks.data.cpu().numpy():
            mk = cv2.resize(mk, (w, h), interpolation=cv2.INTER_LINEAR) > 0.5
            s = (mk & hm).sum() / max(1, mk.sum())
            if s > best_s:
                best, best_s = mk, s
        if best is not None and best_s > 0.5:
            ys, xs = np.where(best)
            dist = cv2.distanceTransform(best.astype(np.uint8), cv2.DIST_L2, 5)
            py, px = np.unravel_index(dist.argmax(), dist.shape)
            return i, [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], [int(px), int(py)]
    return None


def sam_track(frames, start, box, point, fps_str):
    """SAM 2.1 video propagation from frame `start` (frames before it get no mask)."""
    from ultralytics.models.sam import SAM2VideoPredictor
    h, w = frames[0].shape[:2]
    with tempfile.TemporaryDirectory() as td:
        vid = Path(td) / "gen.mp4"
        fw = FrameWriter(vid, w, h, "24", crf=10)
        for f in frames[start:]:
            fw.write(f)
        fw.close()
        pred = SAM2VideoPredictor(overrides=dict(conf=0.25, task="segment", mode="predict", imgsz=1024,
                                                 model="sam2.1_b.pt", verbose=False, save=False))
        masks = [np.zeros((h, w), bool)] * start
        for r in pred(source=str(vid), bboxes=[box], points=[point], labels=[1], stream=True):
            if r.masks is None or len(r.masks.data) == 0:
                masks.append(np.zeros((h, w), bool))
            else:
                mk = r.masks.data.any(0).cpu().numpy().astype(np.uint8)
                masks.append(cv2.resize(mk, (w, h), interpolation=cv2.INTER_NEAREST).astype(bool))
        del pred
    masks = masks[:len(frames)]
    return masks + [masks[-1]] * (len(frames) - len(masks))


def matte_shot(yolo, name, m, shot):
    d = proj_dir(name)
    pd = d / "prep" / shot["id"]
    gp = d / "gen" / f"{shot['id']}.mp4"
    out = pd / "kai_alpha.mp4"
    if not gp.exists() or (out.exists() and out.stat().st_mtime > gp.stat().st_mtime and not FORCE):
        return
    crop = json.loads((pd / "crop.json").read_text())
    gw, gh = crop["w"], crop["h"]
    gen = [f.copy() for f in read_frames(gp, gw, gh)]
    held = [f[:, :, 0] > 127 for f in read_frames(pd / "mask.mp4", gw, gh)]
    tight = [f[:, :, 0] > 127 for f in read_frames(pd / "tight.mp4", gw, gh)]
    # Seed from where the old actor was (Wan draws the new one right there). Seeding from a YOLO "person" failed on
    # lone back-of-head crops: it grabbed hair tips (sh019 4% / sh007 17% coverage, 2026-11-27).
    found = None
    for i, t in enumerate(tight[:12]):
        if t.sum() > 200:
            ys, xs = np.where(t)
            dist = cv2.distanceTransform(t.astype(np.uint8), cv2.DIST_L2, 5)
            py, px = np.unravel_index(dist.argmax(), dist.shape)
            found = (i, [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], [int(px), int(py)])
            break
    if found is None:
        found = first_box(yolo, gen, held)
    if found is None:
        print("matte", shot["id"], "no character found")
        hard = [np.zeros((gh, gw), bool)] * len(gen)
    else:
        hard = sam_track(gen, *found, m["fps_str"])
    hard = [hk & hm for hk, hm in zip(hard, held)]                 # never outside where Wan was allowed to draw
    # a frame whose cut-out covers < 40% of the old actor's area lost the character: take Wan's whole drawing there
    fell = 0
    for i, (hk, t) in enumerate(zip(hard, tight)):
        if t.sum() > 200 and hk.sum() < 0.4 * t.sum():
            hard[i] = t.copy()
            fell += 1
    if fell:
        print("matte", shot["id"], f"fallback to the actor area on {fell}/{len(hard)} frames", flush=True)
    n = len(hard)
    stack = np.stack(hard).astype(np.uint8)
    voted = [stack[max(0, i - 2):i + 3].mean(0) >= 0.5 for i in range(n)]   # kill single-frame pops
    rad = max(4, int(gw * 0.006))
    soft = [np.clip(cv2.ximgproc.guidedFilter(guide=f, src=v.astype(np.float32), radius=rad, eps=1e-3), 0, 1) * hm
            for f, v, hm in zip(gen, voted, held)]
    sm = [np.mean(soft[max(0, i - 1):i + 2], 0) for i in range(n)]
    fw = FrameWriter(out, gw, gh, m["fps_str"], crf=0)
    for a in sm:
        fw.write(np.repeat((a * 255).astype(np.uint8)[:, :, None], 3, 2))
    fw.close()
    tiles = []
    for i in np.linspace(0, n - 1, 3).astype(int):
        chk = np.zeros_like(gen[i])
        chk[(np.indices((gh, gw)).sum(0) // 16) % 2 == 0] = 90
        a = sm[i][:, :, None]
        tiles.append(np.concatenate([gen[i], (gen[i] * a + chk * (1 - a)).astype(np.uint8)], 1))
    q = np.concatenate(tiles, 0)
    Image.fromarray(q).resize((q.shape[1] // 2, q.shape[0] // 2)).save(pd / "matte_qc.jpg", quality=85)
    print("matte", shot["id"], "frames with character:", sum(a.max() > 0.5 for a in sm), "/", n, flush=True)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    name = args[0]
    cfg = json.loads((ROOT / "projects" / f"{name}.json").read_text())
    m = load_manifest(name)
    from ultralytics import YOLO
    yolo = YOLO("yolo11x-seg.pt")
    for shot in m["shots"]:
        if shot["id"] in cfg["hero"] and (not args[1:] or shot["id"] in args[1:]):
            matte_shot(yolo, name, m, shot)


if __name__ == "__main__":
    main()
