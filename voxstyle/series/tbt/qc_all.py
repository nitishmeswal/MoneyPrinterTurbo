"""QC every built TOKEN BY TOKEN reel: video-qc measurements (vqc.py) + Whisper-vs-script (engine/qc.py).

.venv\\Scripts\\python.exe voxstyle\\series\\tbt\\qc_all.py [d01 d02 ...]     -> out/QC.md (one row per day)
"""
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(HERE, "out")
VQC = [r"C:\AI\comfy-env\Scripts\python.exe", os.path.join(ROOT, ".claude", "skills", "video-qc", "scripts", "vqc.py")]
PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")


def one(ep_dir):
    day = int(os.path.basename(ep_dir)[1:3])
    video = os.path.join(OUT, f"token-by-token-day{day:02d}.mp4")
    if not os.path.exists(video):
        return None
    subprocess.run(VQC + [video, "--cuts-ok"], capture_output=True, text=True)
    qd = video[:-4] + "_qc"
    j = json.load(open(os.path.join(qd, "qc.json")))
    flags = sorted({f for s in j.get("shots", []) for f in s.get("flags", []) if not f.startswith("PERIODIC every 4")})
    audio = j.get("audio", {})
    r = subprocess.run([PY, os.path.join(ROOT, "voxstyle", "engine", "qc.py"), ep_dir, video], capture_output=True,
                       text=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    m = re.search(r"word match ([0-9.]+)", r.stdout)
    misses = [x.strip() for x in r.stdout.splitlines() if x.strip().startswith("replace") or x.strip().startswith("delete")]
    return {"day": day, "frames": j.get("frames"), "fps": j.get("fps"), "flags": flags,
            "mean_db": audio.get("mean_volume_db"), "max_db": audio.get("max_volume_db"),
            "audio_flags": audio.get("flags", []), "match": float(m.group(1)) if m else None, "misses": misses[:4]}


def main():
    names = sys.argv[1:] or [os.path.basename(p)[:3] for p in sorted(glob.glob(os.path.join(HERE, "eps", "d*")))]
    path = os.path.join(OUT, "qc_rows.json")
    rows = json.load(open(path)) if os.path.exists(path) else {}
    for n in names:
        d = glob.glob(os.path.join(HERE, "eps", n + "-*"))[0]
        r = one(d)
        if r:
            rows[str(r["day"])] = r
            print(f"day {r['day']:02d}: match {r['match']}  flags {r['flags'] or 'none'}  {r['mean_db']} dB", flush=True)
    json.dump(rows, open(path, "w"), indent=1)
    lines = ["# TOKEN BY TOKEN QC", "", "| day | length | video flags | loudness (mean / peak) | narration match | misheard |",
             "|---|---|---|---|---|---|"]
    for k in sorted(rows, key=int):
        r = rows[k]
        ln = f"{r['frames'] / r['fps']:.1f} s" if r.get("frames") and r.get("fps") else "?"
        vf = ", ".join(f for f in r["flags"] if not f.startswith("PERIODIC every 6")) or "none"   # 10 fps paper boil
        vf += "".join(f"; AUDIO {a}" for a in r.get("audio_flags") or [])
        lines.append(f"| {int(k):02d} | {ln} | {vf} | {r['mean_db']} / {r['max_db']} dB | "
                     f"{r['match']} | {'; '.join(r['misses']) or '-'} |")
    open(os.path.join(OUT, "QC.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
