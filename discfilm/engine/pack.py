"""PACK: put the shoe back together. Every shot in order; edited shots are composited over the untouched 1080p
original inside the shot's workspace box, and the original sound goes back on untouched.

    python discfilm/engine/pack.py <project> [--compare]
    python discfilm/engine/pack.py <project> --preview <shot>     one shot, original above / edit below, with sound

out/<name>.mp4             the new movie stretch
out/<name>_compare.mp4     original on top, edit below (with --compare)

Layers inside the workspace, back to front: original frame -> where the old actor was, REAL clean-plate background
(Wan's background only where nothing was ever filmed) -> the new character through his soft matte.
Colour match and grain strength are measured ONCE per shot (per-frame matching made the character flicker).
"""
import json
import subprocess
import sys

import cv2
import numpy as np

from common import ROOT, FrameWriter, load_manifest, proj_dir, read_frames


def soundtrack(name, d):
    """The voice-converted 5.1 (audio.py) if it exists, else the untouched original."""
    cast = json.loads((ROOT / "projects" / f"{name}.json").read_text())["cast"]
    p = d / f"audio_{cast}.flac"
    return p if p.exists() else d / "audio.flac"


def up(img, W, H, interp=cv2.INTER_LINEAR):
    return cv2.resize(img, (W, H), interpolation=interp)


def load_layers(d, sid):
    pd = d / "prep" / sid
    crop = json.loads((pd / "crop.json").read_text())
    gw, gh = crop["w"], crop["h"]

    def load(p, grey=True):
        return [f[:, :, 0].astype(np.float32) / 255 if grey else f.copy() for f in read_frames(p, gw, gh)]
    L = {"gen": load(d / "gen" / f"{sid}.mp4", False), "held": load(pd / "mask.mp4"), "tight": load(pd / "tight.mp4"),
         "known": load(pd / "known.mp4"), "plate": load(pd / "plate.mp4", False), "alpha": load(pd / "kai_alpha.mp4")}
    return crop, L


