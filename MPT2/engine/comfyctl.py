"""Start/stop the shared headless ComfyUI (C:\\AI\\ComfyUI) under a chosen Python env, with MPT2 nodes installed.

Envs share the same ComfyUI code and models; only PyTorch/CUDA differs:
  cu128 = C:\\AI\\comfy-env  (today's env: torch 2.11 cu128, SageAttention 2.2; comfy-kitchen CUDA backend DISABLED,
                             ComfyUI log: "You need pytorch with cu130 or higher to use optimized CUDA operations")
  cu130 = C:\\AI\\mpt2-env   (built by setup_env.py: torch cu130 -> comfy-kitchen CUDA backend = fused NVFP4 kernels)
"""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # ...\MPT2
REPO = os.path.dirname(ROOT)
sys.path.insert(0, REPO)
from realdrama.engine import comfy as rc                                     # noqa: E402  (run/_outputs/still/encode/free)

COMFY = rc.COMFY
HOST = rc.HOST
LOG = r"C:\AI\comfy.log"
STATE = r"C:\AI\mpt2-cache\comfy_env.json"
ENVS = {
    "cu128": {"py": r"C:\AI\comfy-env\Scripts\python.exe", "sage": True},
    "cu130": {"py": r"C:\AI\mpt2-env\Scripts\python.exe", "sage": None},    # None = use sage only if importable
}
NODE_SRC = os.path.join(ROOT, "comfy_nodes", "mpt2_nodes")
NODE_DST = os.path.join(COMFY, "custom_nodes", "mpt2_nodes")


def install_nodes():
    """Copy MPT2's node pack into ComfyUI (takes effect on the next ComfyUI start)."""
    if os.path.exists(NODE_DST):
        shutil.rmtree(NODE_DST)
    shutil.copytree(NODE_SRC, NODE_DST, ignore=shutil.ignore_patterns("__pycache__"))


def _has_module(py, mod):
    r = subprocess.run([py, "-c", f"import importlib.util as u,sys;sys.exit(0 if u.find_spec('{mod}') else 1)"],
                       capture_output=True)
    return r.returncode == 0


def env_ok(env):
    return os.path.exists(ENVS[env]["py"])


def busy_jobs():
    """Other GPU pipelines that must never be disturbed (lesson 2026-11-30: a side test killed a Dexter clip)."""
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | ForEach-Object { $_.CommandLine }"],
                         capture_output=True, text=True).stdout
    me = str(os.getpid())
    pats = ["realdrama\\engine\\build.py", "realdrama\\series\\", "run.py make", "run.py all", "discfilm", "selfcast"]
    return [l.strip()[:160] for l in out.splitlines() if any(p in l for p in pats) and me not in l]


def queue_busy():
    try:
        q = json.loads(urllib.request.urlopen(f"http://{HOST}/queue", timeout=5).read())
        return bool(q.get("queue_running") or q.get("queue_pending"))
    except Exception:
        return False


def current():
    try:
        return json.load(open(STATE))
    except Exception:
        return {}


def stop():
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { $_.CommandLine -match "
                    "'main.py --listen 127.0.0.1 --port 8188' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"],
                   capture_output=True)
    for _ in range(30):
        if not rc.alive():
            break
        time.sleep(1)
    time.sleep(3)


def start(env="cu128", profile_dir=None, profile_calls="3,10", force_restart=False):
    """Make sure ComfyUI runs under `env` (restarting it if it runs under another env or with other profiling)."""
    want = {"env": env, "profile_dir": profile_dir, "profile_calls": profile_calls if profile_dir else None}
    if rc.alive() and current() == want and not force_restart:
        return
    if busy_jobs() or queue_busy():
        raise RuntimeError("another GPU job is running; MPT2 will not restart ComfyUI under it: " + "; ".join(busy_jobs()))
    if not env_ok(env):
        raise RuntimeError(f"env {env} missing: {ENVS[env]['py']} (run MPT2/engine/setup_env.py)")
    stop()
    install_nodes()
    py = ENVS[env]["py"]
    sage = ENVS[env]["sage"]
    if sage is None:
        sage = _has_module(py, "sageattention")
    args = [py, "main.py", "--listen", "127.0.0.1", "--port", "8188", "--disable-auto-launch", "--preview-method", "none"]
    if sage:
        args.append("--use-sage-attention")
    envv = dict(os.environ)
    envv.pop("MPT2_PROFILE_DIR", None)
    if profile_dir:
        envv["MPT2_PROFILE_DIR"] = profile_dir
        envv["MPT2_PROFILE_CALLS"] = profile_calls
    log = open(LOG, "ab")
    log.write(f"\n===== MPT2 start env={env} sage={sage} profile={profile_dir} {time.ctime()} =====\n".encode())
    log.flush()
    subprocess.Popen(args, cwd=COMFY, stdout=log, stderr=subprocess.STDOUT, env=envv,
                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    for _ in range(300):
        if rc.alive():
            os.makedirs(os.path.dirname(STATE), exist_ok=True)
            json.dump(want, open(STATE, "w"))
            return
        time.sleep(1)
    raise RuntimeError(f"ComfyUI ({env}) did not start; see {LOG}")


def system_stats():
    return json.loads(urllib.request.urlopen(f"http://{HOST}/system_stats", timeout=10).read())
