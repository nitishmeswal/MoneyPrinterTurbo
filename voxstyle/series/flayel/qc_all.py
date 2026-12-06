"""QC every built FLAYEL, EXPLAINED reel -> out/QC.md

.venv\\Scripts\\python.exe voxstyle\\series\\flayel\\qc_all.py [e01 p02 ...]

Per reel:
- video-qc measurements (vqc.py, --cuts-ok). PERIODIC every 4 / 6 frames is the intended grain cycle / 10 fps paper
  boil (lessons.md), so it is ignored.
- Whisper on the final mix vs the script (engine/qc.py).
- capcheck: in every beat the last caption must start in the 2nd half of the beat's voice (else captions ran ahead).
- deadair: every beat must show its first content layer within 0.8 s of the beat start.
- sting: exactly one shiny-bird sting.
"""
import glob
import importlib.util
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
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "voxstyle", "engine"))


def structure(ep_dir):
    """capcheck + deadair + sting count from the film's own timeline."""
    spec = importlib.util.spec_from_file_location("film_" + os.path.basename(ep_dir)[:3], os.path.join(ep_dir, "film.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    import kit
    R_holder = {}
    orig = kit.Reel.__init__

    def grab(self, *a, **k):
        orig(self, *a, **k)
        R_holder["R"] = self
    kit.Reel.__init__ = grab
    f = m.build()
    kit.Reel.__init__ = orig
    R = R_holder["R"]
    C = R.C
    issues = []
    caps = [l for l in f.layers if l.z == 90]
    for k in C.ids:
        a, b = C.T[k] + C.lead[k], C.voice_end(k)
        chunks = [l.t0 for l in caps if a - 0.05 <= l.t0 < b + 0.1 and l.enter == "drop"]   # one per caption chunk
        # measured against the SPOKEN words, not the mp3 length (edge-tts files end in ~0.6 s of silence)
        wa, wb = a + C.words[k][0]["t0"], a + C.words[k][-1]["t0"]
        if len(chunks) > 1 and max(chunks) < wa + (wb - wa) * 0.5 and (wb - wa) > 0.8:
            issues.append(f"capcheck beat {k}")
        content = [l.t0 for l in f.layers if l.parent is None and l.z < 70 and C.start(k) - 0.01 <= l.t0 < C.end(k)
                   and (l.t_kill is None or l.t_kill > C.start(k))]
        if not content or min(content) > C.start(k) + 0.8:
            stung = any(abs(l.t0 - C.start(k)) < 0.3 for l in f.layers if l.z == 71)
            if not stung:
                issues.append(f"deadair beat {k}")
    n_sting = sum(1 for l in f.layers if l.z == 71)
    if n_sting != 1:
        issues.append(f"{n_sting} stings")
    return issues


def one(ep_dir):
    ep = os.path.basename(ep_dir)
    video = os.path.join(OUT, f"flayel-{ep}.mp4")
    if not os.path.exists(video):
        return None
    subprocess.run(VQC + [video, "--cuts-ok"], capture_output=True, text=True)
    j = json.load(open(video[:-4] + "_qc" + os.sep + "qc.json"))
    flags = sorted({f for s in j.get("shots", []) for f in s.get("flags", [])
                    if not (f.startswith("PERIODIC every 4") or f.startswith("PERIODIC every 6"))})
    audio = j.get("audio", {})
    r = subprocess.run([PY, os.path.join(ROOT, "voxstyle", "engine", "qc.py"), ep_dir, video], capture_output=True,
                       text=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    m = re.search(r"word match ([0-9.]+)", r.stdout)
    misses = [x.strip() for x in r.stdout.splitlines() if x.strip().startswith(("replace", "delete", "insert"))]
    return {"ep": ep, "len": (j.get("frames") or 0) / (j.get("fps") or 30), "flags": flags,
            "mean_db": audio.get("mean_volume_db"), "max_db": audio.get("max_volume_db"),
            "audio_flags": audio.get("flags", []), "match": float(m.group(1)) if m else None, "misses": misses[:4],
            "structure": structure(ep_dir)}


def main():
    names = sys.argv[1:] or [os.path.basename(p)[:3] for p in sorted(glob.glob(os.path.join(HERE, "eps", "[epvw]*")))]
    path = os.path.join(OUT, "qc_rows.json")
    rows = json.load(open(path)) if os.path.exists(path) else {}
    for n in names:
        d = glob.glob(os.path.join(HERE, "eps", n + "-*"))[0]
        r = one(d)
        if r:
            rows[r["ep"]] = r
            print(f"{r['ep']}: match {r['match']}  flags {r['flags'] or 'none'}  structure {r['structure'] or 'ok'}  "
                  f"{r['mean_db']} dB", flush=True)
    json.dump(rows, open(path, "w"), indent=1)
    lines = ["# FLAYEL, EXPLAINED QC", "", "| reel | length | video flags | structure (captions / dead air / sting) | "
             "loudness mean / peak | narration match | misheard |", "|---|---|---|---|---|---|---|"]
    for k in sorted(rows):
        r = rows[k]
        vf = ", ".join(r["flags"]) or "none"
        vf += "".join(f"; AUDIO {a}" for a in r.get("audio_flags") or [])
        lines.append(f"| {k} | {r['len']:.1f} s | {vf} | {', '.join(r['structure']) or 'ok'} | {r['mean_db']} / "
                     f"{r['max_db']} dB | {r['match']} | {'; '.join(r['misses']) or '-'} |")
    open(os.path.join(OUT, "QC.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
