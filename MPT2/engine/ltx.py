"""LTX-2.5 two-stage recipe split at the stage boundary (same nodes, seeds and sigmas as realdrama comfy.av_clip).

    stage1(shot)  8 steps at half size  -> latents saved (MPT2SaveAV) + optional cheap half-size preview mp4
    stage2(shot)  latents loaded -> x2 latent upscale -> 3 refine steps at full size -> decode -> final mp4

Why split: the scheduler runs stage 1 for EVERY shot, QCs the previews (Whisper words, motion, faces), and spends
stage 2 (~60% of a clip's GPU time) only on approved takes. Same seed + same inputs => stage2(stage1(x)) equals the
single-graph av_clip output (bench.py measures the frame difference instead of assuming it).
"""
import hashlib
import json
import os
import shutil
import uuid

from comfyctl import rc

DIT = rc.LTX_DIT
VAE_V = "ltx-2.5-video-vae-bf16.safetensors"
VAE_A = "ltx-2.5-audio-vae-bf16.safetensors"
UPSCALER = "ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors"
SIGMAS_1 = "1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0"
SIGMAS_2 = "0.85, 0.7250, 0.4219, 0.0"
DECODE = dict(rc.LTX_DECODE)                     # 64/16 temporal tiles: no 3 Hz pulse (realdrama 2026-11-23)
RECIPE = 1                                       # bump when anything below changes the pixels (cache keys include it)


def frames(seconds, fps):
    n = int(seconds * fps) + 1
    return n - (n - 1) % 8                       # LTX needs frames % 8 == 1


def shot_key(still_path, prompt, seconds, seed, w, h, fps=24, img_strength=1.0, img_compression=18, stage="s1"):
    """Content address of a stage output: same inputs -> same file -> never rendered twice."""
    hs = hashlib.sha256()
    with open(still_path, "rb") as f:
        hs.update(f.read())
    blob = json.dumps({"still": hs.hexdigest(), "prompt": prompt, "neg": rc.LTX_NEG, "sec": seconds, "seed": seed,
                       "w": w, "h": h, "fps": fps, "str": img_strength, "comp": img_compression, "dit": DIT,
                       "recipe": RECIPE, "stage": stage}, sort_keys=True)
    return f"{stage}_" + hashlib.sha256(blob.encode()).hexdigest()[:20]


def _stage_input(still_path):
    name = "mpt2_" + uuid.uuid4().hex[:8] + os.path.splitext(still_path)[1]
    os.makedirs(rc.INP, exist_ok=True)
    shutil.copyfile(still_path, os.path.join(rc.INP, name))
    return name


def _common(name, prompt, w, h, fps, img_compression):
    """Loaders + conditioning + the preprocessed first frame (needed by both stages)."""
    pk, nk = rc.encode(prompt), rc.encode(rc.LTX_NEG)       # cached on disk; Gemma only loads on a cache miss
    return {
        "1": rc.dit_loader(DIT),
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": VAE_V}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": VAE_A}},
        "6": {"class_type": "RDLoadCond", "inputs": {"key": pk}},
        "7": {"class_type": "RDLoadCond", "inputs": {"key": nk}},
        "8": {"class_type": "LTXVConditioning", "inputs": {"positive": ["6", 0], "negative": ["7", 0], "frame_rate": float(fps)}},
        "9": {"class_type": "LoadImage", "inputs": {"image": name}},
        "10": {"class_type": "ImageScale", "inputs": {"image": ["9", 0], "upscale_method": "lanczos", "width": w, "height": h, "crop": "center"}},
        "11": {"class_type": "LTXVPreprocess", "inputs": {"image": ["10", 0], "img_compression": img_compression}},
        "16": {"class_type": "LTXVDualCFGGuider", "inputs": {"model": ["1", 0], "positive": ["8", 0], "negative": ["8", 1],
                                                            "video_cfg": 1.0, "audio_cfg": 1.0}},
        "18": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler_ancestral"}},
    }


def _video_out(node_img, node_audio, fps, prefix):
    return {"class_type": "VHS_VideoCombine", "inputs": {
        "images": node_img, "audio": node_audio, "frame_rate": fps, "loop_count": 0, "filename_prefix": prefix,
        "format": "video/h264-mp4", "pix_fmt": "yuv420p", "crf": 14, "save_metadata": False, "trim_to_audio": False,
        "pingpong": False, "save_output": True}}


