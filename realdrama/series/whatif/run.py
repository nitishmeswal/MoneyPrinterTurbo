"""DEXTER: WHAT IF? batch driver (each stage runs build.py in its own process so RAM is released between stages).

.venv\\Scripts\\python.exe realdrama\\series\\whatif\\run.py cast                 cast portraits (face references) + sheet
.venv\\Scripts\\python.exe realdrama\\series\\whatif\\run.py refs                 face-only crops of the picked cast portraits
.venv\\Scripts\\python.exe realdrama\\series\\whatif\\run.py stills o01 o02 ...   2 candidates per shot + contact sheet
.venv\\Scripts\\python.exe realdrama\\series\\whatif\\run.py make o01 ...         faces -> clips -> check -> reclip bad once -> cut -> post
ids: o01..o10 b01..b10 a01..a10, or a world letter (o / b / a), or all
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
BUILD = os.path.join(ROOT, "realdrama", "engine", "build.py")
RAW = r"D:\whatif-raw\rd"          # matches common.RAW_ROOT
REFS = os.path.join(RAW, "whatif-refs")
POST = os.path.join(ROOT, "realdrama", "out", "whatif")
LOG = os.path.join(HERE, "run.log")
SLUG = ["the-code", "ice-truck-killer", "bay-harbor-butcher", "surprise", "the-friend", "hello-dexter-morgan",
        "hungry-man", "oh-my-god", "the-poisoner", "the-lumberjack"]


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    open(LOG, "a", encoding="utf-8").write(line + "\n")


def b(ep, *args):
    t0 = time.time()
    r = subprocess.run([PY, BUILD, f"whatif.{ep}", *args], capture_output=True, text=True, cwd=ROOT)
    tail = (r.stdout + r.stderr)[-1500:]
    open(os.path.join(HERE, "build.log"), "a", encoding="utf-8").write(f"\n==== {ep} {' '.join(args)}\n{r.stdout}{r.stderr}")
    if r.returncode:
        raise RuntimeError(f"{ep} {args[0]} failed:\n{tail}")
    return time.time() - t0, r.stdout


def ids(args):
    out = []
    for a in args:
        if a == "all":
            out += [f"{w}{n:02d}" for w in "oba" for n in range(1, 11)]
        elif len(a) == 1:
            out += [f"{a}{n:02d}" for n in range(1, 11)]
        else:
            out.append(a)
    return out


def cast():
    dt, _ = b("cast", "stills")
    log(f"cast stills {dt:.0f}s -> {RAW}\\whatif-cast\\contact.jpg")


def refs():
    import importlib
    sys.path.insert(0, os.path.join(ROOT, "realdrama", "series"))
    C = importlib.import_module("whatif.common")
    st = json.load(open(os.path.join(RAW, "whatif-cast", "state.json"))) if os.path.exists(
        os.path.join(RAW, "whatif-cast", "state.json")) else {"pick": {}}
    args = []
    for i, t in enumerate(C._CAST_IDS):
        sid = f"c{i + 1:03d}"
        args.append(f"{t}={os.path.join(RAW, 'whatif-cast', 'stills', f'{sid}_{st['pick'].get(sid, 'a')}.png')}")
    r = subprocess.run([r"C:\AI\comfy-env\Scripts\python.exe", os.path.join(ROOT, "realdrama", "engine", "facecrop.py"), REFS,
                        *args], capture_output=True, text=True)
    log(r.stdout + r.stderr)


def stills(eps):
    for ep in eps:
        dt, _ = b(ep, "stills")
        log(f"{ep} stills {dt:.0f}s")


def make(eps):
    for ep in eps:
        try:
            raw = os.path.join(RAW, f"whatif-{ep}")
            os.makedirs(os.path.join(raw, "refs"), exist_ok=True)
            for f in glob.glob(os.path.join(REFS, "*.png")):
                shutil.copy(f, os.path.join(raw, "refs"))
            if not glob.glob(os.path.join(raw, "stills", "*_a.png")):
                b(ep, "stills")
            if not os.path.exists(os.path.join(raw, "faces.done")):       # reviewed face passes are never redone
                dt, _ = b(ep, "faces")
                open(os.path.join(raw, "faces.done"), "w").close()
                log(f"{ep} faces {dt:.0f}s")
            dt, _ = b(ep, "clips")
            log(f"{ep} clips {dt / 60:.1f} min")
            b(ep, "check")
            chk = json.load(open(os.path.join(raw, "check.json")))
            bad = sorted(k for k, v in chk.items() if v["score"] < 0.6)
            if bad:
                log(f"{ep} reclip {' '.join(bad)} " + " | ".join(f"{k}: heard {chk[k]['heard'][:50]!r}" for k in bad))
                b(ep, "reclip", *bad)
                b(ep, "check")
            dt, out = b(ep, "cut")
            src = os.path.join(ROOT, "realdrama", "out", f"whatif-{ep}.mp4")
            os.makedirs(POST, exist_ok=True)
            dst = os.path.join(POST, f"whatif-{ep}-{SLUG[int(ep[1:]) - 1]}.mp4")
            shutil.copy(src, dst)
            log(f"{ep} DONE -> {dst}")
        except Exception as e:  # noqa: BLE001
            log(f"{ep} FAILED {e}")


def faces(eps):
    for ep in eps:
        raw = os.path.join(RAW, f"whatif-{ep}")
        if os.path.exists(os.path.join(raw, "faces.done")):
            continue
        os.makedirs(os.path.join(raw, "refs"), exist_ok=True)
        for f in glob.glob(os.path.join(REFS, "*.png")):
            shutil.copy(f, os.path.join(raw, "refs"))
        try:
            dt, _ = b(ep, "faces")
            open(os.path.join(raw, "faces.done"), "w").close()
            log(f"{ep} faces {dt:.0f}s")
        except Exception as e:  # noqa: BLE001
            log(f"{ep} faces FAILED {e}")


if __name__ == "__main__":
    mode, rest = sys.argv[1], ids(sys.argv[2:])
    {"cast": lambda _: cast(), "refs": lambda _: refs(), "stills": stills, "make": make, "faces": faces}[mode](rest)
