"""EDIT: replace the hero with the cast character, shot by shot, with Wan 2.2 Animate (replacement mode).

    python discfilm/engine/gen.py <project> [shot ...] [--redo]

Each shot is generated in windows of up to 77 frames at the source frame rate. Window k>0 starts 5 frames early and
gets the last 5 generated frames of window k-1 as `continue_motion`, so the motion runs on without a seam; those 5
frames are trimmed off again. Windows are saved one by one (gen/<shot>/wNN.mp4), so a crash only loses one window.
Result: gen/<shot>.mp4 with exactly the shot's frame count at generation size.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "realdrama" / "engine"))
import comfy  # noqa: E402

from common import RAW, ROOT, FrameWriter, load_manifest, proj_dir, read_frames  # noqa: E402

_get_orig = comfy._get


def _patient_get(path, timeout=10):
    """While a 14B model streams from RAM the server can stall for >10 s; keep asking instead of giving up."""
    for k in range(20):
        try:
            return _get_orig(path, timeout=60)
        except Exception:
            if k == 19:
                raise
            time.sleep(5)


comfy._get = _patient_get

# Wan Animate twice took the GPU down ("GPU is lost", 244 W / 77 C) inside ComfyUI-GGUF's async weight copy
# (ops.py .to) while the 14B model streamed from pinned RAM. Run ComfyUI on the plain synchronous path instead.
SAFE_FLAGS = ("--disable-async-offload", "--disable-pinned-memory", "--disable-dynamic-vram", "--reserve-vram", "1.0")


def cool_down(hot=83, ok=70):
    """The card runs hot (82 C at full fan): before each window wait until it is back under `ok` if it hit `hot`."""
    import subprocess

    def temp():
        try:
            return int(subprocess.check_output(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"]).strip())
        except Exception:
            return 0
    t = temp()
    if t >= hot:
        print(f"GPU {t} C: cooling down", flush=True)
        while temp() > ok:
            time.sleep(10)

UNET = "Wan2.2-Animate-14B-Q4_K_M.gguf"
LORA_SPEED = "lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16.safetensors"
LORA_RELIGHT = "wan2.2_animate_14B_relight_lora_bf16.safetensors"
NEG = ("bright saturated colours, overexposed, static, blurry details, subtitles, text, watermark, worst quality, "
       "low quality, jpeg artifacts, ugly, deformed, extra fingers, badly drawn hands, badly drawn face, "
       "malformed limbs, fused fingers, cluttered background, three legs, walking backwards")
# 49-frame windows: 77 took ~46 s per step with 6.8 GB streamed from RAM and the driver reset mid-run (the card also
# drives the displays, Windows resets a GPU that stays busy on one call too long). Shorter windows = lighter calls.
WIN, CONT, STEPS, SHIFT, SEED = 49, 5, 6, 8.0, 20261126


def up4(n):
    """Smallest 4k+1 >= n (Wan frame counts)."""
    return max(5, ((n - 1 + 3) // 4) * 4 + 1)


def windows(n):
    """(slice_start, length, keep_from) per window; keep_from = frames to drop at the front (continue frames)."""
    out, s = [], 0
    while s < n:
        if s == 0:
            ln = min(WIN, up4(n))
            out.append((0, ln, 0))
            s = ln
        else:
            ln = min(WIN, up4(n - s + CONT))
            out.append((s - CONT, ln, CONT))
            s = s - CONT + ln
    return out


def vload(path, skip, cap, node_id, g):
    g[node_id] = {"class_type": "VHS_LoadVideoPath", "inputs": {"video": str(path), "force_rate": 0, "custom_width": 0,
                                                              "custom_height": 0, "frame_load_cap": cap,
                                                              "skip_first_frames": skip, "select_every_nth": 1}}
    return [node_id, 0]


def graph(cfg, ref_png, prep, skip, length, cont_mp4, fps, prefix, w, h, prompt=None):
    g = {
        "1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": UNET}},
        "2": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["1", 0], "lora_name": LORA_SPEED, "strength_model": 1.0}},
        "3": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["2", 0], "lora_name": LORA_RELIGHT, "strength_model": 1.0}},
        "4": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["3", 0], "shift": SHIFT}},
        "5": {"class_type": "CLIPLoader", "inputs": {"clip_name": "umt5_xxl_fp8_e4m3fn_scaled.safetensors", "type": "wan", "device": "default"}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["5", 0], "text": prompt or cfg["prompt"]}},
        "7": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["5", 0], "text": NEG}},
        "8": {"class_type": "VAELoader", "inputs": {"vae_name": "wan_2.1_vae.safetensors"}},
        "9": {"class_type": "CLIPVisionLoader", "inputs": {"clip_name": "clip_vision_h.safetensors"}},
        "10": {"class_type": "LoadImage", "inputs": {"image": ref_png}},
        "11": {"class_type": "CLIPVisionEncode", "inputs": {"clip_vision": ["9", 0], "image": ["10", 0], "crop": "none"}},
        "16": {"class_type": "ImageToMask", "inputs": {"image": ["15", 0], "channel": "red"}},
    }
    pose = vload(prep / "pose.mp4", skip, length, "12", g)
    face = vload(prep / "face.mp4", skip, length, "13", g)
    # Wan needs the character's area BLACK: given the clean plate (actor already erased) it just copied the empty set
    # and drew nobody (sh003 test 2026-11-27). The real plate is used later, behind the character, in pack.py.
    bg = vload(prep / "bg.mp4", skip, length, "14", g)
    vload(prep / "mask.mp4", skip, length, "15", g)
    anim = {"positive": ["6", 0], "negative": ["7", 0], "vae": ["8", 0], "width": w, "height": h, "length": length,
            "batch_size": 1, "clip_vision_output": ["11", 0], "reference_image": ["10", 0], "face_video": face,
            "pose_video": pose, "background_video": bg, "character_mask": ["16", 0],
            "continue_motion_max_frames": CONT, "video_frame_offset": 0}
    if cont_mp4:
        anim["continue_motion"] = vload(cont_mp4, 0, 0, "17", g)
    g["18"] = {"class_type": "WanAnimateToVideo", "inputs": anim}
    g["19"] = {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["18", 0], "negative": ["18", 1],
                                                    "latent_image": ["18", 2], "seed": SEED, "steps": STEPS, "cfg": 1.0,
                                                    "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}}
    g["20"] = {"class_type": "TrimVideoLatent", "inputs": {"samples": ["19", 0], "trim_amount": ["18", 3]}}
    g["21"] = {"class_type": "VAEDecode", "inputs": {"samples": ["20", 0], "vae": ["8", 0]}}
    g["22"] = {"class_type": "ImageFromBatch", "inputs": {"image": ["21", 0], "batch_index": ["18", 4], "length": 4096}}
    g["23"] = {"class_type": "VHS_VideoCombine", "inputs": {"images": ["22", 0], "frame_rate": fps, "loop_count": 0,
                                                           "filename_prefix": prefix, "format": "video/h264-mp4",
                                                           "pix_fmt": "yuv420p", "crf": 10, "save_metadata": False,
                                                           "trim_to_audio": False, "pingpong": False, "save_output": True}}
    return g


def reference(cfg, w, h, who=None):
    """The cast reference padded to this workspace's aspect (Wan centre-crops it to the generation size)."""
    import shutil
    import cast
    who = who or cfg["cast"]
    ref = cast.build(who, w, h, seed=cfg.get("cast_seed", 11))
    name = f"discfilm_{who}_ref_{w}x{h}.png"
    shutil.copyfile(ref, Path(comfy.INP) / name)
    return name


