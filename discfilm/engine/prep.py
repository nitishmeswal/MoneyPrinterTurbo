"""PREP: for every hero shot build the four Wan Animate inputs at generation size.

    python discfilm/engine/prep.py <project> [shot ...]

Per shot, in C:\\AI\\discfilm-raw\\<name>\\prep\\<shot>\\:
  mask.mp4  the hero, tracked by SAM 2.1 from one point on the first frame, grown sideways and UP (the new character's
            hair can be taller than the actor's) and held for +-2 frames so it never flickers
  bg.mp4    the original frame with the mask area blacked out (what Wan keeps)
  pose.mp4  DWPose body + hands of the hero, OpenPose colours on black (drives the motion)
  face.mp4  512x512 crop of the hero's face, smoothed (drives the expression + lips)
  qc.jpg    mask/pose overlay on 6 frames, to check the right person was picked
"""
import json
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from common import ROOT, FrameWriter, load_manifest, proj_dir, read_frames

# ------------------------------------------------------------------ OpenPose-style drawing (body 18 + hands 21)
OP_FROM_COCO = [0, None, 6, 8, 10, 5, 7, 9, 12, 14, 16, 11, 13, 15, 2, 1, 4, 3]     # None = neck (mid-shoulders)
LIMBS = [[2, 3], [2, 6], [3, 4], [4, 5], [6, 7], [7, 8], [2, 9], [9, 10], [10, 11], [2, 12], [12, 13], [13, 14],
         [2, 1], [1, 15], [15, 17], [1, 16], [16, 18]]
COLORS = [[255, 0, 0], [255, 85, 0], [255, 170, 0], [255, 255, 0], [170, 255, 0], [85, 255, 0], [0, 255, 0],
          [0, 255, 85], [0, 255, 170], [0, 255, 255], [0, 170, 255], [0, 85, 255], [0, 0, 255], [85, 0, 255],
          [170, 0, 255], [255, 0, 255], [255, 0, 170], [255, 0, 85]]
HAND_EDGES = [[0, 1], [1, 2], [2, 3], [3, 4], [0, 5], [5, 6], [6, 7], [7, 8], [0, 9], [9, 10], [10, 11], [11, 12],
              [0, 13], [13, 14], [14, 15], [15, 16], [0, 17], [17, 18], [18, 19], [19, 20]]
TH = 0.45


def clean(kp, sc, w, h, box):
    """Zero the score of joints the model only guessed. In close-ups the body is out of frame and RTMPose pins the
    missing joints onto the edge of the person's detection box (or the frame), and it 'finds' hands on the face."""
    sc = sc.copy()
    m = max(4, int(0.012 * w))
    x0, y0, x1, y1 = box
    off = ((kp[:, 0] < m) | (kp[:, 0] > w - 1 - m) | (kp[:, 1] < m) | (kp[:, 1] > h - 1 - m) |
           (np.abs(kp[:, 0] - x0) < m) | (np.abs(kp[:, 0] - x1) < m) | (np.abs(kp[:, 1] - y0) < m) | (np.abs(kp[:, 1] - y1) < m))
    sc[off] = 0
    sc[sc < TH] = 0
    diag = np.hypot(x1 - x0, y1 - y0)
    for off_h, wrist in ((91, 9), (112, 10)):                  # COCO-WholeBody: left hand 91.., right hand 112..
        hs = sc[off_h:off_h + 21]
        if sc[wrist] == 0 or (hs > 0).sum() < 6:
            sc[off_h:off_h + 21] = 0
            continue
        pts = kp[off_h:off_h + 21][hs > 0]
        med = np.median(pts, 0)
        span = np.linalg.norm(pts.max(0) - pts.min(0))
        if np.linalg.norm(med - kp[wrist]) > 0.15 * diag or span > 0.3 * h:
            sc[off_h:off_h + 21] = 0
    return kp, sc


def to_openpose(kp, sc):
    pts, ok = np.zeros((18, 2)), np.zeros(18, bool)
    for i, c in enumerate(OP_FROM_COCO):
        if c is None:
            if sc[5] > TH and sc[6] > TH:
                pts[i], ok[i] = (kp[5] + kp[6]) / 2, True
        elif sc[c] > TH:
            pts[i], ok[i] = kp[c], True
    return pts, ok


