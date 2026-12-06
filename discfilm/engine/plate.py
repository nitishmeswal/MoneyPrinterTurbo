"""PLATE: erase the original actor and rebuild the real background behind him (a "clean plate").

    python discfilm/engine/plate.py <project> [shot ...] [--force]

ProPainter (flow-guided video inpainting) fills the actor's area mostly with REAL pixels borrowed from earlier and
later frames, where the camera or the actor moved and revealed the background; only what is never seen gets
synthesised. Wan then draws only the new character, and pack.py lays him over this plate, so the background
around him stays real footage.

prep/<shot>/plate.mp4   clean plate at generation size
prep/<shot>/plate_qc.jpg  original | tight mask | plate, 3 frames
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import torch
from PIL import Image

from common import ROOT, FrameWriter, load_manifest, proj_dir, read_frames

PP = Path(r"C:\AI\ProPainter")
sys.path.insert(0, str(PP))
from model.modules.flow_comp_raft import RAFT_bi  # noqa: E402
from model.propainter import InpaintGenerator  # noqa: E402
from model.recurrent_flow_completion import RecurrentFlowCompleteNet  # noqa: E402

SEG, OVER = 110, 16          # frames per ProPainter pass (fits 12 GB at 960x400 fp16), crossfaded overlap
FORCE = "--force" in sys.argv


class Painter:
    def __init__(self):
        self.dev = torch.device("cuda")
        w = PP / "weights"
        self.raft = RAFT_bi(str(w / "raft-things.pth"), self.dev)
        self.flow = RecurrentFlowCompleteNet(str(w / "recurrent_flow_completion.pth")).to(self.dev).eval().half()
        for p in self.flow.parameters():
            p.requires_grad = False
        self.model = InpaintGenerator(model_path=str(w / "ProPainter.pth")).to(self.dev).eval().half()

    @torch.no_grad()
    def __call__(self, frames, masks, dil=2, neighbor=10, ref_stride=10, raft_iter=20):
        """frames: list of HxWx3 uint8 RGB; masks: list of HxW bool. Returns list of uint8 frames."""
        import scipy.ndimage
        h, w = frames[0].shape[:2]
        t = len(frames)
        fm = [scipy.ndimage.binary_dilation(m, iterations=dil) for m in masks]
        x = torch.from_numpy(np.stack(frames)).permute(0, 3, 1, 2).float().div(255).unsqueeze(0).to(self.dev) * 2 - 1
        mk = torch.from_numpy(np.stack(fm)).float()[None, :, None].to(self.dev)
        flows_f, flows_b = [], []
        clip = 8
        for f in range(0, t, clip):
            e = min(t, f + clip)
            a, b = self.raft(x[:, max(0, f - 1) if f else 0:e], iters=raft_iter)
            flows_f.append(a)
            flows_b.append(b)
        gt = (torch.cat(flows_f, 1).half(), torch.cat(flows_b, 1).half())
        x, mk = x.half(), mk.half()
        pred, _ = self.flow.forward_bidirect_flow(gt, mk)
        pred = self.flow.combine_flow(gt, pred, mk)
        masked = x * (1 - mk)
        prop, upd_mask = self.model.img_propagation(masked, pred, mk, "nearest")
        upd = x * (1 - mk) + prop.view(1, t, 3, h, w) * mk
        upd_mask = upd_mask.view(1, t, 1, h, w)
        # pixels the flow propagation filled with real footage from other frames (vs. left for the transformer to invent)
        known = ((mk[0, :, 0] > 0.5) & (upd_mask[0, :, 0] < 0.5)).cpu().numpy()
        comp = [None] * t
        stride = neighbor // 2
        for f in range(0, t, stride):
            nb = list(range(max(0, f - stride), min(t, f + stride + 1)))
            refs = [i for i in range(0, t, ref_stride) if i not in nb]
            ids = nb + refs
            out = self.model(upd[:, ids], (pred[0][:, nb[:-1]], pred[1][:, nb[:-1]]), mk[:, ids], upd_mask[:, ids], len(nb))
            out = ((out.view(-1, 3, h, w).float() + 1) / 2).clamp(0, 1).permute(0, 2, 3, 1).cpu().numpy() * 255
            for k, idx in enumerate(nb):
                m3 = fm[idx][:, :, None]
                img = out[k] * m3 + frames[idx] * (1 - m3)
                comp[idx] = img if comp[idx] is None else comp[idx] * 0.5 + img * 0.5
        torch.cuda.empty_cache()
        return [c.astype(np.uint8) for c in comp], known


def plate_shot(pt, name, cfg, m, shot):
    pd = proj_dir(name) / "prep" / shot["id"]
    if (pd / "plate.mp4").exists() and (pd / "plate.mp4").stat().st_mtime > (pd / "crop.json").stat().st_mtime and not FORCE:
        print("have", shot["id"])
        return
    crop = json.loads((pd / "crop.json").read_text())          # the shot's workspace (see prep.py)
    gw, gh, (x0, y0, x1, y1) = crop["w"], crop["h"], crop["box"]
    n = shot["f1"] - shot["f0"]
    t0 = (shot["f0"] - 0.5) / m["fps"]
    interp = cv2.INTER_AREA if crop["scale"] < 1 else cv2.INTER_CUBIC
    src = [cv2.resize(f[y0:y1, x0:x1], (gw, gh), interpolation=interp)
           for _, f in zip(range(n), read_frames(proj_dir(name) / "source.mp4", m["w"], m["h"], start=t0))]
    tight = [f[:, :, 0] > 127 for f in read_frames(pd / "tight.mp4", gw, gh)]
    out = np.zeros((n, gh, gw, 3), np.float32)
    wsum = np.zeros((n, 1, 1, 1), np.float32)
    s = 0
    while s < n:
        e = min(n, s + SEG)
        if e - s < SEG and s > 0:                      # last piece: take a full-length window ending at n
            s = max(0, n - SEG)
        res, _ = pt(src[s:e], tight[s:e])
        ramp = np.ones(e - s, np.float32)
        if s > 0:
            ramp[:OVER] = np.linspace(0, 1, OVER + 2)[1:-1]
        if e < n:
            ramp[-OVER:] = np.linspace(1, 0, OVER + 2)[1:-1]
        out[s:e] += np.stack(res).astype(np.float32) * ramp[:, None, None, None]
        wsum[s:e] += ramp[:, None, None, None]
        if e >= n:
            break
        s = e - OVER
    plate = (out / np.maximum(wsum, 1e-6)).clip(0, 255).astype(np.uint8)
    # Real vs invented: a background pixel is real if the actor uncovers it in SOME frame of the shot (ProPainter then
    # copies it across). Pixels he covers in every frame were never filmed: Wan paints those instead of a smear.
    # The pixel test cannot see camera moves (a pan that follows the actor reveals the set even though he stays in
    # the same spot of the frame); shots whose plate was checked by eye are listed in plate_trust: all of it is real.
    if shot["id"] in cfg.get("plate_trust", []):
        known = list(tight)
    else:
        never = np.logical_and.reduce(tight)
        never = cv2.dilate(never.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))).astype(bool)
        known = [t & ~never for t in tight]
    fw = FrameWriter(pd / "plate.mp4", gw, gh, m["fps_str"], crf=8)
    for f in plate:
        fw.write(f)
    fw.close()
    fw = FrameWriter(pd / "known.mp4", gw, gh, m["fps_str"], crf=0)
    for k in known:
        fw.write(np.repeat(k[:, :, None] * 255, 3, 2).astype(np.uint8))
    fw.close()
    # what Wan gets as background: the real frame, the actor swapped for real plate pixels, black only where
    # nothing real exists (Wan invents those, in context)
    fw = FrameWriter(pd / "wanbg.mp4", gw, gh, m["fps_str"], crf=8)
    for i in range(n):
        f = src[i].copy()
        f[known[i]] = plate[i][known[i]]
        f[tight[i] & ~known[i]] = 0
        fw.write(f)
    fw.close()
    cover = float(np.mean([k[t].sum() / max(1, t.sum()) for k, t in zip(known, tight)]))
    (pd / "plate.json").write_text(json.dumps({"real_coverage": round(cover, 3)}))
    rows = []
    for i in np.linspace(0, n - 1, 3).astype(int):
        mk = src[i].copy()
        mk[tight[i]] = (mk[tight[i]] * 0.4 + np.array([0, 255, 0]) * 0.6).astype(np.uint8)
        pk = plate[i].copy()                           # invented (not real) plate pixels tinted magenta
        inv = tight[i] & ~known[i]
        pk[inv] = (pk[inv] * 0.5 + np.array([255, 0, 255]) * 0.5).astype(np.uint8)
        rows.append(np.concatenate([src[i], mk, pk], 1))
    q = np.concatenate(rows, 0)
    Image.fromarray(q).resize((q.shape[1] // 2, q.shape[0] // 2)).save(pd / "plate_qc.jpg", quality=85)
    print("plate", shot["id"], n, "frames, real coverage", round(cover, 3), flush=True)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    name = args[0]
    cfg = json.loads((ROOT / "projects" / f"{name}.json").read_text())
    m = load_manifest(name)
    pt = Painter()
    for shot in m["shots"]:
        if shot["id"] in cfg["hero"] and (not args[1:] or shot["id"] in args[1:]):
            if (proj_dir(name) / "prep" / shot["id"] / "tight.mp4").exists():
                plate_shot(pt, name, cfg, m, shot)
            else:
                print("skip (no tight mask)", shot["id"])


if __name__ == "__main__":
    main()
