"""selfcast identity: who "you" are to the pipeline, and how close a generated picture is to you.

Run with C:\\AI\\selfcast-env (opencv + onnxruntime). Models (C:\\AI\\selfcast-models, downloaded on first use):
  - YuNet face detector (OpenCV zoo, MIT): box + 5 landmarks
  - AuraFace v1 (fal, Apache-2.0): ArcFace-compatible 512-d face embedding (glintr100.onnx)

  python identity.py pack                 # build me/identity/: hero refs + face crops + mean embedding (pack.json)
  python identity.py score <img|mp4> ...  # cosine similarity to you (video: sampled frames, min/median)

Similarity guide (ArcFace-style cosine): same person, different photo ~0.5-0.8; different people < 0.3.
The pipeline treats >= ID_OK as "it's you", below ID_FAIL as a reroll.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
SELFCAST = HERE.parent
LIB = SELFCAST / "me" / "library"
IDDIR = SELFCAST / "me" / "identity"
MODELS = Path(r"C:\AI\selfcast-models")
YUNET = ("face_detection_yunet_2023mar.onnx",
         "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx")
AURAFACE = ("glintr100.onnx", "https://huggingface.co/fal/AuraFace-v1/resolve/main/glintr100.onnx")
ID_OK, ID_FAIL = 0.45, 0.35

# ArcFace 112x112 alignment template (eyes, nose, mouth corners; image-left first)
ARC_DST = np.array([[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366], [41.5493, 92.3655], [70.7299, 92.2041]],
                   dtype=np.float32)


def _model(name_url):
    name, url = name_url
    p = MODELS / name
    if not p.exists():
        MODELS.mkdir(parents=True, exist_ok=True)
        print(f"downloading {name} ...", flush=True)
        tmp = p.with_suffix(".part")
        urllib.request.urlretrieve(url, tmp)
        tmp.replace(p)
    return str(p)


_DET = _REC = None


def detector():
    global _DET
    if _DET is None:
        _DET = cv2.FaceDetectorYN.create(_model(YUNET), "", (320, 320), 0.7, 0.3, 50)
    return _DET


def recognizer():
    global _REC
    if _REC is None:
        import onnxruntime as ort
        prov = [p for p in ("CUDAExecutionProvider", "CPUExecutionProvider") if p in ort.get_available_providers()]
        _REC = ort.InferenceSession(_model(AURAFACE), providers=prov)
    return _REC


def faces(bgr, max_side=1280):
    """[(score, box(x,y,w,h), lmk5 (5x2))] in original pixel coords, biggest first."""
    h, w = bgr.shape[:2]
    s = min(1.0, max_side / max(h, w))
    img = cv2.resize(bgr, (int(w * s), int(h * s))) if s < 1 else bgr
    det = detector()
    det.setInputSize((img.shape[1], img.shape[0]))
    _, out = det.detect(img)
    res = []
    for r in (out if out is not None else []):
        box = r[:4] / s
        lmk = r[4:14].reshape(5, 2) / s
        res.append((float(r[14]), box, lmk))
    return sorted(res, key=lambda f: -f[1][2] * f[1][3])


def align(bgr, lmk):
    m, _ = cv2.estimateAffinePartial2D(lmk.astype(np.float32), ARC_DST, method=cv2.LMEDS)
    return cv2.warpAffine(bgr, m, (112, 112), borderValue=0)


def embed(bgr, lmk):
    face = align(bgr, lmk)
    blob = cv2.dnn.blobFromImage(face, 1.0 / 127.5, (112, 112), (127.5, 127.5, 127.5), swapRB=True)
    sess = recognizer()
    v = sess.run(None, {sess.get_inputs()[0].name: blob})[0][0]
    return v / (np.linalg.norm(v) + 1e-9)


def embed_image(path_or_bgr):
    bgr = cv2.imread(str(path_or_bgr)) if not isinstance(path_or_bgr, np.ndarray) else path_or_bgr
    if bgr is None:
        return None
    fs = faces(bgr)
    return embed(bgr, fs[0][2]) if fs else None


def face_crop(bgr, box, pad=0.6, size=768):
    """Square head-and-shoulders crop around a face box (for Qwen-Edit references: face only, no scene leaking in)."""
    x, y, w, h = box
    cx, cy, side = x + w / 2, y + h / 2 + h * 0.08, max(w, h) * (1 + 2 * pad)
    H, W = bgr.shape[:2]
    x0, y0 = int(max(0, cx - side / 2)), int(max(0, cy - side / 2))
    x1, y1 = int(min(W, cx + side / 2)), int(min(H, cy + side / 2))
    return cv2.resize(bgr[y0:y1, x0:x1], (size, size), interpolation=cv2.INTER_AREA)


# ------------------------------------------------------------------ the pack
def pack():
    """Hero references from the capture library: the best kept still per step, per lighting and outfit."""
    idx = json.loads((LIB / "index.json").read_text(encoding="utf-8"))
    # headset-tagged takes (reviewed by eye) would teach the generator headphones: never a reference for "you"
    stills = [it for it in idx["items"] if it["kind"] == "still" and not (it.get("tags") or {}).get("headset")]
    if not stills:
        sys.exit("No kept stills in the library yet: finish (part of) the calibration first.")
    best = {}
    for it in stills:
        t = it.get("tags") or {}
        key = (it["step"], t.get("lighting") or "-", t.get("outfit") or "-")
        if key not in best or (it.get("score") or 0) > (best[key].get("score") or 0):
            best[key] = it
    (IDDIR / "crops").mkdir(parents=True, exist_ok=True)
    refs, vecs = [], []
    for (step, light, outfit), it in sorted(best.items()):
        src = LIB / it["file"]
        bgr = cv2.imread(str(src))
        if bgr is None:
            continue
        fs = faces(bgr)
        if not fs:
            continue
        _, box, lmk = fs[0]
        v = embed(bgr, lmk)
        crop = IDDIR / "crops" / f"{step}__{light}__{outfit}.png"
        cv2.imwrite(str(crop), face_crop(bgr, box))
        frontal = step.startswith(("face_front", "expr_", "waist_front", "L2_face_front", "L3_face_front", "O2_face_front"))
        if frontal:
            vecs.append(v)
        refs.append({"step": step, "lighting": light, "outfit": outfit, "file": str(src), "crop": str(crop),
                     "score": it.get("score"), "frontal": frontal, "face_px": int(max(box[2], box[3])),
                     "emb": [round(float(x), 6) for x in v]})
    if not vecs:
        vecs = [np.array(r["emb"]) for r in refs]
    mean = np.mean(vecs, axis=0)
    mean = mean / np.linalg.norm(mean)
    for r in refs:
        r["sim_to_mean"] = round(float(np.dot(mean, np.array(r["emb"]))), 3)
    # a "face" that does not match the user is a detector false hit (full_back found the face printed on a hoodie)
    dropped = [r["step"] for r in refs if r["sim_to_mean"] < 0.3]
    refs = [r for r in refs if r["sim_to_mean"] >= 0.3]
    if dropped:
        print("  dropped (face found is not you):", ", ".join(dropped))
    out = {"model": "AuraFace-v1 glintr100", "count": len(refs), "mean": [round(float(x), 6) for x in mean],
           "id_ok": ID_OK, "id_fail": ID_FAIL, "refs": refs}
    (IDDIR / "pack.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"identity pack: {len(refs)} refs ({len(vecs)} frontal) -> {IDDIR / 'pack.json'}")
    for r in sorted(refs, key=lambda r: r["sim_to_mean"])[:5]:
        print(f"  lowest agreement: {r['step']} {r['lighting']} {r['outfit']} sim {r['sim_to_mean']}")
    return out


def load_mean():
    p = IDDIR / "pack.json"
    if not p.exists():
        return None
    return np.array(json.loads(p.read_text(encoding="utf-8"))["mean"])


def score(path, mean=None, frames=8):
    """Similarity of the biggest face to you. Images: one number. Videos: min / median over `frames` samples."""
    mean = load_mean() if mean is None else mean
    if mean is None:
        raise SystemExit("no identity pack yet (python identity.py pack)")
    path = str(path)
    if path.lower().endswith((".mp4", ".mov", ".webm", ".mkv")):
        cap = cv2.VideoCapture(path)
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
        sims = []
        for i in np.linspace(0, n - 1, frames).astype(int):
            cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
            ok, bgr = cap.read()
            v = embed_image(bgr) if ok else None
            sims.append(float(np.dot(mean, v)) if v is not None else 0.0)
        cap.release()
        return {"min": round(min(sims), 3), "median": round(float(np.median(sims)), 3), "frames": [round(s, 3) for s in sims]}
    v = embed_image(path)
    return {"sim": round(float(np.dot(mean, v)), 3) if v is not None else 0.0}


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "pack"
    if cmd == "pack":
        pack()
    elif cmd == "score":
        for p in sys.argv[2:]:
            print(p, score(p))
    elif cmd == "pair":  # python identity.py pair a.png b.png -> similarity of two pictures
        a, b = embed_image(sys.argv[2]), embed_image(sys.argv[3])
        print(round(float(np.dot(a, b)), 3) if a is not None and b is not None else "no face")
