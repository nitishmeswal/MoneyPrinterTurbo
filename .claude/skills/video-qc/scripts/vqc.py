"""vqc.py - measure an output video for the AI-video tells the founder rejects: invented cuts, jitter, blur, flicker,
wobble, window seams, a pasted-in look, shimmering cut-out edges, leftover strips of a replaced actor, audio faults.

    C:\\AI\\comfy-env\\Scripts\\python.exe vqc.py <video> [--ref original.mp4 | --stacked] [--out DIR] [--cuts-ok]

  <video>      the output to check (any mp4)
  --ref FILE   the untouched original of the same length/frame rate: enables COMPARE checks on what changed
  --stacked    the video is a side-by-side compare (original on top, edit below, like discfilm *_compare.mp4 /
               *_preview.mp4): splits each frame and runs the COMPARE checks
  --cuts-ok    the video is an edited sequence (cuts are expected); otherwise any hard cut is flagged as invented
  --out DIR    where qc.json, qc.md, sheet_*.jpg, zoom_*.jpg go (default: <video>_qc/)

Reads every frame once (streamed, low memory). Needs numpy + opencv (comfy-env has both).
"""
import argparse
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np

try:                           # the ffmpeg on PATH here is a 2013 build: it decoded muxed mp4s ONE FRAME late,
    import imageio_ffmpeg          # which made every compare check compare against the wrong frame (2026-11-27)
    FF = imageio_ffmpeg.get_ffmpeg_exe()
    FP = str(Path(FF).with_name("ffprobe.exe")) if Path(FF).with_name("ffprobe.exe").exists() else "ffprobe"
except Exception:
    FF, FP = "ffmpeg", "ffprobe"
AW = 640                       # analysis width (thresholds below are calibrated at this width)
TH = dict(cut_ratio=5.0, cut_corr=0.9, pulse=0.85, drift=0.45, flicker=0.08, wobble=1.5, seam=3.0,
          soft=0.70, shimmer=0.20, edit_flicker=2.5, edge_strip=0.25)


def probe(path):
    out = subprocess.check_output([FP, "-v", "error", "-show_entries",
                                   "stream=codec_type,width,height,r_frame_rate,channels,sample_rate:format=duration",
                                   "-of", "json", str(path)])
    return json.loads(out)


