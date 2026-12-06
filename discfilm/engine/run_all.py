"""Run the whole discfilm loop for a project, resumably: prep -> plate -> gen -> matte -> pack.

    python discfilm/engine/run_all.py <project>

Every stage skips work already on disk, so after a crash or reboot just run it again.
ComfyUI should already be running with --reserve-vram 1.0 (see CLAUDE.md); GPU temps are logged to
C:\\AI\\discfilm-raw\\gpu_log.csv by a separate nvidia-smi logger.
"""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
PY = r"C:\AI\comfy-env\Scripts\python.exe"
name = sys.argv[1]


def free_comfy():
    import json
    import urllib.request
    try:
        req = urllib.request.Request("http://127.0.0.1:8188/free", data=json.dumps({"unload_models": True, "free_memory": True}).encode(),
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=30).read()
    except Exception:
        pass


for stage in ("prep", "plate", "gen", "matte", "pack"):
    if stage != "gen":
        free_comfy()                       # the other stages need the card that ComfyUI may still be holding
    args = [PY, "-u", str(HERE / f"{stage}.py"), name] + (["--compare"] if stage == "pack" else [])
    t0 = time.time()
    print(f"=== {stage} ===", flush=True)
    r = subprocess.run(args, cwd=HERE)
    print(f"=== {stage} exit {r.returncode} in {time.time() - t0:.0f}s ===", flush=True)
    if r.returncode != 0:
        sys.exit(r.returncode)
