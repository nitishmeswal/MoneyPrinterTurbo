"""Mouth re-render to an exact voice track: LatentSync 1.5 (ByteDance, Apache-2.0, 256 px mouth, ~8 GB VRAM).

  C:\\AI\\latentsync-env\\Scripts\\python.exe lipsync.py <video.mp4> <voice.wav> <out.mp4> [--steps 20] [--cfg 1.5]

Why: LTX-2.5 with the voice frozen gives good motion and timing but its lips don't follow the voice (SyncNet 0.5-0.7);
LatentSync redraws only the lower face to match the audio, then SyncNet scores the result (syncscore.py).
Setup notes (Windows):
  - insightface 0.7.3 (Gourieff cp312 wheel) dies importing an unused 3D-mask cython add-on under any numpy;
    a stub module for it is inserted first (detection + 106 landmarks are plain onnxruntime).
  - PATH's Python312\\Scripts\\ffmpeg.exe is ancient; imageio's ffmpeg goes first (C:\\AI\\selfcast-models\\bin).
  - LatentSync hard-codes checkpoints/whisper/tiny.pt; the 1.5 weights live in C:\\AI\\LatentSync\\checkpoints-1.5.
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
import types

LS = r"C:\AI\LatentSync"
CK = os.path.join(LS, "checkpoints-1.5")
BIN = r"C:\AI\selfcast-models\bin"


def _prepare():
    stub = types.ModuleType("insightface.thirdparty.face3d.mesh.cython.mesh_core_cython")
    sys.modules[stub.__name__] = stub
    if not os.path.exists(os.path.join(BIN, "ffmpeg.exe")):
        import imageio_ffmpeg
        os.makedirs(BIN, exist_ok=True)
        shutil.copyfile(imageio_ffmpeg.get_ffmpeg_exe(), os.path.join(BIN, "ffmpeg.exe"))
    os.environ["PATH"] = BIN + os.pathsep + os.environ["PATH"]
    tiny = os.path.join(LS, "checkpoints", "whisper", "tiny.pt")
    if not os.path.exists(tiny):
        os.makedirs(os.path.dirname(tiny), exist_ok=True)
        shutil.copyfile(os.path.join(CK, "whisper", "tiny.pt"), tiny)
    sys.path.insert(0, LS)


def lipsync(video, audio, out, steps=20, cfg=1.5, seed=1247, deepcache=True):
    cwd = os.getcwd()
    video, audio, out = (os.path.abspath(os.path.join(cwd, p)) for p in (video, audio, out))
    _prepare()
    os.chdir(LS)
    try:
        from omegaconf import OmegaConf
        import scripts.inference as inf
        cfgf = OmegaConf.load("configs/unet/stage2.yaml")
        args = argparse.Namespace(unet_config_path="configs/unet/stage2.yaml",
                                  inference_ckpt_path=os.path.join(CK, "latentsync_unet.pt"),
                                  video_path=video, audio_path=audio, video_out_path=out, inference_steps=steps,
                                  guidance_scale=cfg, temp_dir=os.path.join(LS, "temp_ls"), seed=seed,
                                  enable_deepcache=deepcache)
        inf.main(cfgf, args)
    finally:
        os.chdir(cwd)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("audio"); ap.add_argument("out")
    ap.add_argument("--steps", type=int, default=20); ap.add_argument("--cfg", type=float, default=1.5)
    ap.add_argument("--seed", type=int, default=1247)
    a = ap.parse_args()
    lipsync(a.video, a.audio, a.out, a.steps, a.cfg, a.seed)