def frames_of(path, w, h):
    return [f.copy() for f in read_frames(path, w, h)]


def gen_shot(name, cfg, m, shot, redo=False):
    prep = proj_dir(name) / "prep" / shot["id"]
    crop = json.loads((prep / "crop.json").read_text())          # the shot's workspace (prep.py)
    w, h = crop["w"], crop["h"]
    stamp = (prep / "crop.json").stat().st_mtime                  # anything older belongs to an old workspace
    back = shot["id"] in cfg.get("back_view", [])        # seen from behind: back-of-head reference + prompt
    ref_png = reference(cfg, w, h, cfg.get("cast_back") if back else None)
    prompt = cfg.get("prompt_back") if back else None
    # per-shot prompt: a full-body wide needs hands described, or Wan invents them (sh015: black glove blobs,
    # the waist-up reference has no hands to copy)
    prompt = cfg.get("shot_prompt", {}).get(shot["id"], prompt)
    gd =proj_dir(name) / "gen" / shot["id"]
    final = proj_dir(name) / "gen" / f"{shot['id']}.mp4"
    if final.exists() and final.stat().st_mtime > stamp and not redo:
        print("have", shot["id"])
        return
    gd.mkdir(parents=True, exist_ok=True)
    n = shot["f1"] - shot["f0"]
    wins = windows(n)
    kept = []
    for k, (start, length, drop) in enumerate(wins):
        wp = gd / f"w{k:02d}.mp4"
        if not wp.exists() or wp.stat().st_mtime < stamp or redo:
            cont = None
            if k > 0:
                cont = gd / f"w{k - 1:02d}_tail.mp4"
                fw = FrameWriter(cont, w, h, m["fps_str"], crf=0)
                for f in kept[-CONT:]:
                    fw.write(f)
                fw.close()
            cool_down()
            t0 = time.time()
            hist = comfy.run(graph(cfg, ref_png, prep, start, length, cont, m["fps"], f"discfilm/{name}_{shot['id']}_w{k:02d}", w, h, prompt))
            vids = [f for f in comfy._outputs(hist) if f.endswith(".mp4")]
            Path(vids[-1]).replace(wp)
            print(f"{shot['id']} w{k:02d} {length}f in {time.time() - t0:.0f}s", flush=True)
        fr = frames_of(wp, w, h)
        need = min(n - len(kept), len(fr))
        kept += fr[:need]
    assert len(kept) == n, (shot["id"], len(kept), n)
    fw = FrameWriter(final, w, h, m["fps_str"], crf=10)
    for f in kept:
        fw.write(f)
    fw.close()
    print("done", shot["id"], n, "frames", flush=True)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    redo = "--redo" in sys.argv
    name = args[0]
    cfg = json.loads((ROOT / "projects" / f"{name}.json").read_text())
    m = load_manifest(name)
    only = args[1:]
    if not only and not cfg.get("approved"):
        print("full render not approved yet (set \"approved\": true in the project json); render single shots by id")
        return
    comfy.start(extra=SAFE_FLAGS)          # no-op if a ComfyUI is already up: start it fresh after a reboot
    order = only or [s["id"] for s in m["shots"] if s["id"] in cfg["hero"]]
    shots = {s["id"]: s for s in m["shots"]}
    for sid in order:
        if not (proj_dir(name) / "prep" / sid / "done").exists():
            print("skip (no prep)", sid)
            continue
        gen_shot(name, cfg, m, shots[sid], redo)


if __name__ == "__main__":
    main()
