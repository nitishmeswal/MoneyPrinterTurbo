"""A/B bench: same shot, same seed, rendered three ways, with kernel profiles + machine traces.

    A  cu128  old single graph (realdrama av_clip)        <- today's pipeline
    B  cu128  MPT2 split (stage1 -> latents -> stage2)    <- proves the split changes nothing
    C  cu130  MPT2 split                                  <- native NVFP4 kernels

    .venv\\Scripts\\python.exe MPT2\\engine\\bench.py cu128     # A + B
    .venv\\Scripts\\python.exe MPT2\\engine\\bench.py cu130     # C (needs setup_env.py build)
    .venv\\Scripts\\python.exe MPT2\\engine\\bench.py compare   # frame/sharpness/Whisper diff + RESULTS.md
"""
import glob
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comfyctl  # noqa: E402
import ltx  # noqa: E402
from comfyctl import ROOT, rc  # noqa: E402
from tracelog import Tracer, report  # noqa: E402

B = os.path.join(ROOT, "bench")
OUT = os.path.join(B, "out")
TRACE = os.path.join(B, "trace.jsonl")
W, H, SEC, SEED, FPS = 704, 1280, 5, 7, 24                 # the season's real format: 9:16, 5 s shot
STILL_PROMPT = ("Glossy 3D animated feature film still, vertical frame. A small cheerful red delivery van with big round "
                "expressive eyes in its headlights and a friendly grille smile, parked in a busy sunny Indian street market, "
                "fruit carts and colourful awnings behind, soft warm global illumination, shallow depth of field.")
LINE = "à¤†à¤œ à¤¬à¤¾à¤œà¤¼à¤¾à¤° à¤®à¥‡à¤‚ à¤¬à¤¹à¥à¤¤ à¤­à¥€à¤¡à¤¼ à¤¹à¥ˆ, à¤œà¤²à¥à¤¦à¥€ à¤šà¤²à¥‹!"
CLIP_PROMPT = ("Glossy 3D animated feature film. The small red delivery van with headlight eyes stands in the sunny market, "
               "its eyes blink and its grille mouth moves as it speaks. The van says (cheerful, quick, Indian accent): "
               f"\"{LINE}\" Market chatter and distant horns. Only the van speaks. No music.")


def still():
    p = os.path.join(OUT, "ref_still.png")
    if not os.path.exists(p):
        rc.still(STILL_PROMPT, p, w=W, h=H, seed=SEED)
    return p


def kw():
    return dict(seconds=SEC, seed=SEED, w=W, h=H, fps=FPS, img_strength=1.0, img_compression=10)


def run_cu128():
    os.makedirs(OUT, exist_ok=True)
    tr = Tracer(TRACE, run_id="bench-" + time.strftime("%m%d-%H%M"))
    comfyctl.start("cu128")
    with tr.stage("still", env="cu128"):
        s = still()
    with tr.stage("encode", env="cu128"):                 # Gemma, once; then a fresh process without it
        rc.encode(CLIP_PROMPT), rc.encode(rc.LTX_NEG)
    prof = os.path.join(B, "profile", "cu128")
    comfyctl.start("cu128", profile_dir=prof, force_restart=True)
    with tr.stage("A_single", env="cu128") as x:
        x["out"] = ltx.single(s, CLIP_PROMPT, os.path.join(OUT, "A_cu128_single.mp4"), **kw())
    key = ltx.shot_key(s, CLIP_PROMPT, SEC, SEED, W, H, FPS, 1.0, 10) + "_cu128"
    with tr.stage("B_stage1", env="cu128") as x:
        ltx.stage1(s, CLIP_PROMPT, key, preview_mp4=os.path.join(OUT, "B_cu128_preview.mp4"), **kw())
    k2 = {k: v for k, v in kw().items() if k != "img_strength"}
    with tr.stage("B_stage2", env="cu128") as x:
        x["out"] = ltx.stage2(s, CLIP_PROMPT, key, os.path.join(OUT, "B_cu128_split.mp4"), **k2)
    print(report(TRACE))


def run_cu128_fresh():
    """B from a fresh process (A ran cold, B ran warm right after it): the fair split-vs-single timing."""
    tr = Tracer(TRACE, run_id="bench128f-" + time.strftime("%m%d-%H%M"))
    s = still()
    comfyctl.start("cu128", force_restart=True)
    key = ltx.shot_key(s, CLIP_PROMPT, SEC, SEED, W, H, FPS, 1.0, 10) + "_cu128fresh"
    with tr.stage("Bf_stage1", env="cu128"):
        ltx.stage1(s, CLIP_PROMPT, key, preview_mp4=os.path.join(OUT, "Bf_cu128_preview.mp4"), **kw())
    k2 = {k: v for k, v in kw().items() if k != "img_strength"}
    with tr.stage("Bf_stage2", env="cu128") as x:
        x["out"] = ltx.stage2(s, CLIP_PROMPT, key, os.path.join(OUT, "Bf_cu128_split.mp4"), **k2)
    print(report(TRACE))


