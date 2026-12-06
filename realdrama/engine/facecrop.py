"""Face-only reference portraits for the Qwen-Image-Edit face pass.

Run with the ComfyUI venv (it has OpenCV):  C:\\AI\\comfy-env\\Scripts\\python.exe realdrama\\engine\\facecrop.py <out_dir> NAME=path[@left|@right] ...

Why: full-scene references leak into the edit (ep02 first pass, 2026-11-22): the diner, a second person, glowing eyes and
gold goggles from the reference frame were copied into the target shot. A tight head crop with the surroundings faded
to flat grey leaves the model nothing but the face to take.
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
for arg in sys.argv[2:]:
    name, spec = arg.split("=", 1)
    spec, _, manual = spec.partition("#")             # NAME=path#x0,y0,x1,y1 = hand-picked head box (sunglasses, profiles)
    path, _, side = spec.partition("@")
    im = Image.open(path).convert("RGB")
    if manual:
        box = tuple(int(v) for v in manual.split(","))
        w = h = box[2] - box[0]
        x, y = box[0], box[1]
    else:
        g = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY)
        faces = casc.detectMultiScale(g, scaleFactor=1.08, minNeighbors=6, minSize=(60, 60))
        if len(faces) == 0:
            print(f"{name}: NO FACE in {path} (give a #x0,y0,x1,y1 box)")
            continue
        faces = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)[:3]
        if side == "left":
            f = min(faces, key=lambda f: f[0])
        elif side == "right":
            f = max(faces, key=lambda f: f[0])
        else:
            f = faces[0]
        x, y, w, h = map(int, f)
        cx, cy = x + w / 2, y + h * 0.42
        half = int(max(w, h) * 1.05)                  # head + hair + a bit of neck
        box = (int(cx - half), int(cy - half * 1.05), int(cx + half), int(cy + half * 0.95))
    crop = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), (128, 128, 128))
    crop.paste(im.crop(box), (0, 0))
    crop = crop.resize((768, 768), Image.LANCZOS)
    yy, xx = np.mgrid[0:768, 0:768]
    d = np.sqrt(((xx - 384) / 330.0) ** 2 + ((yy - 400) / 380.0) ** 2)
    a = np.clip((1.15 - d) / 0.25, 0, 1)[..., None]   # soft oval, flat grey outside
    arr = np.asarray(crop).astype(np.float32) * a + 128 * (1 - a)
    Image.fromarray(arr.astype(np.uint8)).save(os.path.join(out, name + ".png"))
    print(f"{name}: face {w}x{h} at {x},{y} -> {name}.png")
