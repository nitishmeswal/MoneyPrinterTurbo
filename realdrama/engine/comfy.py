"""Headless ComfyUI driver: photoreal stills (Z-Image-Turbo), silent image-to-video (Wan 2.2 I2V A14B GGUF + LightX2V 4-step)
and image-to-video WITH generated audio + lip-sync (LTX-2.5 distilled, `av_clip`).

ComfyUI lives in C:\\AI\\ComfyUI with its own venv C:\\AI\\comfy-env. This module starts it on demand (port 8188),
queues API-format graphs built in code, and waits for the files to appear. ComfyUI handles VRAM offloading,
which is what lets a 14B video model run on a 12 GB card.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
import urllib.request
import uuid

COMFY = r"C:\AI\ComfyUI"            # on the NVMe: D: is a slow laptop HDD and streaming weights from it took 8 min/step
# 2026-12-01 (MPT2 bench): torch cu130 (C:\AI\mpt2-env) turns on comfy-kitchen's fused NVFP4 kernels: same LTX take,
# 2.4x faster (stage-1 step 4.2 -> 1.0 s). Default to it; RD_COMFY_ENV=cu128 falls back to the old env.
_ENVS = {"cu130": r"C:\AI\mpt2-env\Scripts\python.exe", "cu128": r"C:\AI\comfy-env\Scripts\python.exe"}
_ENV = os.environ.get("RD_COMFY_ENV", "cu130" if os.path.exists(_ENVS["cu130"]) else "cu128")
PY = _ENVS[_ENV]
HOST = "127.0.0.1:8188"


def _has_sage():
    r = subprocess.run([PY, "-c", "import importlib.util as u,sys;sys.exit(0 if u.find_spec('sageattention') else 1)"],
                       capture_output=True)
    return r.returncode == 0
OUT = os.path.join(COMFY, "output")
INP = os.path.join(COMFY, "input")

# ------------------------------------------------------------------ server
def _get(path, timeout=10):
    with urllib.request.urlopen(f"http://{HOST}{path}", timeout=timeout) as r:
        return json.loads(r.read())


def alive():
    try:
        _get("/system_stats", 3)
        return True
    except Exception:
        return False


def start(extra=()):
    """Start ComfyUI in the background if it is not already up. Logs to D:\\tools\\comfy.log."""
    if alive():
        return
    log = open(r"C:\AI\comfy.log", "ab")
    sage = ["--use-sage-attention"] if _has_sage() else []      # SageAttention 2.2 wheel exists for cu128 only
    args = [PY, "main.py", "--listen", "127.0.0.1", "--port", "8188", "--disable-auto-launch",
            "--preview-method", "none", *sage, *extra]
    subprocess.Popen(args, cwd=COMFY, stdout=log, stderr=subprocess.STDOUT,
                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    for _ in range(240):
        if alive():
            return
        time.sleep(1)
    raise RuntimeError("ComfyUI did not start; see C:\\AI\\comfy.log")


def restart():
    """Kill and relaunch ComfyUI. After a CUDA out-of-memory inside a kernel the server stays up but every request
    (even /system_stats) fails with 'CUDA error: out of memory'; /free cannot recover that, a fresh process can."""
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { $_.CommandLine -match "
                    "'main.py --listen 127.0.0.1 --port 8188' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"],
                   capture_output=True)
    time.sleep(8)
    start()


def free():
    """Unload models between the image and video stages so each gets the whole card."""
    try:
        req = urllib.request.Request(f"http://{HOST}/free", data=json.dumps({"unload_models": True, "free_memory": True}).encode(),
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=30).read()
    except Exception:
        pass


def run(graph, timeout=3600):
    """Queue a graph and block until it finishes. Returns the history entry."""
    start()
    body = json.dumps({"prompt": graph, "client_id": uuid.uuid4().hex}).encode()
    req = urllib.request.Request(f"http://{HOST}/prompt", data=body, headers={"Content-Type": "application/json"})
    try:
        pid = json.loads(urllib.request.urlopen(req, timeout=60).read())["prompt_id"]
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ComfyUI rejected the graph: {e.read().decode(errors='replace')[:2000]}") from None
    t0 = time.time()
    while time.time() - t0 < timeout:
        h = _get(f"/history/{pid}")
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("status_str") == "error":
                msgs = [m for m in st.get("messages", []) if m[0] == "execution_error"]
                raise RuntimeError(f"ComfyUI error: {json.dumps(msgs)[:3000]}")
            if st.get("completed", True):
                return h[pid]
        time.sleep(1.5)
    raise TimeoutError(pid)


def _outputs(hist, key="images"):
    files = []
    for node in hist["outputs"].values():
        for item in node.get(key, []) + node.get("gifs", []):
            files.append(os.path.join(OUT, item.get("subfolder", ""), item["filename"]))
    return files


# ------------------------------------------------------------------ stills: Z-Image-Turbo
def still(prompt, out_png, w=1344, h=768, seed=1, steps=9):
    """One photoreal still. Z-Image-Turbo: 8-9 steps, cfg 1, shift 3, res_multistep."""
    g = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "z_image_turbo_bf16.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_4b_fp8_mixed.safetensors", "type": "lumina2", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "ae.safetensors"}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": prompt}},
        "5": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["4", 0]}},
        "6": {"class_type": "EmptySD3LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "7": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["1", 0], "shift": 3.0}},
        "8": {"class_type": "KSampler", "inputs": {"model": ["7", 0], "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["6", 0],
                                                   "seed": seed, "steps": steps, "cfg": 1.0, "sampler_name": "res_multistep",
                                                   "scheduler": "simple", "denoise": 1.0}},
        "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["3", 0]}},
        "10": {"class_type": "SaveImage", "inputs": {"images": ["9", 0], "filename_prefix": "rd_still/" + uuid.uuid4().hex[:8]}},
    }
    src = _outputs(run(g))[0]
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    shutil.move(src, out_png)
    return out_png


# ------------------------------------------------------------------ edit: Qwen-Image-Edit-2511 (face/identity + fixes)
QEDIT_UNET = "qwen-image-edit-2511-Q5_K_M.gguf"
QEDIT_LORA = "Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors"
QEDIT_TE = "qwen_2.5_vl_7b_fp8_scaled.safetensors"


def edit(images, prompt, out_png, seed=1, steps=4, mp=1.0, size=None):
    """Qwen-Image-Edit-2511 with the Lightning 4-step LoRA (ComfyUI 2511 template: AuraFlow shift 3.1, CFGNorm,
    index_timestep_zero reference latents). images = 1-3 paths; image 1 is the canvas that gets edited, images 2-3 are
    references ("give the man in image 1 the face of the man in image 2"). size=(w, h) resizes the result back."""
    names = []
    os.makedirs(INP, exist_ok=True)
    for p in images:
        n = "rq_" + uuid.uuid4().hex[:8] + os.path.splitext(p)[1]
        shutil.copyfile(p, os.path.join(INP, n))
        names.append(n)
    g = {
        "1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": QEDIT_UNET}},
        "2": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["1", 0], "lora_name": QEDIT_LORA, "strength_model": 1.0}},
        "3": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["2", 0], "shift": 3.1}},
        "4": {"class_type": "CFGNorm", "inputs": {"model": ["3", 0], "strength": 1.0}},
        "5": {"class_type": "CLIPLoader", "inputs": {"clip_name": QEDIT_TE, "type": "qwen_image", "device": "default"}},
        "6": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
    }
    refs = {}
    for i, n in enumerate(names):
        g[f"i{i}"] = {"class_type": "LoadImage", "inputs": {"image": n}}
        g[f"s{i}"] = {"class_type": "ImageScaleToTotalPixels", "inputs": {"image": [f"i{i}", 0], "upscale_method": "lanczos",
                                                                          "megapixels": mp, "resolution_steps": 16}}
        refs[f"image{i + 1}"] = [f"s{i}", 0]
    for k, text in (("p", prompt), ("n", "")):
        g[k] = {"class_type": "TextEncodeQwenImageEditPlus", "inputs": {"clip": ["5", 0], "vae": ["6", 0], "prompt": text, **refs}}
        g[k + "m"] = {"class_type": "FluxKontextMultiReferenceLatentMethod",
                      "inputs": {"conditioning": [k, 0], "reference_latents_method": "index_timestep_zero"}}
    g["7"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["s0", 0], "vae": ["6", 0]}}
    g["8"] = {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["pm", 0], "negative": ["nm", 0],
                                                   "latent_image": ["7", 0], "seed": seed, "steps": steps, "cfg": 1.0,
                                                   "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}}
    g["9"] = {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["6", 0]}}
    g["10"] = {"class_type": "SaveImage", "inputs": {"images": ["9", 0], "filename_prefix": "rd_edit/" + uuid.uuid4().hex[:8]}}
    src = _outputs(run(g))[0]
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    if size:
        from PIL import Image
        Image.open(src).convert("RGB").resize(size, Image.LANCZOS).save(out_png)
        os.remove(src)
    else:
        shutil.move(src, out_png)
    return out_png


# ------------------------------------------------------------------ motion: Wan 2.2 I2V
WAN_NEG = ("static, frozen, still image, slideshow, blurry, low quality, jpeg artifacts, deformed face, distorted hands, "
           "extra fingers, extra limbs, morphing, flicker, overexposed, subtitles, text, watermark, cartoon, anime, CGI, 3d render")


def clip(image_path, prompt, out_mp4, w=848, h=480, frames=81, seed=1, upscale=True, interp=2, fps=16):
    """Animate one still into a clip. 4 steps total: 2 on the high-noise expert, 2 on the low-noise expert.

    Output: an mp4 at fps*interp (RIFE), upscaled 2x with RealESRGAN when upscale=True.
    """
    name = "rd_" + uuid.uuid4().hex[:8] + os.path.splitext(image_path)[1]
    os.makedirs(INP, exist_ok=True)
    shutil.copyfile(image_path, os.path.join(INP, name))
    g = {
        "1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": "Wan2.2-I2V-A14B-HighNoise-Q4_K_M.gguf"}},
        "2": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": "Wan2.2-I2V-A14B-LowNoise-Q4_K_M.gguf"}},
        "3": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["1", 0], "strength_model": 1.0,
              "lora_name": "wan2.2_i2v_A14b_high_noise_lora_rank64_lightx2v_4step_1022.safetensors"}},
        "4": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["2", 0], "strength_model": 1.0,
              "lora_name": "wan2.2_i2v_A14b_low_noise_lora_rank64_lightx2v_4step_1022.safetensors"}},
        "5": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["3", 0], "shift": 5.0}},
        "6": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["4", 0], "shift": 5.0}},
        "7": {"class_type": "CLIPLoader", "inputs": {"clip_name": "umt5_xxl_fp8_e4m3fn_scaled.safetensors", "type": "wan", "device": "default"}},
        "8": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["7", 0], "text": prompt}},
        "9": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["7", 0], "text": WAN_NEG}},
        "10": {"class_type": "VAELoader", "inputs": {"vae_name": "wan_2.1_vae.safetensors"}},
        "11": {"class_type": "LoadImage", "inputs": {"image": name}},
        "12": {"class_type": "ImageScale", "inputs": {"image": ["11", 0], "upscale_method": "lanczos", "width": w, "height": h, "crop": "center"}},
        "13": {"class_type": "WanImageToVideo", "inputs": {"positive": ["8", 0], "negative": ["9", 0], "vae": ["10", 0], "start_image": ["12", 0],
                                                          "width": w, "height": h, "length": frames, "batch_size": 1}},
        "14": {"class_type": "KSamplerAdvanced", "inputs": {"model": ["5", 0], "positive": ["13", 0], "negative": ["13", 1], "latent_image": ["13", 2],
                                                            "add_noise": "enable", "noise_seed": seed, "steps": 4, "cfg": 1.0,
                                                            "sampler_name": "euler", "scheduler": "simple", "start_at_step": 0, "end_at_step": 2,
                                                            "return_with_leftover_noise": "enable"}},
        "15": {"class_type": "KSamplerAdvanced", "inputs": {"model": ["6", 0], "positive": ["13", 0], "negative": ["13", 1], "latent_image": ["14", 0],
                                                            "add_noise": "disable", "noise_seed": seed, "steps": 4, "cfg": 1.0,
                                                            "sampler_name": "euler", "scheduler": "simple", "start_at_step": 2, "end_at_step": 10000,
                                                            "return_with_leftover_noise": "disable"}},
        "16": {"class_type": "VAEDecode", "inputs": {"samples": ["15", 0], "vae": ["10", 0]}},
    }
    img = ["16", 0]
    if upscale:
        g["17"] = {"class_type": "UpscaleModelLoader", "inputs": {"model_name": "RealESRGAN_x2plus.pth"}}
        g["18"] = {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["17", 0], "image": img}}
        img = ["18", 0]
    if interp > 1:
        g["19"] = {"class_type": "RIFE VFI", "inputs": {"frames": img, "ckpt_name": "rife49.pth", "clear_cache_after_n_frames": 10,
                                                       "multiplier": interp, "fast_mode": True, "ensemble": True, "scale_factor": 1.0,
                                                       "dtype": "float16", "torch_compile": False, "batch_size": 4}}
        img = ["19", 0]
    g["20"] = {"class_type": "VHS_VideoCombine", "inputs": {"images": img, "frame_rate": fps * interp, "loop_count": 0,
                                                           "filename_prefix": "rd_clip/" + uuid.uuid4().hex[:8], "format": "video/h264-mp4",
                                                           "pix_fmt": "yuv420p", "crf": 14, "save_metadata": False, "trim_to_audio": False,
                                                           "pingpong": False, "save_output": True}}
    hist = run(g)
    vids = [f for f in _outputs(hist) if f.endswith(".mp4")]
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    shutil.move(vids[-1], out_mp4)
    return out_mp4


def _take_av(hist, out_mp4):
    """VHS writes name.mp4 (silent) and name-audio.mp4 when audio is attached: keep the one with sound."""
    vids = [f for f in _outputs(hist) if f.endswith(".mp4")]
    withaudio = [f for f in vids if f.endswith("-audio.mp4")] or vids
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    shutil.move(withaudio[-1], out_mp4)
    for f in vids:
        if os.path.exists(f):
            os.remove(f)
    return out_mp4


# ------------------------------------------------------------------ motion + sound: LTX-2.5 (audio-video in one pass)
# The NVFP4 DiT needs an RTX 50-series (Blackwell) card. Other machines set MPT_LTX_DIT (setup/machine.ps1 does it):
# RTX 30/40 with 16 GB+ -> ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors (same model, int8),
# 8-12 GB cards       -> ltx-2.5-22b-distilled-Q4_K_M.gguf (ComfyUI-GGUF). Unset = this PC's NVFP4 file, unchanged graphs.
LTX_DIT = os.environ.get("MPT_LTX_DIT") or "ltx-2.5-22b-distilled-transformer-nvfp4.safetensors"
LTX_TE = "gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors"


def dit_loader(name=None):
    """Graph node that loads the LTX DiT: UnetLoaderGGUF for a .gguf file, else ComfyUI's UNETLoader."""
    name = name or LTX_DIT
    if name.lower().endswith(".gguf"):
        return {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": name}}
    return {"class_type": "UNETLoader", "inputs": {"unet_name": name, "weight_dtype": "default"}}
LTX_NEG = ("pc game, console game, video game, cartoon, anime, CGI, childish, ugly, blurry, low quality, deformed face, "
           "distorted hands, extra fingers, morphing, flicker, subtitles, text, watermark, background music, singing")


# VAEDecodeTiled: temporal_size 16 made every 8th frame ~45% softer = a 3 Hz pulse/jitter in every ep01/ep02 clip
# (measured 2026-11-23, s012: boundary/mid sharpness 0.55 -> 1.05 with 64/16, +12% mean sharpness, same render time).
LTX_DECODE = dict(tile_size=512, overlap=64, temporal_size=64, temporal_overlap=16)
LTX_IMG_COMPRESSION = 18                                                              # LTXVPreprocess (template default)
CONDCACHE = r"C:\AI\condcache"


def cond_key(prompt):
    import hashlib
    return "ltx_" + hashlib.sha1(prompt.encode()).hexdigest()[:16]


def encode(prompt):
    """Gemma-4 encode one prompt to C:\\AI\\condcache (custom node rd_condcache). Encoder and DiT together overflow
    32 GB RAM, so episodes encode every prompt first, free the encoder, then sample from the cache."""
    key = cond_key(prompt)
    if not os.path.exists(os.path.join(CONDCACHE, key + ".pt")):
        run({"1": {"class_type": "CLIPLoader", "inputs": {"clip_name": LTX_TE, "type": "ltxv", "device": "default"}},
             "2": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["1", 0], "text": prompt}},
             "3": {"class_type": "RDSaveCond", "inputs": {"conditioning": ["2", 0], "key": key}}})
    return key