def run_cu130():
    tr = Tracer(TRACE, run_id="bench130-" + time.strftime("%m%d-%H%M"))
    s = still()
    prof = os.path.join(B, "profile", "cu130")
    comfyctl.start("cu130", profile_dir=prof, force_restart=True)
    with tr.stage("C_stats", env="cu130") as x:
        st = comfyctl.system_stats()
        x["pytorch"] = st.get("system", {}).get("pytorch_version")
    key = ltx.shot_key(s, CLIP_PROMPT, SEC, SEED, W, H, FPS, 1.0, 10) + "_cu130"
    with tr.stage("C_stage1", env="cu130"):
        ltx.stage1(s, CLIP_PROMPT, key, preview_mp4=os.path.join(OUT, "C_cu130_preview.mp4"), **kw())
    k2 = {k: v for k, v in kw().items() if k != "img_strength"}
    with tr.stage("C_stage2", env="cu130") as x:
        x["out"] = ltx.stage2(s, CLIP_PROMPT, key, os.path.join(OUT, "C_cu130_split.mp4"), **k2)
    print(report(TRACE))


# ------------------------------------------------------------------------------------------------ comparison
def frames(path):
    import imageio_ffmpeg
    import numpy as np
    rd = imageio_ffmpeg.read_frames(path)
    meta = next(rd)
    w, h = meta["size"]
    return np.stack([np.frombuffer(f, np.uint8).reshape(h, w, 3) for f in rd]).astype(np.float32)


def sharp(fr):
    import numpy as np
    g = fr.mean(-1)
    lap = g[:, 1:-1, 1:-1] * 4 - g[:, :-2, 1:-1] - g[:, 2:, 1:-1] - g[:, 1:-1, :-2] - g[:, 1:-1, 2:]
    return float(np.mean(lap.var(axis=(1, 2))))


def whisper(paths):
    from faster_whisper import WhisperModel
    import difflib
    m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
    out = {}
    for p in paths:
        segs, _ = m.transcribe(p, language="hi", beam_size=5)
        txt = " ".join(s.text.strip() for s in segs)
        norm = lambda t: "".join(ch for ch in t if ch.isalnum())
        out[os.path.basename(p)] = {"heard": txt, "score": round(difflib.SequenceMatcher(None, norm(LINE), norm(txt)).ratio(), 2)}
    return out


def prof_summary(env):
    rows = {}
    for f in sorted(glob.glob(os.path.join(B, "profile", env, "call_*.json"))):
        d = json.load(open(f))
        rows[f"call {d['call']}"] = {"wall_s": d["wall_s"], "gpu_busy_share": d["gpu_busy_share"],
                                     "x_shape": d["x_shape"], "cats": {k: v["s"] for k, v in d["categories"].items()},
                                     "top3": [(k["name"][:90], k["s"]) for k in d["top_kernels"][:3]]}
    return rows


def compare():
    import numpy as np
    comfyctl.stop()                                          # free RAM for Whisper on CPU
    vids = {k: os.path.join(OUT, f) for k, f in
            (("A", "A_cu128_single.mp4"), ("B", "B_cu128_split.mp4"), ("Bf", "Bf_cu128_split.mp4"),
             ("C", "C_cu130_split.mp4"))}
    vids = {k: v for k, v in vids.items() if os.path.exists(v)}
    fr = {k: frames(v) for k, v in vids.items()}
    res = {"videos": {k: {"frames": int(f.shape[0]), "sharpness": round(sharp(f), 1)} for k, f in fr.items()}}
    for k in ("B", "Bf", "C"):
        if k in fr and "A" in fr:
            n = min(len(fr["A"]), len(fr[k]))
            d = np.abs(fr["A"][:n] - fr[k][:n])
            mse = float((d ** 2).mean())
            res[f"A_vs_{k}"] = {"mean_abs_diff_0_255": round(float(d.mean()), 3), "max_frame_mean_diff": round(float(d.mean(axis=(1, 2, 3)).max()), 3),
                                "psnr_db": round(10 * np.log10(255 ** 2 / mse), 2) if mse > 0 else "identical"}
    res["whisper"] = whisper(list(vids.values()))
    rows = [json.loads(l) for l in open(TRACE, encoding="utf-8") if l.strip()]
    res["timing_s"] = {r["stage"]: r["sec"] for r in rows if r["stage"][:2] in ("A_", "B_", "C_") and r["ok"]}
    res["machine"] = {r["stage"]: r.get("machine") for r in rows if r["stage"][:2] in ("A_", "B_", "C_") and r["ok"]}
    res["profile"] = {"cu128": prof_summary("cu128"), "cu130": prof_summary("cu130")}
    json.dump(res, open(os.path.join(B, "results.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    {"cu128": run_cu128, "cu128fresh": run_cu128_fresh, "cu130": run_cu130, "compare": compare}[sys.argv[1]]()