def frames(path, w, h):
    p = subprocess.Popen([FF, "-v", "error", "-i", str(path), "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=w * h * 3 * 4)
    n = w * h * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.wait()


def lap(g):
    return float(cv2.Laplacian(g, cv2.CV_32F).var())


def shift(a, b):
    (dx, dy), _ = cv2.phaseCorrelate(a, b)
    return dy, dx


def detect_cuts(d, b):
    """Shot starts: a one-frame difference spike towering over its neighbours, or a big histogram jump."""
    cuts = [0]
    for i in range(1, len(d) - 1):
        r = d[i] / (max(d[max(0, i - 3):i].max(), d[i + 1:i + 4].max() if i + 1 < len(d) else 0) + 0.5)
        if ((r > 3 and d[i] > 12) or b[i] > 0.55) and i - cuts[-1] >= 6:
            cuts.append(i)
    return cuts


def periodic(x, lo=4, hi=100):
    """Strongest repeating period in a series (decode pulses, generation-window seams), as peak/median power."""
    x = np.asarray(x, float)
    if len(x) < 3 * lo:
        return None, 1.0
    x = x - np.convolve(np.pad(x, 4, mode="edge"), np.ones(9) / 9, mode="valid")
    p = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x))
    ok = (f > 1 / hi) & (f < 1 / lo)
    if ok.sum() < 3:
        return None, 1.0
    i = np.argmax(np.where(ok, p, 0))
    return round(1 / f[i], 1), float(p[i] / (np.median(p[ok]) + 1e-9))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--ref")
    ap.add_argument("--stacked", action="store_true")
    ap.add_argument("--cuts-ok", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    vid = Path(a.video)
    out = Path(a.out) if a.out else vid.with_name(vid.stem + "_qc")
    out.mkdir(parents=True, exist_ok=True)
    info = probe(vid)
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    num, den = vs["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    W, H = vs["width"], vs["height"]
    fh = H // 2 if a.stacked else H                      # height of one picture
    ah = int(round(AW * fh / W / 2)) * 2
    compare = bool(a.ref or a.stacked)

    if a.stacked:
        src = ((f[:ah], f[ah:]) for f in frames(vid, AW, ah * 2))
    elif a.ref:
        src = zip(frames(a.ref, AW, ah), frames(vid, AW, ah))
    else:
        src = ((None, f) for f in frames(vid, AW, ah))

    S = {k: [] for k in ("sharp", "luma", "diff", "hist", "shift", "rsharp", "rsharp_ref", "area", "shimmer",
                         "eluma", "rluma", "edge")}
    prev_g = prev_h = prev_m = None
    small = []
    for ref, f in src:
        g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32)
        S["sharp"].append(lap(g))
        S["luma"].append(float(g.mean()))
        hsv = cv2.cvtColor(f, cv2.COLOR_RGB2HSV)
        hh = cv2.normalize(cv2.calcHist([hsv], [0, 1, 2], None, [16, 4, 4], [0, 180, 0, 256, 0, 256]), None).flatten()
        gs = cv2.resize(g, (AW // 4, ah // 4), interpolation=cv2.INTER_AREA)
        S["diff"].append(0.0 if prev_g is None else float(np.abs(gs - prev_g).mean()))
        S["hist"].append(0.0 if prev_h is None else float(cv2.compareHist(prev_h, hh, cv2.HISTCMP_BHATTACHARYYA)))
        S["shift"].append((0.0, 0.0) if prev_g is None else shift(prev_g, gs))
        prev_g, prev_h = gs, hh
        if len(small) < 100000:
            small.append(cv2.resize(f, (AW // 2, ah // 2), interpolation=cv2.INTER_AREA))
        if compare:
            gr = cv2.cvtColor(ref, cv2.COLOR_RGB2GRAY).astype(np.float32)
            m_raw = np.abs(g - gr) > 10                                                 # unblurred: thin strips survive
            m = cv2.GaussianBlur(np.abs(g - gr), (0, 0), 1.5) > 10                    # what the edit changed
            m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
            area = float(m.mean())
            S["area"].append(area)
            if area > 0.002:
                ys, xs = np.where(m)
                y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
                S["rsharp"].append(lap(g[y0:y1, x0:x1]) if (y1 - y0) > 8 and (x1 - x0) > 8 else np.nan)
                S["rsharp_ref"].append(lap(gr[y0:y1, x0:x1]) if (y1 - y0) > 8 and (x1 - x0) > 8 else np.nan)
                S["eluma"].append(float(g[m].mean()))
                S["rluma"].append(float(gr[m].mean()))
                # leftover strip: changed pixels hugging a frame edge with unchanged pixels in a thin band beyond
                # (several band widths: a 5 px strip at 1080p is under 3 px at analysis size)
                edge = 0.0
                mr = m_raw
                for band in (1, 2, 3, 5):
                    for inner, outer in ((mr[band:band + 4], mr[:band]), (mr[-band - 4:-band], mr[-band:]),
                                         (mr[:, band:band + 4], mr[:, :band]), (mr[:, -band - 4:-band], mr[:, -band:])):
                        if inner.mean() > 0.05:
                            edge = max(edge, float((inner.mean() - outer.mean()) / inner.mean()))
                S["edge"].append(edge)
            else:
                for k in ("rsharp", "rsharp_ref", "eluma", "rluma"):
                    S[k].append(np.nan)
                S["edge"].append(0.0)
            S["shimmer"].append(np.nan if prev_m is None or not (m.any() or prev_m.any())
                                else float((m ^ prev_m).sum() / max(1, (m | prev_m).sum())))
            prev_m = m

    n = len(S["sharp"])
    d, b = np.array(S["diff"]), np.array(S["hist"])
    cuts = detect_cuts(d, b)
    bounds = cuts + [n]
    shots = []
    for k in range(len(cuts)):
        s0, s1 = bounds[k], bounds[k + 1]
        if s1 - s0 < 3:
            continue
        sh = np.array(S["sharp"][s0:s1])
        lu = np.array(S["luma"][s0:s1])
        r = {"shot": k, "t0": round(s0 / fps, 2), "t1": round(s1 / fps, 2), "frames": s1 - s0, "flags": []}
        base = np.array([i % 8 == 0 for i in range(len(sh))])
        r["pulse"] = round(float(sh[base][1:].mean() / max(sh[~base].mean(), 1e-6)), 2) if base.sum() > 2 else 1.0
        r["drift"] = round(float(np.median(sh[len(sh) // 3:]) / max(sh[:3].mean(), 1e-6)), 2)
        sm = np.convolve(np.pad(sh, 3, mode="edge"), np.ones(7) / 7, mode="valid")
        r["flicker"] = round(float(np.abs(sh - sm).mean() / max(sh.mean(), 1e-6)), 3)
        ps = np.array(S["shift"][s0 + 1:s1], float)
        if len(ps) > 4:
            path = np.cumsum(ps, 0)
            smp = np.stack([np.convolve(np.pad(path[:, j], 6, mode="edge"), np.ones(13) / 13, mode="valid") for j in (0, 1)], 1)
            r["wobble"] = round(float(np.sqrt(((path - smp) ** 2).sum(1)).mean()) * 4, 2)    # px at AW
        else:
            r["wobble"] = 0.0
        per, power = periodic(np.array(S["diff"][s0 + 1:s1]))
        r["seam_period"], r["seam_power"] = per, round(power, 1)
        lumhf = np.abs(lu - np.convolve(np.pad(lu, 3, mode="edge"), np.ones(7) / 7, mode="valid")).mean()
        r["luma_flicker"] = round(float(lumhf), 2)
        if r["pulse"] < TH["pulse"]:
            r["flags"].append("PULSE (every-8th-frame softness = decode jitter)")
        if r["drift"] < TH["drift"]:
            r["flags"].append("BLUR-DRIFT (gets softer through the shot)")
        if r["flicker"] > TH["flicker"]:
            r["flags"].append("SHARPNESS-FLICKER")
        if r["wobble"] > TH["wobble"]:
            r["flags"].append("WOBBLE (jittery frame position)")
        if per and power > TH["seam"] * 4 and per in (8.0, 16.0) or (per and power > 40):
            r["flags"].append(f"PERIODIC every {per} frames (decode/window seam)")
        if compare:
            rs = np.array(S["rsharp"][s0:s1], float)
            rr = np.array(S["rsharp_ref"][s0:s1], float)
            okm = ~np.isnan(rs) & ~np.isnan(rr) & (rr > 1)
            area = np.array(S["area"][s0:s1])
            r["changed_area"] = round(float(area.mean()), 3)
            if okm.sum() > 3:
                r["soft_ratio"] = round(float(np.median(rs[okm] / rr[okm])), 2)
                if r["soft_ratio"] < TH["soft"]:
                    r["flags"].append(f"SOFT (edited region {r['soft_ratio']:.0%} as sharp as the original there)")
            el = np.array(S["eluma"][s0:s1], float)
            rl = np.array(S["rluma"][s0:s1], float)
            okl = ~np.isnan(el) & ~np.isnan(rl)
            if okl.sum() > 8:
                hf = lambda x: np.abs(np.diff(x)).mean()
                r["edit_flicker"] = round(float(hf(el[okl]) / max(hf(rl[okl]), 0.3)), 2)
                if r["edit_flicker"] > TH["edit_flicker"]:
                    r["flags"].append(f"EDIT-FLICKER (changed area pumps {r['edit_flicker']}x more than the original)")
            shm = np.array(S["shimmer"][s0 + 1:s1], float)
            shm = shm[~np.isnan(shm)]
            if len(shm) and area.mean() > 0.01:
                r["shimmer"] = round(float(np.median(shm)), 2)
                if r["shimmer"] > TH["shimmer"]:
                    r["flags"].append(f"EDGE-SHIMMER (outline of the edit changes {r['shimmer']:.0%} per frame)")
            ed = np.array(S["edge"][s0:s1], float)
            if len(ed) and np.median(ed) > TH["edge_strip"]:
                r["flags"].append("EDGE-STRIP (unchanged band at the frame edge next to the edit: leftover original?)")
        shots.append(r)

    # invented cuts: in a single generated take every cut is invented; in a sequence, report cut list for checking
    cut_list = [round(c / fps, 2) for c in cuts[1:]]

    # sheets: 6 frames per shot (picture), and a zoom strip of 6 CONSECUTIVE frames mid-shot (jitter shows there)
    for r in shots:
        s0, s1 = int(r["t0"] * fps), int(r["t1"] * fps)
        idx = np.linspace(s0, s1 - 1, 6).astype(int)
        row = np.concatenate([small[min(i, len(small) - 1)] for i in idx], 1)
        cv2.imwrite(str(out / f"sheet_{r['shot']:03d}.jpg"), row[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 85])
        mid = (s0 + s1) // 2
        cons = [small[min(i, len(small) - 1)] for i in range(max(s0, mid - 3), min(s1, mid + 3))]
        hh, ww = cons[0].shape[:2]
        zoom = np.concatenate([cv2.resize(c[hh // 6: hh - hh // 6, ww // 6: ww - ww // 6], (ww, hh)) for c in cons], 1)
        cv2.imwrite(str(out / f"zoom_{r['shot']:03d}.jpg"), zoom[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 85])

    # audio
    aud = {}
    ast = [s for s in info["streams"] if s["codec_type"] == "audio"]
    vdur = n / fps
    if ast:
        aud["channels"] = ast[0].get("channels")
        aud["duration_gap_s"] = round(float(info["format"]["duration"]) - vdur, 2)
        st = subprocess.run([FF, "-v", "info", "-i", str(vid), "-vn", "-af", "astats=metadata=0,volumedetect",
                             "-f", "null", "-"], capture_output=True, text=True).stderr
        for line in st.splitlines():
            if "max_volume" in line:
                aud["max_volume_db"] = float(line.split(":")[-1].replace("dB", ""))
            if "mean_volume" in line:
                aud["mean_volume_db"] = float(line.split(":")[-1].replace("dB", ""))
        aud["flags"] = []
        if aud.get("max_volume_db", -99) >= -0.1:
            aud["flags"].append("CLIPPING (peaks at 0 dB)")
        if abs(aud["duration_gap_s"]) > 0.1:
            aud["flags"].append(f"A/V LENGTH MISMATCH {aud['duration_gap_s']} s")
        # an audio track that exists but is (near) silent: flayel beat-films 2026-12-02, song windows faded to silence
        # (mean -91 dB) and no check here caught it. Real mixes sit around -10..-25 dB mean.
        if aud.get("mean_volume_db", 0) < -45:
            aud["flags"].append(f"SILENT AUDIO (mean {aud.get('mean_volume_db')} dB)")
    else:
        aud["flags"] = ["NO AUDIO"]

    flagged = [r for r in shots if r["flags"]]
    rep = {"video": str(vid), "fps": round(fps, 3), "frames": n, "compare": compare, "cuts_s": cut_list,
           "invented_cuts": [] if a.cuts_ok else cut_list, "shots": shots, "audio": aud,
           "summary": {"shots": len(shots), "flagged_shots": len(flagged)}}
    (out / "qc.json").write_text(json.dumps(rep, indent=1, default=float))
    md = [f"# QC {vid.name}", f"{n} frames @ {fps:.3f} fps, {len(shots)} shots, {len(flagged)} flagged, compare={compare}", ""]
    if not a.cuts_ok and cut_list:
        md.append(f"**INVENTED CUTS** (single take expected) at {cut_list} s")
    elif cut_list:
        md.append(f"cuts at {cut_list} s (check they match the intended edit)")
    md.append("")
    md.append("| shot | time | pulse | drift | flicker | wobble | soft | edit-flk | shimmer | flags |")
    md.append("|---|---|---|---|---|---|---|---|---|---|")
    for r in shots:
        md.append(f"| {r['shot']} | {r['t0']}-{r['t1']} | {r['pulse']} | {r['drift']} | {r['flicker']} | {r['wobble']} | "
                  f"{r.get('soft_ratio', '')} | {r.get('edit_flicker', '')} | {r.get('shimmer', '')} | "
                  f"{'; '.join(r['flags']) or 'ok'} |")
    md.append("")
    md.append(f"audio: {json.dumps({k: v for k, v in aud.items() if k != 'flags'})} flags: {aud['flags'] or 'ok'}")
    (out / "qc.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    print(f"\nsheets + zoom strips: {out}")


if __name__ == "__main__":
    main()