def shot_grade(src, crop, L, silhouette=False):
    """One colour correction + grain level for the whole shot, from plain background seen in both images."""
    x0, y0, x1, y1 = crop["box"]
    gw, gh = crop["w"], crop["h"]
    gs, ss = [], []
    for i in range(0, len(src), 4):
        s = up(src[i][y0:y1, x0:x1], gw, gh, cv2.INTER_AREA)
        ring = (L["held"][i] > 0.5) & (L["tight"][i] < 0.5) & (L["alpha"][i] < 0.05)
        if ring.sum() > 100:
            gs.append(L["gen"][i][ring].astype(np.float32))
            ss.append(s[ring].astype(np.float32))
    if gs:
        g, s = np.concatenate(gs), np.concatenate(ss)
        gain = np.clip((s.std(0) + 1) / (g.std(0) + 1), 0.85, 1.18)
        off = s.mean(0) - g.mean(0) * gain
    else:
        gain, off = np.ones(3, np.float32), np.zeros(3, np.float32)
    # grain: noise level of the original in flat areas (texture would overestimate it -> visible boiling)
    gr = cv2.cvtColor(src[len(src) // 2], cv2.COLOR_RGB2GRAY).astype(np.float32)
    hf = np.abs(gr - cv2.GaussianBlur(gr, (0, 0), 1.0))
    sigma = float(np.percentile(hf, 30) * 1.4826)
    # SUBJECT match (QC 2026-11-27): Wan lights the new character like his studio reference. Where the original actor
    # was a dark backlit silhouette (sh023 two-shot) or an out-of-focus foreground head (back-view shots), the bright,
    # sharp character looked pasted in. Compare the original actor's own pixels with the new character's.
    yo, yk, so, sk = [], [], [], []
    for i in range(0, len(src), 6):
        s = cv2.cvtColor(up(src[i][y0:y1, x0:x1], gw, gh, cv2.INTER_AREA), cv2.COLOR_RGB2GRAY).astype(np.float32)
        g = cv2.cvtColor(L["gen"][i], cv2.COLOR_RGB2GRAY).astype(np.float32) * float(gain.mean()) + float(off.mean())
        to, ak = L["tight"][i] > 0.5, L["alpha"][i] > 0.6
        if to.sum() > 200 and ak.sum() > 200:
            yo.append(np.median(s[to]))
            yk.append(np.median(g[ak]))
            ys, xs = np.where(ak)
            box = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
            so.append(cv2.Laplacian(np.where(to, s, s[to].mean())[box], cv2.CV_32F).var())
            sk.append(cv2.Laplacian(np.where(ak, g, g[ak].mean())[box], cv2.CV_32F).var())
    dim, blur, knee = 1.0, 0.0, 255.0
    if yo:
        mo, mk = float(np.median(yo)), float(np.median(yk))
        # only for shots the project marks as silhouettes: comparing pixel averages misfired on every front-lit shot
        # (navy hoodie vs red polo read as "the actor was in shadow" -> the character nearly black, 2026-11-27)
        if silhouette and mk > 1.35 * mo:                    # only ever darken towards the original actor
            dim = float(np.clip((mo * 1.15 + 4) / max(mk, 1), 0.35, 1.0))
            knee = float(mo * 1.6 + 10)                      # brighter than this did not exist on the original actor
        ratio = float(np.median(sk) / max(np.median(so), 1e-3))
        if ratio > 2.5:                                      # original was soft (defocus): soften the character
            blur = float(np.clip(0.6 * np.log2(ratio), 0.6, 3.0))
    return {"gain": gain.astype(np.float32), "off": off.astype(np.float32), "grain": min(sigma, 4.0),
            "dim": dim, "blur": blur, "knee": knee}


def composite(src, crop, Li, grade, rng):
    x0, y0, x1, y1 = crop["box"]
    out = src.copy()
    reg = src[y0:y1, x0:x1].astype(np.float32)
    H, W = reg.shape[:2]
    gen = up(Li["gen"], W, H, cv2.INTER_LANCZOS4).astype(np.float32) * grade["gain"] + grade["off"]
    tight = cv2.GaussianBlur(up(Li["tight"], W, H), (0, 0), max(1.0, W * 0.003))[:, :, None]
    known = cv2.GaussianBlur(up(Li["known"], W, H), (0, 0), max(1.0, W * 0.004))[:, :, None]
    held = up(Li["held"], W, H)
    plate = up(Li["plate"], W, H, cv2.INTER_LANCZOS4).astype(np.float32)
    behind = plate * known + gen * (1 - known)                          # real if it exists, else Wan
    f = reg * (1 - tight) + behind * tight
    a = up(Li["alpha"], W, H) * np.minimum(1.0, held * 1.5)
    if grade.get("dim", 1.0) < 1.0:                     # choke the edge ~2 px: the soft edge carried Wan's bright
        k = max(3, int(W * 0.003)) | 1                   # background as a pale fringe once the character was dimmed
        a = cv2.GaussianBlur(cv2.erode(a, np.ones((k, k), np.uint8)), (0, 0), 1.0)
    if grade.get("blur", 0) > 0:
        gen = cv2.GaussianBlur(gen, (0, 0), grade["blur"] * W / Li["gen"].shape[1])
    if grade.get("dim", 1.0) < 1.0:                     # darker + a little less saturated, like the original actor
        d = grade["dim"]
        grey = gen.mean(2, keepdims=True)
        gen = (grey + (gen - grey) * (0.5 + 0.5 * d)) * d
        # highlight knee: Wan's white hair streaks / rim light stood out in a backlit silhouette (sh023). Compress
        # everything above the original actor's own brightness. (A full quantile LUT was tried: it posterized and
        # blew the highlights pink, because the actor's mask also holds bright background.)
        knee = grade.get("knee", 60.0)
        y = gen.mean(2)
        y2 = np.where(y > knee, knee + (y - knee) * 0.25, y)
        gen = gen * (y2 / np.maximum(y, 1.0))[:, :, None]
    if grade["grain"] > 0:
        noise = cv2.GaussianBlur(rng.normal(0, grade["grain"], (H, W)).astype(np.float32), (0, 0), 0.5)
        gen = gen + noise[:, :, None]
    a = a[:, :, None]
    out[y0:y1, x0:x1] = (f * (1 - a) + gen * a).clip(0, 255).astype(np.uint8)
    return out


def edit_shot(d, sid, src, cfg=None):
    crop, L = load_layers(d, sid)
    # (forcing the clean plate everywhere for back-view shots was tried and REVERTED: behind a head that never moves
    #  the plate is ProPainter's guess - a blurry, grid-textured ghost head in sh019. Wan's background is better there.)
    grade = shot_grade(src, crop, L, silhouette=bool(cfg) and sid in cfg.get("silhouette", []))
    print(sid, "grade", {k: (round(float(v), 2) if np.ndim(v) == 0 else "lut" if k == "lut" else [round(float(x), 2) for x in v])
                         for k, v in grade.items() if v is not None}, flush=True)
    rng = np.random.default_rng(7)
    return [composite(s, crop, {k: v[i] for k, v in L.items()}, grade, rng) for i, s in enumerate(src)]


def mux(video, audio, out, start=None, dur=None, stereo=False):
    a = ["-ss", f"{start:.3f}", "-t", f"{dur:.3f}"] if start is not None else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), *a, "-i", str(audio), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-strict", "-2", *(["-ac", "2"] if stereo else []), "-b:a", "320k",
                    "-shortest", str(out)], check=True)


