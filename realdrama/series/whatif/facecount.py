"""Flag face-pass stills that gained people (Qwen-Edit sometimes paints strangers into the background).

C:\\AI\\comfy-env\\Scripts\\python.exe realdrama\\series\\whatif\\facecount.py o02 o03 ... [--fix]
Compares OpenCV face counts of the picked raw still vs its _f.png. --fix deletes the _f.png (= build.py unface) when the
face-pass version has more faces than the original.
"""
import glob
import json
import os
import sys

import cv2

RAW = r"D:\whatif-raw\rd"
casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")


def faces(p):
    g = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2GRAY)
    return len(casc.detectMultiScale(g, scaleFactor=1.08, minNeighbors=6, minSize=(40, 40)))


fix = "--fix" in sys.argv
for ep in [a for a in sys.argv[1:] if not a.startswith("--")]:
    d = os.path.join(RAW, f"whatif-{ep}", "stills")
    for f in sorted(glob.glob(os.path.join(d, "*_f.png"))):
        raw = f[:-6] + ".png"
        if not os.path.exists(raw):
            continue
        a, b = faces(raw), faces(f)
        if b > a:
            print(f"{ep} {os.path.basename(f)}: {a} -> {b} faces" + ("  UNFACED" if fix else ""))
            if fix:
                os.remove(f)
print("done")