def stage1(still_path, prompt, key, seconds=5, seed=1, w=1280, h=704, fps=24, img_strength=1.0, img_compression=18,
           preview_mp4=None):
    name = _stage_input(still_path)
    length = frames(seconds, fps)
    g = _common(name, prompt, w, h, fps, img_compression)
    g.update({
        "12": {"class_type": "EmptyLTXVLatentVideo", "inputs": {"width": w // 2, "height": h // 2, "length": length, "batch_size": 1}},
        "13": {"class_type": "LTXVImgToVideoInplace", "inputs": {"vae": ["3", 0], "image": ["11", 0], "latent": ["12", 0],
                                                                "strength": img_strength, "bypass": False}},
        "14": {"class_type": "LTXVEmptyLatentAudio", "inputs": {"audio_vae": ["4", 0], "frames_number": length, "frame_rate": fps, "batch_size": 1}},
        "15": {"class_type": "LTXVConcatAVLatent", "inputs": {"video_latent": ["13", 0], "audio_latent": ["14", 0]}},
        "17": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "19": {"class_type": "ManualSigmas", "inputs": {"sigmas": SIGMAS_1}},
        "20": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["17", 0], "guider": ["16", 0], "sampler": ["18", 0],
                                                                "sigmas": ["19", 0], "latent_image": ["15", 0]}},
        "21": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["20", 0]}},
        "40": {"class_type": "MPT2SaveAV", "inputs": {"video": ["21", 0], "audio": ["21", 1], "key": key}},
    })
    if preview_mp4:
        g["41"] = {"class_type": "VAEDecodeTiled", "inputs": dict({"samples": ["21", 0], "vae": ["3", 0]}, **DECODE)}
        g["42"] = {"class_type": "LTXVAudioVAEDecode", "inputs": {"samples": ["21", 1], "audio_vae": ["4", 0]}}
        g["43"] = _video_out(["41", 0], ["42", 0], fps, "mpt2_prev/" + uuid.uuid4().hex[:8])
    hist = rc.run(g)
    if preview_mp4:
        rc._take_av(hist, preview_mp4)
    return key


def stage2(still_path, prompt, s1_key, out_mp4, seconds=5, seed=1, w=1280, h=704, fps=24, img_compression=18):
    name = _stage_input(still_path)
    g = _common(name, prompt, w, h, fps, img_compression)
    g.update({
        "5": {"class_type": "LatentUpscaleModelLoader", "inputs": {"model_name": UPSCALER}},
        "21": {"class_type": "MPT2LoadAV", "inputs": {"key": s1_key}},
        "22": {"class_type": "LTXVLatentUpsampler", "inputs": {"samples": ["21", 0], "upscale_model": ["5", 0], "vae": ["3", 0]}},
        "23": {"class_type": "LTXVImgToVideoInplace", "inputs": {"vae": ["3", 0], "image": ["11", 0], "latent": ["22", 0],
                                                                "strength": 1.0, "bypass": False}},
        "24": {"class_type": "LTXVConcatAVLatent", "inputs": {"video_latent": ["23", 0], "audio_latent": ["21", 1]}},
        "25": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed + 1}},
        "26": {"class_type": "ManualSigmas", "inputs": {"sigmas": SIGMAS_2}},
        "27": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["25", 0], "guider": ["16", 0], "sampler": ["18", 0],
                                                                "sigmas": ["26", 0], "latent_image": ["24", 0]}},
        "28": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["27", 0]}},
        "29": {"class_type": "VAEDecodeTiled", "inputs": dict({"samples": ["28", 0], "vae": ["3", 0]}, **DECODE)},
        "30": {"class_type": "LTXVAudioVAEDecode", "inputs": {"samples": ["28", 1], "audio_vae": ["4", 0]}},
        "31": _video_out(["29", 0], ["30", 0], fps, "mpt2_av/" + uuid.uuid4().hex[:8]),
    })
    return rc._take_av(rc.run(g), out_mp4)


def single(still_path, prompt, out_mp4, seconds=5, seed=1, w=1280, h=704, fps=24, img_strength=1.0, img_compression=18):
    """The old one-graph path (realdrama av_clip) with the same knobs, for A/B."""
    old = rc.LTX_IMG_COMPRESSION
    rc.LTX_IMG_COMPRESSION = img_compression
    try:
        return rc.av_clip(still_path, prompt, out_mp4, seconds=seconds, seed=seed, w=w, h=h, fps=fps, img_strength=img_strength)
    finally:
        rc.LTX_IMG_COMPRESSION = old