def preview(name, sid):
    m = load_manifest(name)
    d = proj_dir(name)
    W, H = m["w"], m["h"]
    shot = next(s for s in m["shots"] if s["id"] == sid)
    n = shot["f1"] - shot["f0"]
    src = [f.copy() for _, f in zip(range(n), read_frames(d / "source.mp4", W, H, start=(shot["f0"] - 0.5) / m["fps"]))]
    out = edit_shot(d, sid, src, json.loads((ROOT / "projects" / f"{name}.json").read_text()))
    (d / "out").mkdir(exist_ok=True)
    tmp = d / "out" / f"{name}_{sid}_tmp.mp4"
    fw = FrameWriter(tmp, W, H * 2, m["fps_str"], crf=14)
    for s, o in zip(src, out):
        fw.write(np.concatenate([s, o], 0))
    fw.close()
    final = d / "out" / f"{name}_{sid}_preview.mp4"
    mux(tmp, soundtrack(name, d), final, shot["f0"] / m["fps"], n / m["fps"], stereo=True)
    print(final)


def main():
    name = sys.argv[1]
    if "--preview" in sys.argv:
        for sid in sys.argv[sys.argv.index("--preview") + 1:]:
            preview(name, sid)
        return
    compare = "--compare" in sys.argv
    cfg = json.loads((ROOT / "projects" / f"{name}.json").read_text())
    m = load_manifest(name)
    d = proj_dir(name)
    W, H = m["w"], m["h"]
    (d / "out").mkdir(exist_ok=True)
    silent = d / "out" / f"{name}_silent.mp4"
    fw = FrameWriter(silent, W, H, m["fps_str"], crf=14)
    cw = FrameWriter(d / "out" / f"{name}_cmp_silent.mp4", W // 2, H, m["fps_str"], crf=18) if compare else None
    src_iter = read_frames(d / "source.mp4", W, H)
    edited = 0
    for shot in m["shots"]:
        n = shot["f1"] - shot["f0"]
        src = [next(src_iter).copy() for _ in range(n)]
        pd = d / "prep" / shot["id"]
        ok = (d / "gen" / f"{shot['id']}.mp4").exists() and (pd / "kai_alpha.mp4").exists()
        out = edit_shot(d, shot["id"], src, cfg) if ok else src
        edited += ok
        for s, o in zip(src, out):
            fw.write(o)
            if cw:
                cw.write(np.concatenate([cv2.resize(s, (W // 2, H // 2)), cv2.resize(o, (W // 2, H // 2))], 0))
        print(shot["id"], "edited" if ok else "original", n, flush=True)
    fw.close()
    final = d / "out" / f"{name}.mp4"
    mux(silent, soundtrack(name, d), final)
    if cw:
        cw.close()
        mux(d / "out" / f"{name}_cmp_silent.mp4", soundtrack(name, d), d / "out" / f"{name}_compare.mp4", stereo=True)
    print(f"{edited} shots edited -> {final}")


if __name__ == "__main__":
    main()
