"""Render one MoneyPrinterTurbo / realdrama LTX-2.5 clip on someone else's GPU through the gpu-rewards network.

    python gpu-rewards/renter/mpt_clip.py --image still.png --prompt "..." --seconds 5 --seed 7 --out take.mp4
    python gpu-rewards/renter/mpt_clip.py --server https://<tunnel>.trycloudflare.com ...

It builds the same graph as realdrama.engine.comfy.av_clip (LTX-2.5 distilled two-stage, image -> video with its own
audio), but the text prompt goes in PRE-ENCODED: the host loads the .pt with the safe MeshLoadCond node and never
needs the 14 GB text encoder. Prompts come from C:\\AI\\condcache (the cache realdrama already keeps); a prompt
that isn't cached yet is encoded first with --encode, which runs your own ComfyUI the way realdrama always does.

Flow: renter account (saved in %LOCALAPPDATA%\\GPUScope\\renter.json) -> test credits if low -> upload still +
2 encoded prompts (content-addressed) -> submit job (escrow held) -> watch signed receipts -> download the mp4 ->
print the settlement from the ledger. Test credits only: no real money moves.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
from realdrama.engine import comfy as rc  # noqa: E402  (constants only, unless --encode)

CREDS = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "GPUScope", "renter.json")
NEEDS_NODES = ["MeshLoadCond", "VHS_VideoCombine", "LTXVImgToVideoInplace", "LTXVDualCFGGuider"]


# ------------------------------------------------------------------ http
class Api:
    def __init__(self, base, token=None):
        self.base, self.token = base.rstrip("/"), token

    def call(self, method, path, body=None, raw=None, timeout=60):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        req = urllib.request.Request(self.base + path, data=data, method=method)
        req.add_header("Content-Type", "application/octet-stream" if raw is not None else "application/json")
        if self.token:
            req.add_header("Authorization", "Bearer " + self.token)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                out = r.read()
                return out if path.find("/outputs/") >= 0 else (json.loads(out) if out else None)
        except urllib.error.HTTPError as e:
            try:
                msg = json.loads(e.read()).get("error")
            except Exception:
                msg = str(e)
            raise SystemExit(f"{method} {path} -> {e.code}: {msg}") from None


def renter(api: Api, name: str) -> Api:
    creds = {}
    if os.path.exists(CREDS):
        with open(CREDS, encoding="utf-8") as f:
            creds = json.load(f)
    me = creds.get(api.base)
    if me:
        api.token = me["token"]
        try:
            api.call("GET", "/v1/me")
            return api
        except SystemExit:
            print("saved renter account is unknown to this coordinator: creating a new one")
    r = api.call("POST", "/v1/renters", {"name": name})
    creds[api.base] = {"id": r["id"], "token": r["token"]}
    os.makedirs(os.path.dirname(CREDS), exist_ok=True)
    with open(CREDS, "w", encoding="utf-8") as f:
        json.dump(creds, f, indent=1)
    api.token = r["token"]
    print(f"renter account {r['id']} created (token saved in {CREDS})")
    return api


def upload(api: Api, path: str, name: str) -> dict:
    with open(path, "rb") as f:
        data = f.read()
    r = api.call("PUT", "/v1/inputs", raw=data, timeout=300)
    assert r["sha256"] == hashlib.sha256(data).hexdigest()
    print(f"  uploaded {name}  {len(data) / 2**20:.1f} MB")
    return {"name": name, "sha256": r["sha256"]}


# ------------------------------------------------------------------ graph (mirror of realdrama av_clip)
def graph(image_name, pos_name, neg_name, seconds, seed, w=1280, h=704, fps=24, img_strength=0.7, img_compression=None,
          dit=None):
    img_compression = rc.LTX_IMG_COMPRESSION if img_compression is None else img_compression
    length = int(seconds * fps) + 1
    length -= (length - 1) % 8                                       # frames % 8 == 1
    return {
        "1": rc.dit_loader(dit),
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "ltx-2.5-video-vae-bf16.safetensors"}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": "ltx-2.5-audio-vae-bf16.safetensors"}},
        "5": {"class_type": "LatentUpscaleModelLoader", "inputs": {"model_name": "ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors"}},
        "6": {"class_type": "MeshLoadCond", "inputs": {"file": pos_name}},
        "7": {"class_type": "MeshLoadCond", "inputs": {"file": neg_name}},
        "8": {"class_type": "LTXVConditioning", "inputs": {"positive": ["6", 0], "negative": ["7", 0], "frame_rate": float(fps)}},
        "9": {"class_type": "LoadImage", "inputs": {"image": image_name}},
        "10": {"class_type": "ImageScale", "inputs": {"image": ["9", 0], "upscale_method": "lanczos", "width": w, "height": h, "crop": "center"}},
        "11": {"class_type": "LTXVPreprocess", "inputs": {"image": ["10", 0], "img_compression": img_compression}},
        "12": {"class_type": "EmptyLTXVLatentVideo", "inputs": {"width": w // 2, "height": h // 2, "length": length, "batch_size": 1}},
        "13": {"class_type": "LTXVImgToVideoInplace", "inputs": {"vae": ["3", 0], "image": ["11", 0], "latent": ["12", 0],
                                                                "strength": img_strength, "bypass": False}},
        "14": {"class_type": "LTXVEmptyLatentAudio", "inputs": {"audio_vae": ["4", 0], "frames_number": length, "frame_rate": fps, "batch_size": 1}},
        "15": {"class_type": "LTXVConcatAVLatent", "inputs": {"video_latent": ["13", 0], "audio_latent": ["14", 0]}},
        "16": {"class_type": "LTXVDualCFGGuider", "inputs": {"model": ["1", 0], "positive": ["8", 0], "negative": ["8", 1],
                                                            "video_cfg": 1.0, "audio_cfg": 1.0}},
        "17": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "18": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler_ancestral"}},
        "19": {"class_type": "ManualSigmas", "inputs": {"sigmas": "1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0"}},
        "20": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["17", 0], "guider": ["16", 0], "sampler": ["18", 0],
                                                                "sigmas": ["19", 0], "latent_image": ["15", 0]}},
        "21": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["20", 0]}},
        "22": {"class_type": "LTXVLatentUpsampler", "inputs": {"samples": ["21", 0], "upscale_model": ["5", 0], "vae": ["3", 0]}},
        "23": {"class_type": "LTXVImgToVideoInplace", "inputs": {"vae": ["3", 0], "image": ["11", 0], "latent": ["22", 0],
                                                                "strength": 1.0, "bypass": False}},
        "24": {"class_type": "LTXVConcatAVLatent", "inputs": {"video_latent": ["23", 0], "audio_latent": ["21", 1]}},
        "25": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed + 1}},
        "26": {"class_type": "ManualSigmas", "inputs": {"sigmas": "0.85, 0.7250, 0.4219, 0.0"}},
        "27": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["25", 0], "guider": ["16", 0], "sampler": ["18", 0],
                                                                "sigmas": ["26", 0], "latent_image": ["24", 0]}},
        "28": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["27", 0]}},
        "29": {"class_type": "VAEDecodeTiled", "inputs": dict({"samples": ["28", 0], "vae": ["3", 0]}, **rc.LTX_DECODE)},
        "30": {"class_type": "LTXVAudioVAEDecode", "inputs": {"samples": ["28", 1], "audio_vae": ["4", 0]}},
        "31": {"class_type": "VHS_VideoCombine", "inputs": {"images": ["29", 0], "audio": ["30", 0], "frame_rate": fps, "loop_count": 0,
                                                           "filename_prefix": "mesh_av/" + uuid.uuid4().hex[:8], "format": "video/h264-mp4",
                                                           "pix_fmt": "yuv420p", "crf": 14, "save_metadata": False, "trim_to_audio": False,
                                                           "pingpong": False, "save_output": True}},
    }


def cond_file(prompt: str, encode: bool) -> str:
    p = os.path.join(rc.CONDCACHE, rc.cond_key(prompt) + ".pt")
    if not os.path.exists(p):
        if not encode:
            raise SystemExit(f"prompt not encoded yet ({os.path.basename(p)} missing in {rc.CONDCACHE}).\n"
                             "Rerun with --encode (uses your own ComfyUI on this PC, as realdrama does).")
        rc.encode(prompt)
    return p


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--server", default=os.environ.get("GPUMESH_SERVER", "http://127.0.0.1:8797"))
    ap.add_argument("--image", required=True)
    ap.add_argument("--prompt", help="the shot prompt (or --prompt-file)")
    ap.add_argument("--prompt-file")
    ap.add_argument("--seconds", type=float, default=5)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-minutes", type=int, default=30)
    ap.add_argument("--max-rate", type=int, default=2500, help="highest rate you accept, paise per hour")
    ap.add_argument("--img-strength", type=float, default=0.7, help="realdrama 0.7; memelive 1.0 (locks frame 0)")
    ap.add_argument("--img-compression", type=int, default=None, help="realdrama 18; memelive 10 (sharper)")
    ap.add_argument("--encode", action="store_true", help="encode an uncached prompt with your own ComfyUI first")
    ap.add_argument("--name", default=os.environ.get("COMPUTERNAME", "studio"))
    ap.add_argument("--dit", default=None, help="LTX DiT file the host must have (default: this PC's). RTX 30/40 hosts: "
                    "ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors or ltx-2.5-22b-distilled-Q4_K_M.gguf")
    ap.add_argument("--vram", type=int, default=12, help="minimum host VRAM in GB (8 for an 8 GB GGUF host)")
    ap.add_argument("--size", default="1280x704", help="WxH; 8 GB hosts: try 1024x576 or 768x448")
    a = ap.parse_args()
    prompt = a.prompt or open(a.prompt_file, encoding="utf-8").read().strip()
    if a.seconds > 7:
        raise SystemExit("12 GB cards top out at ~7 s of 1280x704 per clip: split the shot")

    pos, neg = cond_file(prompt, a.encode), cond_file(rc.LTX_NEG, a.encode)
    api = renter(Api(a.server), a.name)
    me = api.call("GET", "/v1/me")
    if me["cash"] < 20000:
        api.call("POST", "/v1/credits", {"rupees": 500})
        print("added ₹500 TEST credits (not real money)")

    print("uploading inputs")
    with open(a.image, "rb") as f:
        img_sha = hashlib.sha256(f.read()).hexdigest()
    ins = [upload(api, a.image, f"mesh_{img_sha[:16]}{os.path.splitext(a.image)[1].lower()}"),
           upload(api, pos, f"cond_{os.path.basename(pos)}"),
           upload(api, neg, f"cond_{os.path.basename(neg)}")]
    dit = a.dit or rc.LTX_DIT
    w, h = (int(v) for v in a.size.lower().split("x"))
    wf = graph(ins[0]["name"], ins[1]["name"], ins[2]["name"], a.seconds, a.seed, w=w, h=h,
               img_strength=a.img_strength, img_compression=a.img_compression, dit=dit)
    needs = NEEDS_NODES + (["UnetLoaderGGUF"] if dit.lower().endswith(".gguf") else [])
    job = api.call("POST", "/v1/jobs", {"type": "comfyui", "maxMinutes": a.max_minutes,
                                        "payload": {"workflow": wf, "inputs": ins},
                                        "spec": {"vramGB": a.vram, "models": [dit], "nodes": needs,
                                                 "maxRatePerHour": a.max_rate}})
    print(f"job {job['id']} queued: ₹{job['hold'] / 100:.2f} held in escrow (worst case: "
          f"₹{a.max_rate / 100:.2f}/h for {a.max_minutes} min); the rate is fixed when a host takes it")
    hold = job["hold"]

    t0, seen = time.time(), (None, -1)
    while True:
        j = api.call("GET", f"/v1/jobs/{job['id']}")
        now = (j["status"], j["receipts"])
        if now != seen:
            where = f" on {j['host']}" if j.get("host") else (f" ({j['waiting']})" if j.get("waiting") else "")
            if j.get("quote") and j["status"] == "assigned":
                where += f" at ₹{j['quote']['ratePerHour'] / 100:.2f}/h"
            print(f"  {time.time() - t0:6.0f} s  {j['status']}{where}  signed receipts: {j['receipts']}")
            seen = now
        if j["status"] == "failed" and j.get("retriedAs"):
            print(f"  attempt failed ({j.get('error')}): retrying as {j['retriedAs']}")
            job = {"id": j["retriedAs"]}
            continue
        if j["status"] in ("done", "failed"):
            break
        time.sleep(5)
    if j["status"] == "failed":
        raise SystemExit(f"job failed: {j.get('error')}")

    vids = [o["name"] for o in j["outputs"] if o["name"].endswith(".mp4")]
    pick = ([v for v in vids if v.endswith("-audio.mp4")] or vids or [None])[-1]
    if not pick:
        raise SystemExit(f"job finished but returned no mp4: {j['outputs']}")
    data = api.call("GET", f"/v1/jobs/{j['id']}/outputs/{pick}", timeout=600)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "wb") as f:
        f.write(data)
    res = j.get("result") or {}
    print(f"saved {a.out}  ({len(data) / 2**20:.1f} MB, sha256 {hashlib.sha256(data).hexdigest()[:16]}…)")
    if res:
        rej = res.get("rejectedReceipts") or []
        print(f"settled: billed {res['billedHours'] * 60:.1f} verified GPU-min · you paid ₹{res['gross'] / 100:.2f} · "
              f"host gets ₹{res['hostGets'] / 100:.2f} · fee ₹{res['fee'] / 100:.2f} · "
              f"refunded to you ₹{(j.get('hold') or hold) / 100 - res['gross'] / 100:.2f}"
              + (f" · {len(rej)} receipt(s) not billed: {sorted(set(r['why'] for r in rej))}" if rej else ""))
    v = api.call("GET", "/v1/ledger/verify")
    print(f"ledger: {'VERIFIED' if v['ok'] else 'BROKEN'} · {v['entries']} entries")


if __name__ == "__main__":
    main()