def av_clip(image_path, prompt, out_mp4, seconds=5, seed=1, w=1280, h=704, fps=24, dit=LTX_DIT, img_strength=0.7):
    """Image -> video WITH its own audio (dialogue lip-synced, sfx, room tone), LTX-2.5 distilled two-stage recipe
    from ComfyUI's built-in "Image to Video (LTX-2.5)" template: 8 steps at half size, x2 latent upscale, 3 refine steps."""
    name = "rd_" + uuid.uuid4().hex[:8] + os.path.splitext(image_path)[1]
    os.makedirs(INP, exist_ok=True)
    shutil.copyfile(image_path, os.path.join(INP, name))
    length = int(seconds * fps) + 1
    length -= (length - 1) % 8                                       # frames % 8 == 1
    g = {
        "1": dit_loader(dit),
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": LTX_TE, "type": "ltxv", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "ltx-2.5-video-vae-bf16.safetensors"}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": "ltx-2.5-audio-vae-bf16.safetensors"}},
        "5": {"class_type": "LatentUpscaleModelLoader", "inputs": {"model_name": "ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors"}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": prompt}},
        "7": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": LTX_NEG}},
        "8": {"class_type": "LTXVConditioning", "inputs": {"positive": ["6", 0], "negative": ["7", 0], "frame_rate": float(fps)}},
        "9": {"class_type": "LoadImage", "inputs": {"image": name}},
        "10": {"class_type": "ImageScale", "inputs": {"image": ["9", 0], "upscale_method": "lanczos", "width": w, "height": h, "crop": "center"}},
        "11": {"class_type": "LTXVPreprocess", "inputs": {"image": ["10", 0], "img_compression": LTX_IMG_COMPRESSION}},
        # stage 1: half resolution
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
        # stage 2: x2 latent upscale + 3 refine steps at full resolution
        "22": {"class_type": "LTXVLatentUpsampler", "inputs": {"samples": ["21", 0], "upscale_model": ["5", 0], "vae": ["3", 0]}},
        "23": {"class_type": "LTXVImgToVideoInplace", "inputs": {"vae": ["3", 0], "image": ["11", 0], "latent": ["22", 0],
                                                                "strength": 1.0, "bypass": False}},
        "24": {"class_type": "LTXVConcatAVLatent", "inputs": {"video_latent": ["23", 0], "audio_latent": ["21", 1]}},
        "25": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed + 1}},
        "26": {"class_type": "ManualSigmas", "inputs": {"sigmas": "0.85, 0.7250, 0.4219, 0.0"}},
        "27": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["25", 0], "guider": ["16", 0], "sampler": ["18", 0],
                                                                "sigmas": ["26", 0], "latent_image": ["24", 0]}},
        "28": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["27", 0]}},
        "29": {"class_type": "VAEDecodeTiled", "inputs": dict({"samples": ["28", 0], "vae": ["3", 0]}, **LTX_DECODE)},
        "30": {"class_type": "LTXVAudioVAEDecode", "inputs": {"samples": ["28", 1], "audio_vae": ["4", 0]}},
        "31": {"class_type": "VHS_VideoCombine", "inputs": {"images": ["29", 0], "audio": ["30", 0], "frame_rate": fps, "loop_count": 0,
                                                           "filename_prefix": "rd_av/" + uuid.uuid4().hex[:8], "format": "video/h264-mp4",
                                                           "pix_fmt": "yuv420p", "crf": 14, "save_metadata": False, "trim_to_audio": False,
                                                           "pingpong": False, "save_output": True}},
    }
    pk, nk = cond_key(prompt), cond_key(LTX_NEG)
    if all(os.path.exists(os.path.join(CONDCACHE, k + ".pt")) for k in (pk, nk)):
        del g["2"]                                                  # cached: the text encoder is never loaded
        g["6"] = {"class_type": "RDLoadCond", "inputs": {"key": pk}}
        g["7"] = {"class_type": "RDLoadCond", "inputs": {"key": nk}}
    return _take_av(run(g), out_mp4)
