"""Is the old actor hiding in a shot nobody picked?  python discfilm/tools/unpicked_scan.py <project>

Hero shots are picked from each shot's FIRST frame. A shot that opens on a doorway or a pillar and only then shows
the actor walking in is never picked, and every per-shot check (mask_scan, matte_scan, previews) only looks at picked
shots. That left the old actor in the delivered film twice (sh013 walking away, sh015 a small figure in a wide).

This lists every shot NOT in the project's `hero` list with the people YOLO finds in 5 frames across it, and writes
`unpicked.jpg` (one row per shot, boxes drawn). A shot with people in it is a question for the eyes, not an answer:
look at the sheet and either add a hero point or confirm it is someone else (the other actor, extras, a hand insert).
Runs on CPU, so it is safe during a render.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

RAW = Path(r"C:\AI\discfilm-raw")
name = sys.argv[1]
proj = json.loads((Path(__file__).resolve().parents[1] / "projects" / f"{name}.json").read_text(encoding="utf-8-sig"))
man = json.loads((RAW / name / "manifest.json").read_text())
picked = set(proj.get("hero", {})) - set(sys.argv[2].split(",") if len(sys.argv) > 2 else [])  # test: re-check shots
todo = [s for s in man["shots"] if s["id"] not in picked]

from ultralytics import YOLO  # noqa: E402

yolo = YOLO("yolo11x.pt")
cap = cv2.VideoCapture(str(RAW / name / "source.mp4"))
rows = []
for s in todo:
    f0, f1 = s["f0"], s["f1"]
    idx = np.linspace(f0, f1 - 1, 5).round().astype(int)
    cells, tallest, counts = [], 0.0, []
    for i in idx:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
        ok, fr = cap.read()
        if not ok:
            continue
        H = fr.shape[0]
        r = yolo.predict(fr, imgsz=1280, classes=[0], conf=0.35, device="cpu", verbose=False)[0]
        boxes = r.boxes.xyxy.cpu().numpy() if r.boxes is not None else np.zeros((0, 4))
        counts.append(len(boxes))
        for x0, y0, x1, y1 in boxes:
            tallest = max(tallest, (y1 - y0) / H)
            cv2.rectangle(fr, (int(x0), int(y0)), (int(x1), int(y1)), (0, 0, 255), 4)
        cells.append(cv2.resize(fr, (384, int(384 * H / fr.shape[1]))))
    row = np.hstack(cells)
    cv2.putText(row, s["id"], (8, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
    rows.append(row)
    sec = f0 / 24.0
    flag = "  <-- people in shot: is the hero one of them? look at unpicked.jpg" if max(counts or [0]) else ""
    print(f"{s['id']} {int(sec // 60)}:{sec % 60:05.2f} {f1 - f0:4d} f  people/frame {counts}  tallest {tallest:.0%}{flag}")

if rows:
    out = RAW / name / "unpicked.jpg"
    cv2.imwrite(str(out), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print("sheet:", out)
