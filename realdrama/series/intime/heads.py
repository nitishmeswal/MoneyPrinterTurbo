"""Head tracks for the TIME HI PAISA HAI clocks: where is the top of each character's head on every clip frame?

C:\\AI\\comfy-env\\Scripts\\python.exe realdrama\\series\\intime\\heads.py <jobs.json> [--cpu]
jobs.json = [{"clip": ".../sNNN.mp4", "out": ".../heads/sNNN.json", "n": 1|2, "ffmpeg": "..."}]

BiRefNet (ZhengPeng7/BiRefNet, cached in the HF hub) segments the characters every 3rd frame. For n characters the
mask is split at the emptiest column(s) near the expected gaps; per part, the top of the silhouette is the head top
(ears count; the clock sits above whatever is highest), x = centre of the columns near that top, w = silhouette
width just below it (sets the clock size). Samples are median-filtered and interpolated to every frame.
Output: {"n": n, "frames": [[[x, y_top, w] | null, ...], ...]} in 0..1 clip coordinates.
"""
import json
import os
import subprocess
import sys

os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np  # noqa: E402
import torch  # noqa: E402

STEP = 3
AW, AH = 176, 320                      # analysis size (9:16)


def frames(ffmpeg, path, w=AW * 2, h=AH * 2):
    p = subprocess.run([ffmpeg, "-v", "error", "-i", path, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 3)


def load(dev):
    from transformers import AutoModelForImageSegmentation
    m = AutoModelForImageSegmentation.from_pretrained("ZhengPeng7/BiRefNet", trust_remote_code=True)
    m.to(dev).eval()
    return m.half() if dev == "cuda" else m.float()       # the checkpoint loads as fp16


MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)


@torch.no_grad()
def masks(model, imgs, dev):
    x = torch.from_numpy(np.stack(imgs)).permute(0, 3, 1, 2).float() / 255
    x = torch.nn.functional.interpolate(x, (1024, 1024), mode="bilinear", align_corners=False)
    x = ((x - MEAN) / STD).to(dev)
    if dev == "cuda":
        x = x.half()
    y = model(x)[-1].sigmoid().float()
    y = torch.nn.functional.interpolate(y, (AH, AW), mode="bilinear", align_corners=False)
    return y[:, 0].cpu().numpy()


def anchors(m, n):
    b = m > 0.5
    colsum = b.sum(0).astype(float)
    if n == 1:
        ranges = [(0, AW)]
    else:
        sm = np.convolve(colsum, np.ones(9) / 9, mode="same")
        cuts = []
        for j in range(1, n):
            c = j * AW / n
            lo, hi = int(c - 0.2 * AW), int(c + 0.2 * AW)
            cuts.append(lo + int(np.argmin(sm[lo:hi])))
        edges = [0] + cuts + [AW]
        ranges = list(zip(edges[:-1], edges[1:]))
    out = []
    for a, z in ranges:
        sub = b[:, a:z]
        cols = np.where(sub.sum(0) > 0.05 * AH)[0]                 # columns with real body in them
        if len(cols) == 0:
            out.append(None)
            continue
        tops = np.array([np.argmax(sub[:, c]) for c in cols])
        yt = float(np.percentile(tops, 2))
        near = cols[tops <= yt + 0.06 * AH]
        x = (a + near.mean()) / AW
        row = min(AH - 1, int(yt + 0.10 * AH))
        wc = np.where(sub[row])[0]
        w = (wc.max() - wc.min()) / AW if len(wc) else 0.25
        out.append([round(x, 4), round(yt / AH, 4), round(float(min(max(w, 0.12), 0.6)), 4)])
    return out


def crowd_peaks(m, max_n=8):
    """Every head in a crowd: local tops of the silhouette skyline (min y per column), at least 11% of the width apart."""
    b = m > 0.5
    has = b.sum(0) > 0.05 * AH
    top = np.where(has, b.argmax(0), AH).astype(float)
    top = np.convolve(np.pad(top, 4, mode="edge"), np.ones(9) / 9, mode="valid")
    cand = [x for x in range(3, AW - 3) if has[x] and top[x] <= top[max(0, x - 8):x + 9].min() + 0.5 and top[x] < 0.75 * AH]
    peaks = []
    for x in sorted(cand, key=lambda c: top[c]):
        if all(abs(x - p) > 0.11 * AW for p in peaks):
            peaks.append(x)
        if len(peaks) >= max_n:
            break
    return [[round(x / AW, 4), round(top[x] / AH, 4), 0.15] for x in sorted(peaks)]


def smooth(samples, n, total):
    """samples: list of (frame_index, anchors) -> per-frame anchors, median over 5 samples, linear in between."""
    res = [[None] * n for _ in range(total)]
    for i in range(n):
        pts = [(f, a[i]) for f, a in samples if a and a[i]]
        if not pts:
            continue
        fs = np.array([p[0] for p in pts], float)
        v = np.array([p[1] for p in pts], float)
        med = np.array([np.median(v[max(0, k - 2):k + 3], axis=0) for k in range(len(v))])
        for c in range(3):
            col = np.interp(np.arange(total), fs, med[:, c])
            for f in range(total):
                if res[f][i] is None:
                    res[f][i] = [0, 0, 0]
                res[f][i][c] = round(float(col[f]), 4)
    return res


def main():
    jobs = json.load(open(sys.argv[1]))
    dev = "cpu" if "--cpu" in sys.argv or not torch.cuda.is_available() else "cuda"
    model = load(dev)
    for job in jobs:
        if os.path.exists(job["out"]) and os.path.getmtime(job["out"]) > os.path.getmtime(job["clip"]):
            continue
        fr = frames(job["ffmpeg"], job["clip"])
        if "--max" in sys.argv:                                   # quick test on the first N frames
            fr = fr[:int(sys.argv[sys.argv.index("--max") + 1])]
        if job["n"] == "crowd":                                   # locked-off crowd: heads from the first frame
            peaks = crowd_peaks(masks(model, [fr[0]], dev)[0])
            os.makedirs(os.path.dirname(job["out"]), exist_ok=True)
            json.dump({"n": "crowd", "frames": [peaks] * len(fr)}, open(job["out"], "w"))
            print(f"  heads {os.path.basename(job['clip'])}  crowd={len(peaks)}", flush=True)
            continue
        idx = list(range(0, len(fr), STEP)) + ([len(fr) - 1] if (len(fr) - 1) % STEP else [])
        samples = []
        for k in range(0, len(idx), 4):
            batch = idx[k:k + 4]
            for f, m in zip(batch, masks(model, [fr[j] for j in batch], dev)):
                samples.append((f, anchors(m, job["n"])))
        os.makedirs(os.path.dirname(job["out"]), exist_ok=True)
        json.dump({"n": job["n"], "frames": smooth(samples, job["n"], len(fr))}, open(job["out"], "w"))
        first = samples[0][1] if samples else None
        print(f"  heads {os.path.basename(job['clip'])}  n={job['n']}  first={first}", flush=True)


if __name__ == "__main__":
    main()