def draw_pose(canvas, kp, sc):
    h, w = canvas.shape[:2]
    stick = max(2, round(4 * w / 960))
    pts, ok = to_openpose(kp, sc)
    for i, (a, b) in enumerate(LIMBS):
        a, b = a - 1, b - 1
        if not (ok[a] and ok[b]):
            continue
        (x0, y0), (x1, y1) = pts[a], pts[b]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        length = np.hypot(x0 - x1, y0 - y1)
        if length > 0.6 * h:                                  # a bone longer than that is a mis-detection
            continue
        ang = np.degrees(np.arctan2(y0 - y1, x0 - x1))
        poly = cv2.ellipse2Poly((int(mx), int(my)), (int(length / 2), stick), int(ang), 0, 360, 1)
        cv2.fillConvexPoly(canvas, poly, [int(c * 0.6) for c in COLORS[i]])
    for i in range(18):
        if ok[i]:
            cv2.circle(canvas, (int(pts[i][0]), int(pts[i][1])), stick, COLORS[i], -1)
    for off in (91, 112):
        hk, hs = kp[off:off + 21], sc[off:off + 21]
        for e, (a, b) in enumerate(HAND_EDGES):
            if hs[a] > TH and hs[b] > TH and np.linalg.norm(hk[a] - hk[b]) < 0.12 * h:
                col = cv2.cvtColor(np.uint8([[[e / len(HAND_EDGES) * 179, 255, 255]]]), cv2.COLOR_HSV2RGB)[0, 0]
                cv2.line(canvas, tuple(hk[a].astype(int)), tuple(hk[b].astype(int)), [int(c) for c in col], max(1, stick // 2))
        for j in range(21):
            if hs[j] > TH:
                cv2.circle(canvas, tuple(hk[j].astype(int)), max(1, stick // 2), (0, 0, 255), -1)
    return canvas


# ------------------------------------------------------------------ masks
def grow_mask(m, w):
    """Dilate, then extend upward by ~15% of the person's height (room for taller hair)."""
    if not m.any():
        return m
    k = max(3, int(w * 0.025)) | 1
    m = cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    ys = np.where(m.any(1))[0]
    up = int((ys[-1] - ys[0]) * 0.15)
    out = m.copy()
    for s in range(4, up + 1, 4):
        out[:-s] |= m[s:]
    return out.astype(bool)


def track(frames_small, point_xy, tmpdir, box=None):
    """SAM 2.1 video propagation from one positive point on frame 0 (+ the person's box when known: a lone point
    on a hand made SAM track only the hand in sh001)."""
    from ultralytics.models.sam import SAM2VideoPredictor
    h, w = frames_small[0].shape[:2]
    vid = Path(tmpdir) / "shot.mp4"
    fw = FrameWriter(vid, w, h, "24", crf=12)
    for f in frames_small:
        fw.write(f)
    fw.close()
    pred = SAM2VideoPredictor(overrides=dict(conf=0.25, task="segment", mode="predict", imgsz=1024,
                                             model="sam2.1_b.pt", verbose=False, save=False))
    masks = []
    prompt = dict(points=[[point_xy[0] * w, point_xy[1] * h]], labels=[1])
    if box is not None:
        prompt["bboxes"] = [[box[0] * w, box[1] * h, box[2] * w, box[3] * h]]
    for r in pred(source=str(vid), stream=True, **prompt):
        if r.masks is None or len(r.masks.data) == 0:
            masks.append(np.zeros((h, w), bool))
        else:
            mk = r.masks.data.any(0).cpu().numpy()
            masks.append(cv2.resize(mk.astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST).astype(bool))
    del pred
    return masks[:len(frames_small)] + [masks[-1]] * (len(frames_small) - len(masks))


# ------------------------------------------------------------------ main
def face_box(kp, sc, W):
    face = kp[23:91][sc[23:91] > TH]
    if len(face) >= 12:
        x0, y0 = face.min(0)
        x1, y1 = face.max(0)
        side = max(x1 - x0, y1 - y0) * 1.6
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - side * 0.08
        return np.array([cx, cy, side])
    head = kp[0:5][sc[0:5] > TH]                       # nose/eyes/ears only (profile, back of head)
    if len(head) >= 2 and sc[5] > TH and sc[6] > TH:
        side = max(np.linalg.norm(kp[5] - kp[6]) * 0.9, 24 * W / 960)
        cx, cy = head.mean(0)
        return np.array([cx, cy, side])
    return None


def smooth_boxes(boxes, n):
    idx = [i for i, b in enumerate(boxes) if b is not None]
    if not idx:
        return None
    arr = np.array([boxes[i] for i in idx])
    full = np.stack([np.interp(np.arange(n), idx, arr[:, k]) for k in range(3)], 1)
    ker = np.ones(7) / 7
    pad = np.pad(full, ((3, 3), (0, 0)), mode="edge")
    return np.stack([np.convolve(pad[:, k], ker, mode="valid") for k in range(3)], 1)


def crop_face(frame, box):
    H, W = frame.shape[:2]
    cx, cy, side = box
    side = max(side, 16)
    x0, y0 = int(cx - side / 2), int(cy - side / 2)
    x1, y1 = int(cx + side / 2), int(cy + side / 2)
    pad = cv2.copyMakeBorder(frame, 400, 400, 400, 400, cv2.BORDER_REPLICATE)
    c = pad[y0 + 400:y1 + 400, x0 + 400:x1 + 400]
    return cv2.resize(c, (512, 512), interpolation=cv2.INTER_AREA if c.shape[0] > 512 else cv2.INTER_CUBIC)


def prep_shot(name, cfg, m, shot, wb):
    gw, gh = cfg["gen_w"], cfg["gen_h"]
    out = proj_dir(name) / "prep" / shot["id"]
    if (out / "done").exists() and (out / "crop.json").exists() and not FORCE:
        print("have", shot["id"])
        return
    out.mkdir(parents=True, exist_ok=True)
    fps = m["fps"]
    t0 = (shot["f0"] - 0.5) / fps
    n = shot["f1"] - shot["f0"]
    full = [f.copy() for _, f in zip(range(n), read_frames(proj_dir(name) / "source.mp4", m["w"], m["h"], start=t0))]
    small = [cv2.resize(f, (gw, gh), interpolation=cv2.INTER_AREA) for f in full]
    print(shot["id"], n, "frames: tracking", flush=True)
    with tempfile.TemporaryDirectory() as td:
        raw = track(small, cfg["hero"][shot["id"]], td)

    # ---- workspace: one FIXED crop around everything the actor does in the shot (a moving crop would add its own
    # jitter), resampled to the generation pixel budget. Whole-frame 960x400 made the new face ~60 px tall and soft;
    # in the crop the character gets 2-4x the pixels (more in wide shots).
    W, H = m["w"], m["h"]
    reach = np.logical_or.reduce([grow_mask(r, gw) for r in raw])
    if not reach.any():
        reach[:] = True
    ys, xs = np.where(reach)
    fx, fy = W / gw, H / gh
    x0, x1, y0, y1 = xs.min() * fx, (xs.max() + 1) * fx, ys.min() * fy, (ys.max() + 1) * fy
    px, py = (x1 - x0) * 0.08, (y1 - y0) * 0.08
    x0, x1, y0, y1 = max(0, x0 - px), min(W, x1 + px), max(0, y0 - py), min(H, y1 + py)
    s = min(2.5, (cfg["gen_w"] * cfg["gen_h"] / ((x1 - x0) * (y1 - y0))) ** 0.5)
    ww = int(np.clip(round((x1 - x0) * s / 16), 16, 80)) * 16
    wh = int(np.clip(round((y1 - y0) * s / 16), 16, 80)) * 16
    cw, ch = min(W, ww / s), min(H, wh / s)                          # grow the box to the rounded aspect
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    bx0 = int(round(min(max(0, cx - cw / 2), W - cw)))
    by0 = int(round(min(max(0, cy - ch / 2), H - ch)))
    box = [bx0, by0, bx0 + int(round(cw)), by0 + int(round(ch))]
    # a box that stops a few px short of the frame edge left a strip of the old actor visible (sh016: 6 px top,
    # 5 px bottom): snap edges within 2% of the frame onto it (the tiny aspect change is absorbed by the resize)
    mx, my = int(W * 0.02), int(H * 0.02)
    box = [0 if box[0] <= mx else box[0], 0 if box[1] <= my else box[1],
           W if box[2] >= W - mx else box[2], H if box[3] >= H - my else box[3]]
    interp = cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC
    ws = [cv2.resize(f[box[1]:box[3], box[0]:box[2]], (ww, wh), interpolation=interp) for f in full]
    # re-track inside the workspace (finer mask), seeded at the most interior point of the first mask
    seed = next((r for r in raw if r.any()), None)
    if seed is not None:
        dist = cv2.distanceTransform(seed.astype(np.uint8), cv2.DIST_L2, 5)
        sy_, sx_ = np.unravel_index(dist.argmax(), dist.shape)
        pxf, pyf = sx_ * fx, sy_ * fy
    else:
        pxf, pyf = cfg["hero"][shot["id"]][0] * W, cfg["hero"][shot["id"]][1] * H
    pt = ((pxf - box[0]) / (box[2] - box[0]), (pyf - box[1]) / (box[3] - box[1]))
    print(shot["id"], "workspace", box, f"{ww}x{wh}", f"x{s:.2f}", flush=True)
    # the first-pass (whole-frame) masks mapped into the workspace: the safety net for the re-track
    bw, bh = box[2] - box[0], box[3] - box[1]
    M = np.float32([[fx * ww / bw, 0, -box[0] * ww / bw], [0, fy * wh / bh, -box[1] * wh / bh]])
    mapped = [cv2.warpAffine(r.astype(np.uint8), M, (ww, wh), flags=cv2.INTER_NEAREST).astype(bool) for r in raw]
    first = next((mm for mm in mapped if mm.any()), None)
    pbox = None
    if first is not None:
        ys_, xs_ = np.where(first)
        pbox = (xs_.min() / ww, ys_.min() / wh, (xs_.max() + 1) / ww, (ys_.max() + 1) / wh)
    with tempfile.TemporaryDirectory() as td:
        raw = track(ws, pt, td, box=pbox)
    # a re-track that lost the person (sh017: nothing; sh023/24: dropouts) falls back to the first pass per frame
    fell = 0
    for i, mm in enumerate(mapped):
        if mm.sum() > 50 and raw[i].sum() < 0.5 * mm.sum():
            raw[i] = cv2.dilate(mm.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
            fell += 1
    if fell:
        print(shot["id"], f"re-track fell back to the first pass on {fell}/{n} frames", flush=True)
    small, full, gw, gh = ws, ws, ww, wh
    (out / "crop.json").write_text(json.dumps({"box": box, "w": ww, "h": wh, "scale": round(s, 3)}))

    grown = [grow_mask(r, gw) for r in raw]
    held = [np.logical_or.reduce(grown[max(0, i - 2):i + 3]) for i in range(n)]
    # tight mask = the actor himself (+ motion blur / hair fringe): what the clean plate must replace
    kt = max(5, int(gw * 0.022)) | 1                 # SAM misses loose curls: without this margin ProPainter
    tk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kt, kt))   # copies hair wisps into the plate as ghosts

    def hair_up(r):
        d = cv2.dilate(r.astype(np.uint8), tk)
        if not d.any():
            return d.astype(bool)
        ys = np.where(d.any(1))[0]
        up = int((ys[-1] - ys[0]) * 0.05)
        o = d.copy()
        for s in range(2, up + 1, 2):
            o[:-s] |= d[s:]
        return o.astype(bool)
    tight0 = [hair_up(r) for r in raw]
    tight = [np.logical_or.reduce(tight0[max(0, i - 1):i + 2]) for i in range(n)]

    print(shot["id"], "pose + face", flush=True)
    sx = 1.0                                             # face crops come from the workspace frames
    back_view = shot["id"] in cfg.get("back_view", [])   # actor seen from behind: no face to drive
    poses, boxes = [], []
    for i, f in enumerate(small):
        bgr = np.ascontiguousarray(f[:, :, ::-1])         # rtmlib wants BGR
        dets = wb.det_model(bgr)
        kps, scs = wb.pose_model(bgr, bboxes=dets) if len(dets) else ([], [])
        best, best_s = None, 0.0
        near = cv2.dilate(raw[i].astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)
        for kp, sc, box in zip(kps, scs, dets):
            kp, sc = clean(kp, sc, gw, gh, box)
            good = sc[:17] > TH
            if good.sum() < 3:
                continue
            xs = np.clip(kp[:17, 0][good].astype(int), 0, gw - 1)
            ys = np.clip(kp[:17, 1][good].astype(int), 0, gh - 1)
            s = near[ys, xs].mean()
            if s > best_s:
                best, best_s = (kp, sc), s
        canvas = np.zeros((gh, gw, 3), np.uint8)
        box = None
        if best is not None and best_s >= 0.5:
            kp, sc = best                                   # joints outside the hero's own mask belong to someone else
            xi = np.clip(kp[:, 0].astype(int), 0, gw - 1)
            yi = np.clip(kp[:, 1].astype(int), 0, gh - 1)
            wide = cv2.dilate(raw[i].astype(np.uint8), np.ones((31, 31), np.uint8)).astype(bool)
            sc = np.where(wide[yi, xi], sc, 0)
            if back_view:                                    # back of the head to camera: DWPose still "finds"
                sc = sc.copy()                               # nose/eyes/face there, and Wan then drew a face turned
                sc[0:3] = 0                                  # TO the camera (sh007). Keep ears + body only.
                sc[23:91] = 0
            best = (kp, sc)
            draw_pose(canvas, *best)
            b = None if back_view else face_box(*best, gw)
            box = None if b is None else b * sx
        poses.append(canvas)
        boxes.append(box)
    sm = smooth_boxes(boxes, n)

    writers = {k: FrameWriter(out / f"{k}.mp4", gw, gh, m["fps_str"], crf=8) for k in ("pose", "bg")}
    writers["mask"] = FrameWriter(out / "mask.mp4", gw, gh, m["fps_str"], crf=0)
    writers["tight"] = FrameWriter(out / "tight.mp4", gw, gh, m["fps_str"], crf=0)
    writers["face"] = FrameWriter(out / "face.mp4", 512, 512, m["fps_str"], crf=8)
    for i in range(n):
        writers["pose"].write(poses[i])
        bg = small[i].copy()
        bg[held[i]] = 0
        writers["bg"].write(bg)
        writers["mask"].write(np.repeat(held[i][:, :, None] * 255, 3, 2).astype(np.uint8))
        writers["tight"].write(np.repeat(tight[i][:, :, None] * 255, 3, 2).astype(np.uint8))
        writers["face"].write(crop_face(full[i], sm[i]) if sm is not None else np.full((512, 512, 3), 128, np.uint8))
    for wr in writers.values():
        wr.close()

    # QC sheet: 6 frames, mask tinted red, pose on top, face crop inset
    picks = np.linspace(0, n - 1, 6).astype(int)
    tiles = []
    for i in picks:
        t = small[i].astype(np.float32)
        t[held[i]] = t[held[i]] * 0.5 + np.array([255, 0, 0]) * 0.5
        t = np.maximum(t, poses[i]).astype(np.uint8)
        if sm is not None:
            fc = cv2.resize(crop_face(full[i], sm[i]), (128, 128))
            t[:128, -128:] = fc
        tiles.append(t)
    sheet = np.concatenate([np.concatenate(tiles[:3], 1), np.concatenate(tiles[3:], 1)], 0)
    Image.fromarray(sheet).resize((sheet.shape[1] // 2, sheet.shape[0] // 2)).save(out / "qc.jpg", quality=85)
    (out / "done").write_text(json.dumps({"frames": n, "face_frames": int(sum(b is not None for b in boxes)),
                                          "mask_frames": int(sum(r.any() for r in raw))}))
    print(shot["id"], "ok", (out / "done").read_text(), flush=True)


FORCE = "--force" in sys.argv


def main():
    args = [a for a in sys.argv[1:] if a != "--force"]
    name = args[0]
    cfg = json.loads((ROOT / "projects" / f"{name}.json").read_text())
    m = load_manifest(name)
    only = set(args[1:])
    import os
    import torch
    os.add_dll_directory(os.path.join(os.path.dirname(torch.__file__), "lib"))   # cuDNN 9 for onnxruntime-gpu
    import onnxruntime
    onnxruntime.set_default_logger_severity(3)
    from rtmlib import Wholebody
    wb = Wholebody(mode="performance", to_openpose=False, backend="onnxruntime", device="cuda")
    for shot in m["shots"]:
        if shot["id"] in cfg["hero"] and (not only or shot["id"] in only):
            prep_shot(name, cfg, m, shot, wb)


if __name__ == "__main__":
    main()
