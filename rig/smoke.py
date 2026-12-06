"""First real render on a new rig + timing data for the studio (compare GPUs on the same shot).

    .venv\\Scripts\\python.exe rig\\smoke.py                 # size picked from the tier (MPT_LTX_DIT)
    .venv\\Scripts\\python.exe rig\\smoke.py --size 704x1280 --seconds 5

Same recipe as MPT2 (stage-ordered: Z-Image still -> Gemma encode cached -> LTX stage 1 -> stage 2 with audio).
Writes rig/reports/<gpu>-smoke.json (timings, peak VRAM, RAM, env, model file: commit it, it is the data) and the
video to C:\\AI\\mpt2-raw\\smoke\\ (not committed). Never run it while another LTX job is rendering.
"""
import argparse
import json
import os
import subprocess
import sys
import threading
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "MPT2", "engine"))
import comfyctl  # noqa: E402
import ltx  # noqa: E402
from comfyctl import rc  # noqa: E402

OUT = r"C:\AI\mpt2-raw\smoke"
STILL = ("Photoreal vertical film still, a young Indian man in a mustard kurta sits at a roadside tea stall at dusk, "
         "holding a small glass of chai, warm bulb light, steam rising, shallow depth of field, 35 mm film look.")
CLIP = ("The young man in the mustard kurta, alone in the frame, lifts the glass of chai, smiles and says "
        "(warm, relaxed, speaking Hindi in a strong Indian accent): \"Bhai, aaj ki chai ekdum first class hai.\" "
        "Evening street ambience, a scooter passes far away, cups clink. Only he speaks. No music.")


def smi():
    q = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,memory.used,driver_version,compute_cap,temperature.gpu",
                        "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip().split(", ")
    return {"gpu": q[0], "vramMB": int(q[1]), "usedMB": int(q[2]), "driver": q[3], "cc": q[4], "tempC": int(q[5])}


class Peak(threading.Thread):
    """Samples VRAM use, GPU temperature and free RAM once a second."""
    def __init__(self):
        super().__init__(daemon=True)
        self.vram = self.temp = 0
        self.ram_free_min = 10 ** 9
        self.stop = False

    def run(self):
        import psutil
        while not self.stop:
            s = smi()
            self.vram, self.temp = max(self.vram, s["usedMB"]), max(self.temp, s["tempC"])
            self.ram_free_min = min(self.ram_free_min, psutil.virtual_memory().available // 2 ** 20)
            time.sleep(1)


def main():
    dit = os.environ.get("MPT_LTX_DIT") or ""
    tier = "gguf" if dit.endswith(".gguf") else ("int8" if "int8" in dit else "nvfp4")
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default={"nvfp4": "704x1280", "int8": "704x1280", "gguf": "576x1024"}[tier])
    ap.add_argument("--seconds", type=float, default=5)
    ap.add_argument("--env", default="cu130" if comfyctl.env_ok("cu130") else "cu128")
    a = ap.parse_args()
    w, h = (int(v) for v in a.size.lower().split("x"))
    os.makedirs(OUT, exist_ok=True)

    info = smi()
    rep = {"when": time.strftime("%Y-%m-%d %H:%M"), "gpu": info["gpu"], "vramGB": round(info["vramMB"] / 1024, 1),
           "cc": info["cc"], "driver": info["driver"], "tier": tier, "dit": rc.LTX_DIT, "env": a.env,
           "size": f"{w}x{h}", "seconds": a.seconds, "stages": {}}
    try:
        import psutil
        rep["ramGB"] = round(psutil.virtual_memory().total / 2 ** 30, 1)
    except ImportError:
        pass
    pk = Peak()
    pk.start()

    def stage(name, fn):
        t = time.time()
        print(f"[{name}] ...", flush=True)
        try:
            fn()
            rep["stages"][name] = round(time.time() - t, 1)
            print(f"[{name}] {rep['stages'][name]} s", flush=True)
        except Exception as e:
            rep["stages"][name] = f"FAILED after {time.time() - t:.0f} s: {str(e)[:400]}"
            print(f"[{name}] FAILED: {e}", flush=True)
            raise

    still = os.path.join(OUT, "still.png")
    key = ltx.shot_key(still, CLIP, a.seconds, 7, w, h, 24, 1.0, 10) if os.path.exists(still) else None
    try:
        stage("comfy_start", lambda: comfyctl.start(a.env))
        stage("still", lambda: rc.still(STILL, still, w=w, h=h, seed=7))
        rc.free()
        stage("encode", lambda: (rc.encode(CLIP), rc.encode(rc.LTX_NEG)))
        rc.free()
        key = ltx.shot_key(still, CLIP, a.seconds, 7, w, h, 24, 1.0, 10)
        stage("ltx_stage1", lambda: ltx.stage1(still, CLIP, key, seconds=a.seconds, seed=7, w=w, h=h, fps=24,
                                               img_strength=1.0, img_compression=10,
                                               preview_mp4=os.path.join(OUT, "preview.mp4")))
        stage("ltx_stage2", lambda: ltx.stage2(still, CLIP, key, os.path.join(OUT, f"smoke_{w}x{h}.mp4"),
                                               seconds=a.seconds, seed=7, w=w, h=h, fps=24, img_compression=10))
        rep["ok"] = True
    except Exception:
        rep["ok"] = False
    finally:
        pk.stop = True
        rep.update(peakVramMB=pk.vram, peakTempC=pk.temp, minFreeRamMB=pk.ram_free_min)
        slug = "".join(c if c.isalnum() else "-" for c in info["gpu"].replace("NVIDIA", "").replace("GeForce", "").strip()).lower()
        path = os.path.join(REPO, "rig", "reports", f"{slug}-smoke-{w}x{h}.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        json.dump(rep, open(path, "w"), indent=2)
        print(json.dumps(rep, indent=2))
        print(f"report: {path}\nvideo : {OUT}")


if __name__ == "__main__":
    main()
