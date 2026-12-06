"""Build C:\\AI\\mpt2-env: the same ComfyUI package set as C:\\AI\\comfy-env, but PyTorch built for CUDA 13.0.

Why: ComfyUI disables comfy-kitchen's CUDA backend (fused NVFP4 quantize + block-scaled FP4 GEMM kernels) on any
PyTorch below cu130 (comfy/quant_ops.py). The old env stays untouched, so intime/realdrama keep working.

    python MPT2/engine/setup_env.py download   # wheels only (safe while the GPU is busy: network + disk)
    python MPT2/engine/setup_env.py build      # venv + install + verify
"""
import os
import re
import subprocess
import sys

BASE_PY = os.environ.get("MPT_BASE_PY") or os.path.expandvars(
    r"%LOCALAPPDATA%\Programs\Python\Python312\python.exe")                       # 3.12.10, same as comfy-env
OLD = r"C:\AI\comfy-env\Scripts\python.exe"
ENV = r"C:\AI\mpt2-env"
PY = os.path.join(ENV, "Scripts", "python.exe")
WHEELS = r"C:\AI\wheels\cu130"
INDEX = "https://download.pytorch.org/whl/cu130"
TORCH = ["torch==2.11.0", "torchvision==0.26.0", "torchaudio==2.11.0"]
SKIP = re.compile(r"^(torch|torchvision|torchaudio|sageattention|nvidia-[a-z0-9-]+|triton|pip|setuptools|wheel)\b", re.I)


def sh(args, **kw):
    print(">", " ".join(args)[:300], flush=True)
    subprocess.run(args, check=True, **kw)


def download():
    os.makedirs(WHEELS, exist_ok=True)
    try:
        sh([OLD, "-m", "pip", "download", "--no-deps", "-d", WHEELS, "--index-url", INDEX, *TORCH])
    except subprocess.CalledProcessError:
        print("torch 2.11.0 not on the cu130 index; taking the newest cu130 build", flush=True)
        sh([OLD, "-m", "pip", "download", "--no-deps", "-d", WHEELS, "--index-url", INDEX, "torch", "torchvision", "torchaudio"])


def requirements():
    """comfy-env's exact versions minus the CUDA-specific packages."""
    frozen = subprocess.run([OLD, "-m", "pip", "freeze"], capture_output=True, text=True, check=True).stdout.splitlines()
    keep = [l for l in frozen if l.strip() and not l.startswith("#") and not SKIP.match(l) and not l.startswith("-e")]
    keep = [l for l in keep if "@ file:" not in l or os.path.exists(l.split("@ file:///")[-1].replace("/", "\\"))]
    path = os.path.join(WHEELS, "requirements-mpt2.txt")
    open(path, "w").write("\n".join(keep) + "\n")
    trit = [l for l in frozen if l.lower().startswith("triton")]
    return path, trit


def build():
    if not os.path.exists(PY):
        sh([BASE_PY, "-m", "venv", ENV])
    sh([PY, "-m", "pip", "install", "--upgrade", "pip"])
    have = [f for f in os.listdir(WHEELS) if f.startswith("torch-")] if os.path.isdir(WHEELS) else []
    if have:
        sh([PY, "-m", "pip", "install", "--find-links", WHEELS, "--index-url", INDEX,
            "--extra-index-url", "https://pypi.org/simple", "torch", "torchvision", "torchaudio"])
    else:
        sh([PY, "-m", "pip", "install", "--index-url", INDEX, "--extra-index-url", "https://pypi.org/simple", *TORCH])
    req, trit = requirements()
    # Hard pins: on 2026-12-01 an unpinned dependency pulled torch 2.15.0+cpu from PyPI over the cu130 build, and the
    # latest cu130 torchvision (0.29.1) needs torch>=2.14. torch 2.11 pairs with torchvision 0.26; torch wants setuptools<82.
    cons = os.path.join(WHEELS, "constraints-mpt2.txt")
    open(cons, "w").write("torch==2.11.0+cu130\ntorchvision==0.26.0+cu130\ntorchaudio==2.11.0+cu130\nsetuptools<82\n")
    sh([PY, "-m", "pip", "install", "-r", req, "-c", cons, "--extra-index-url", INDEX])
    if trit:
        try:
            sh([PY, "-m", "pip", "install", trit[0]])
        except subprocess.CalledProcessError:
            print("triton pin failed; continuing without (only the opt-in triton backend uses it)", flush=True)
    verify()


def verify():
    code = (
        "import torch, comfy_kitchen as ck;"
        "print('torch', torch.__version__, 'cuda', torch.version.cuda, 'gpu', torch.cuda.get_device_name(), torch.cuda.get_device_capability());"
        "b = ck.list_backends()['cuda']; print('ck cuda backend available', b['available'], b.get('unavailable_reason'));"
        "print('fp4 dtype', hasattr(torch, 'float4_e2m1fn_x2'))"
    )
    sh([PY, "-c", code])


if __name__ == "__main__":
    {"download": download, "build": build, "verify": verify}[sys.argv[1]]()
