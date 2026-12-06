"""FLAYEL, EXPLAINED driver (forked from tbt.py; outputs out/flayel-<id>-<slug>.mp4).

.venv\\Scripts\\python.exe voxstyle\\series\\tbt\\tbt.py preview d01 [d02 ...]   contact sheet per episode -> eps/<ep>/preview.jpg
.venv\\Scripts\\python.exe voxstyle\\series\\tbt\\tbt.py build d01 [...]         picture + score + master + seamless loop
.venv\\Scripts\\python.exe voxstyle\\series\\tbt\\tbt.py build all

Outputs: eps/<ep>/final/<ep>.mp4 (master, -14 LUFS) and out/token-by-token-dayNN.mp4 (loop-ready post copy).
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
ENGINE = os.path.join(ROOT, "voxstyle", "engine")
PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)


def ep_dir(name):
    if len(name) <= 3:
        hits = glob.glob(os.path.join(HERE, "eps", name + "-*"))
        if not hits:
            raise SystemExit(f"no episode {name}")
        return hits[0]
    return os.path.join(HERE, "eps", name)


def all_eps():
    return sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "eps", "[epvw]*")))


def times(d):
    import kit
    C = kit.Clock(d)
    ts = []
    for k in C.ids:
        a = C.start(k) + C.lead[k]
        ts += [a + 0.45 * C.dur[k], C.voice_end(k) - 0.05]
    ts += [C.end_card + 1.0]
    return [round(t, 2) for t in ts], C


def run(args, log=None):
    t0 = time.time()
    r = subprocess.run(args, capture_output=True, text=True)
    if log:
        open(log, "a", encoding="utf-8").write(r.stdout + r.stderr)
    if r.returncode:
        raise RuntimeError(f"{os.path.basename(args[1])} failed:\n{(r.stdout + r.stderr)[-2500:]}")
    return time.time() - t0


def preview(name):
    d = ep_dir(name)
    ts, C = times(d)
    run([PY, os.path.join(ENGINE, "render.py"), d, "preview", ",".join(map(str, ts)), os.path.join(d, "preview.jpg")])
    print(f"{os.path.basename(d)}: {C.total:.1f}s  preview.jpg ({len(ts)} frames)", flush=True)


def ffmpeg():
    p = os.path.join(ROOT, ".venv", "Lib", "site-packages", "imageio_ffmpeg", "binaries", "ffmpeg-win-x86_64-v7.1.exe")
    return p if os.path.exists(p) else "ffmpeg"


def build(name, loop_only=False):
    d = ep_dir(name)
    ep = os.path.basename(d)
    log = os.path.join(d, "build.log")
    _, C = times(d)
    t_pic = t_aud = 0.0
    if not loop_only:
        t_pic = run([PY, os.path.join(ENGINE, "render.py"), d, "video", "6"], log)
        t_aud = run([PY, os.path.join(ENGINE, "score.py"), d], log)
        run([PY, os.path.join(ENGINE, "render.py"), d, "final", ep], log)
        for p in glob.glob(os.path.join(d, "clips", "*.mp4")):   # the parts + picture duplicate the master
            os.remove(p)                                          # (C: ran out of space on 2026-11-29)
    master = os.path.join(d, "final", ep + ".mp4")
    os.makedirs(OUT, exist_ok=True)
    post = os.path.join(OUT, f"flayel-{ep}.mp4")
    end = C.end_card + 1.35                     # end card has landed; dissolve back into the hook from here
    env = dict(os.environ, PATH=os.path.dirname(ffmpeg()) + os.pathsep + os.environ.get("PATH", ""))
    r = subprocess.run([PY, os.path.join(ROOT, "daily-posts", "seamless.py"), master, post, "--end", f"{end:.2f}"],
                       capture_output=True, text=True, env=env)
    open(log, "a", encoding="utf-8").write(r.stdout + r.stderr)
    if r.returncode:
        print(f"{ep}: seamless loop failed, copying master\n{(r.stdout + r.stderr)[-800:]}", flush=True)
        shutil.copy(master, post)
    print(f"{ep}: picture {t_pic / 60:.1f} min, audio {t_aud:.0f}s -> {post}", flush=True)


if __name__ == "__main__":
    mode, names = sys.argv[1], sys.argv[2:]
    if names == ["all"]:
        names = all_eps()
    for n in names:
        try:
            preview(n) if mode == "preview" else build(n, loop_only=(mode == "loop"))
        except Exception as e:  # noqa: BLE001
            print(f"{n}: FAILED {e}", flush=True)
