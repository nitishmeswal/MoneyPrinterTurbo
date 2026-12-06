"""selfcast ComfyUI graphs, on top of the realdrama driver (realdrama/engine/comfy.py: server start/restart, run, edit).

ia2v_clip = image + the user's voice WAV -> video lip-synced to that exact audio (LTX-2.5 distilled, two stages).
It is realdrama's `av_clip` with the empty audio latent swapped for the encoded voice, frozen by SCFreezeLatent
(custom node C:\\AI\\ComfyUI\\custom_nodes\\sc_selfcast: all-zero noise mask), in both stages. The sampler then only
generates video; the returned audio is the VAE round-trip of the voice, and `mux_voice` puts the original WAV back.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "realdrama", "engine"))
import comfy as rc  # noqa: E402  (realdrama driver)

FFMPEG = None


def ffmpeg():
    global FFMPEG
    if FFMPEG is None:
        try:
            import imageio_ffmpeg
            FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:  # noqa: BLE001
            FFMPEG = "ffmpeg"
    return FFMPEG


def wav_seconds(path):
    import wave
    with wave.open(path, "rb") as w:
        return w.getnframes() / float(w.getframerate())


def ia2v_clip(image_path, wav_path, prompt, out_mp4, seed=1, w=1280, h=704, fps=24, img_strength=1.0, tail=0.25,
              debug_audio=None):
    """Lip-synced clip of the person in `image_path` speaking `wav_path`. Length = the WAV + `tail` seconds.
    debug_audio = a .flac path: also save the audio the sampler ended with (should equal the input voice if frozen)."""
    tag = uuid.uuid4().hex[:8]
    os.makedirs(rc.INP, exist_ok=True)
    img = f"sc_{tag}{os.path.splitext(image_path)[1]}"
    aud = f"sc_{tag}.wav"
    shutil.copyfile(image_path, os.path.join(rc.INP, img))
    shutil.copyfile(wav_path, os.path.join(rc.INP, aud))
    voice_s = wav_seconds(wav_path)
    tail = max(0.04, min(tail, 7.0 - voice_s))                        # 12 GB budget: ~7 s at 1280x704 / 704x1280
    seconds = voice_s + tail
    length = int(seconds * fps) + 1
    length += (8 - (length - 1) % 8) % 8                              # frames % 8 == 1, never shorter than the voice
    g = {
        "1": rc.dit_loader(),
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "ltx-2.5-video-vae-bf16.safetensors"}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": "ltx-2.5-audio-vae-bf16.safetensors"}},
        "5": {"class_type": "LatentUpscaleModelLoader", "inputs": {"model_name": "ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors"}},
        "6": {"class_type": "RDLoadCond", "inputs": {"key": rc.encode(prompt)}},
        "7": {"class_type": "RDLoadCond", "inputs": {"key": rc.encode(rc.LTX_NEG)}},
        "8": {"class_type": "LTXVConditioning", "inputs": {"positive": ["6", 0], "negative": ["7", 0], "frame_rate": float(fps)}},
        "9": {"class_type": "LoadImage", "inputs": {"image": img}},
        "10": {"class_type": "ImageScale", "inputs": {"image": ["9", 0], "upscale_method": "lanczos", "width": w, "height": h, "crop": "center"}},
        "11": {"class_type": "LTXVPreprocess", "inputs": {"image": ["10", 0], "img_compression": 10}},
        # the voice: encode, freeze (zero noise mask) -> the sampler leaves it untouched
        "a1": {"class_type": "LoadAudio", "inputs": {"audio": aud}},
        "a2": {"class_type": "LTXVAudioVAEEncode", "inputs": {"audio": ["a1", 0], "audio_vae": ["4", 0]}},
        "a3": {"class_type": "SCFreezeLatent", "inputs": {"samples": ["a2", 0]}},
        # stage 1: half resolution
        "12": {"class_type": "EmptyLTXVLatentVideo", "inputs": {"width": w // 2, "height": h // 2, "length": length, "batch_size": 1}},
        "13": {"class_type": "LTXVImgToVideoInplace", "inputs": {"vae": ["3", 0], "image": ["11", 0], "latent": ["12", 0],
                                                                "strength": img_strength, "bypass": False}},
        "15": {"class_type": "LTXVConcatAVLatent", "inputs": {"video_latent": ["13", 0], "audio_latent": ["a3", 0]}},
        "16": {"class_type": "LTXVDualCFGGuider", "inputs": {"model": ["1", 0], "positive": ["8", 0], "negative": ["8", 1],
                                                            "video_cfg": 1.0, "audio_cfg": 1.0}},
        "17": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "18": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler_ancestral"}},
        "19": {"class_type": "ManualSigmas", "inputs": {"sigmas": "1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0"}},
        "20": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["17", 0], "guider": ["16", 0], "sampler": ["18", 0],
                                                                "sigmas": ["19", 0], "latent_image": ["15", 0]}},
        "21": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["20", 0]}},
        # stage 2: x2 latent upscale + 3 refine steps, the same frozen voice re-attached
        "22": {"class_type": "LTXVLatentUpsampler", "inputs": {"samples": ["21", 0], "upscale_model": ["5", 0], "vae": ["3", 0]}},
        "23": {"class_type": "LTXVImgToVideoInplace", "inputs": {"vae": ["3", 0], "image": ["11", 0], "latent": ["22", 0],
                                                                "strength": 1.0, "bypass": False}},
        "24": {"class_type": "LTXVConcatAVLatent", "inputs": {"video_latent": ["23", 0], "audio_latent": ["a3", 0]}},
        "25": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed + 1}},
        "26": {"class_type": "ManualSigmas", "inputs": {"sigmas": "0.85, 0.7250, 0.4219, 0.0"}},
        "27": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["25", 0], "guider": ["16", 0], "sampler": ["18", 0],
                                                                "sigmas": ["26", 0], "latent_image": ["24", 0]}},
        "28": {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": ["27", 0]}},
        "29": {"class_type": "VAEDecodeTiled", "inputs": dict({"samples": ["28", 0], "vae": ["3", 0]}, **rc.LTX_DECODE)},
        "31": {"class_type": "VHS_VideoCombine", "inputs": {"images": ["29", 0], "frame_rate": fps, "loop_count": 0,
                                                           "filename_prefix": "sc_av/" + tag, "format": "video/h264-mp4",
                                                           "pix_fmt": "yuv420p", "crf": 14, "save_metadata": False,
                                                           "pingpong": False, "save_output": True}},
    }
    if debug_audio:
        g["d1"] = {"class_type": "LTXVAudioVAEDecode", "inputs": {"samples": ["28", 1], "audio_vae": ["4", 0]}}
        g["d2"] = {"class_type": "SaveAudio", "inputs": {"audio": ["d1", 0], "filename_prefix": "sc_dbg/" + tag}}
    hist = rc.run(g)
    if debug_audio:
        fl = [f for f in rc._outputs(hist, "audio") if f.endswith(".flac")]
        if fl:
            shutil.move(fl[-1], debug_audio)
    silent = [f for f in rc._outputs(hist) if f.endswith(".mp4")][-1]
    mux_voice(silent, wav_path, out_mp4)
    os.remove(silent)
    return out_mp4


def mux_voice(video, wav, out_mp4):
    """Original voice WAV over the generated picture (no VAE round-trip on the audio)."""
    os.makedirs(os.path.dirname(out_mp4) or ".", exist_ok=True)
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", out_mp4], check=True)
    return out_mp4
