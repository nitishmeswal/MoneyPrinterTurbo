"""Lip-sync score with SyncNet (the standard metric), via LatentSync's eval code in C:\\AI\\LatentSync (Apache-2.0).

  C:\\AI\\selfcast-env\\Scripts\\python.exe syncscore.py clip.mp4 [more.mp4 ...]

Prints SyncNet confidence and AV offset per clip. Rough guide: real footage ~7-9, good lip-sync models ~7+,
< 4 = lips are not following the voice. Offset = frames (25 fps) the picture is ahead (+) / behind (-) the sound.

Windows fix: LatentSync's detector writes face crops with cv2.VideoWriter('mp4v'), which this OpenCV build cannot encode
(0-byte files). FrameWriter below stands in for cv2.VideoWriter: it saves JPGs and encodes them with ffmpeg on release.
"""
from __future__ import annotations

import glob
import os
import shutil
import subprocess
import sys
import tempfile

import cv2

LS = r"C:\AI\LatentSync"
# The `ffmpeg` first on this PC's PATH (Python312\Scripts\ffmpeg.exe) is ancient: its aac encoder is "experimental"
# and the crop mux fails. Put imageio-ffmpeg's modern build first, under the name their shell commands use.
BIN = r"C:\AI\selfcast-models\bin"
if not os.path.exists(os.path.join(BIN, "ffmpeg.exe")):
    import imageio_ffmpeg
    os.makedirs(BIN, exist_ok=True)
    shutil.copyfile(imageio_ffmpeg.get_ffmpeg_exe(), os.path.join(BIN, "ffmpeg.exe"))
os.environ["PATH"] = BIN + os.pathsep + os.environ["PATH"]


class FrameWriter:
    def __init__(self, path, _fourcc, fps, _size):
        self.path, self.fps, self.n = path, fps, 0
        self.dir = tempfile.mkdtemp(prefix="sc_crop_")

    def isOpened(self):
        return True

    def write(self, img):
        self.n += 1
        cv2.imwrite(os.path.join(self.dir, f"{self.n:06d}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 95])

    def release(self):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(self.fps), "-i",
                        os.path.join(self.dir, "%06d.jpg"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "12", self.path],
                       check=True)
        shutil.rmtree(self.dir, ignore_errors=True)


def score(paths):
    cwd = os.getcwd()
    os.chdir(LS)                      # their code uses relative checkpoint/temp paths
    sys.path.insert(0, LS)
    cv2.VideoWriter = FrameWriter
    import torch
    from eval.syncnet import SyncNetEval
    from eval.syncnet_detect import SyncNetDetector
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    net = SyncNetEval(device=dev)
    net.loadParameters("checkpoints/auxiliary/syncnet_v2.model")
    det = SyncNetDetector(device=dev, detect_results_dir="detect_results")
    out = {}
    try:
        for p in paths:
            p = os.path.abspath(os.path.join(cwd, p))
            det(video_path=p, min_track=25)
            crops = sorted(glob.glob(os.path.join("detect_results", "crop", "*.mp4")))
            if not crops:
                out[p] = {"error": "no face track"}
                continue
            offs, confs = [], []
            for c in crops:
                off, _, conf = net.evaluate(video_path=c, temp_dir="temp")
                offs.append(off)
                confs.append(conf)
            out[p] = {"conf": round(float(sum(confs) / len(confs)), 2), "offset": int(round(sum(offs) / len(offs)))}
            print(f"{os.path.basename(p)}: SyncNet confidence {out[p]['conf']}, offset {out[p]['offset']}", flush=True)
    finally:
        os.chdir(cwd)
    return out


if __name__ == "__main__":
    score(sys.argv[1:])
