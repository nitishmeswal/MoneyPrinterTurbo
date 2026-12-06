"""MPT2 ComfyUI nodes (installed into C:\\AI\\ComfyUI\\custom_nodes\\mpt2_nodes by MPT2/engine/comfyctl.py).

1. MPT2SaveAV / MPT2LoadAV: store the LTX-2.5 stage-1 video + audio latents on the NVMe, so the stage-ordered
   scheduler can run stage 1 for every shot, QC the cheap previews, and run stage 2 only on approved shots.
   Tensors are saved exactly (same dtype, CPU copy), so split == single-graph output (checked by bench.py).

2. Kernel profiler hook, OFF unless ComfyUI is started with MPT2_PROFILE_DIR set. It wraps BaseModel.apply_model
   (one call == one DiT forward == one sampling step with cfg 1) and profiles the call numbers listed in
   MPT2_PROFILE_CALLS (default "3,10": a warm stage-1 step and a warm stage-2 step of the two-stage LTX recipe).
   Writes <dir>/call_<n>.json: wall time, GPU time per kernel category (FP4 GEMM, BF16 GEMM, attention, quantize,
   host->device copies split pageable/pinned...) and the top kernels by GPU time.
"""
import json
import os
import re
import time

import torch

CACHE = os.environ.get("MPT2_CACHE", r"C:\AI\mpt2-cache")
LAT_DIR = os.path.join(CACHE, "latents")


def _cpu(x):
    if torch.is_tensor(x):
        return x.detach().to("cpu")
    if isinstance(x, dict):
        return {k: _cpu(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return type(x)(_cpu(v) for v in x)
    return x


class MPT2SaveAV:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"video": ("LATENT",), "audio": ("LATENT",), "key": ("STRING", {"default": "x"})}}

    RETURN_TYPES = ()
    FUNCTION = "save"
    OUTPUT_NODE = True
    CATEGORY = "mpt2"

    def save(self, video, audio, key):
        os.makedirs(LAT_DIR, exist_ok=True)
        tmp = os.path.join(LAT_DIR, key + ".tmp")
        torch.save({"video": _cpu(video), "audio": _cpu(audio)}, tmp)
        os.replace(tmp, os.path.join(LAT_DIR, key + ".pt"))          # never leave a half-written latent behind
        return {}


class MPT2LoadAV:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"key": ("STRING", {"default": "x"})}}

    RETURN_TYPES = ("LATENT", "LATENT")
    RETURN_NAMES = ("video", "audio")
    FUNCTION = "load"
    CATEGORY = "mpt2"

    @classmethod
    def IS_CHANGED(cls, key):
        p = os.path.join(LAT_DIR, key + ".pt")
        return os.path.getmtime(p) if os.path.exists(p) else 0

    def load(self, key):
        d = torch.load(os.path.join(LAT_DIR, key + ".pt"), map_location="cpu", weights_only=False)
        return d["video"], d["audio"]


NODE_CLASS_MAPPINGS = {"MPT2SaveAV": MPT2SaveAV, "MPT2LoadAV": MPT2LoadAV}


# ---------------------------------------------------------------------------------------------- profiler hook
CATS = [  # first match wins; names are CUDA kernel names as the profiler reports them
    ("h2d_pageable", re.compile(r"Memcpy HtoD \(Pageable", re.I)),
    ("h2d_pinned", re.compile(r"Memcpy HtoD", re.I)),
    ("d2h", re.compile(r"Memcpy DtoH", re.I)),
    ("d2d_memset", re.compile(r"Memcpy DtoD|Memset", re.I)),
    ("gemm_fp4", re.compile(r"nvfp4|mxf4|f4f4|e2m1|fp4|block_?scal", re.I)),
    ("gemm_fp8", re.compile(r"(gemm|xmma|cutlass|matmul).*(e4m3|e5m2|fp8|f8f8)|(e4m3|fp8).*(gemm|xmma|cutlass)", re.I)),
    ("attention", re.compile(r"sage|attn|attention|fmha|flash|qk_int|softmax", re.I)),
    ("gemm_16bit", re.compile(r"gemm|xmma|cutlass|cublas|s16816|tensorop|hmma|matmul|nvjet", re.I)),
    ("quant_dequant", re.compile(r"quant|dequant|lut|embedding|index_select|gather|scale", re.I)),
    ("norm_rope_act", re.compile(r"norm|rope|gelu|silu|swiglu|tanh|sigmoid|layer", re.I)),
    ("elementwise", re.compile(r"elementwise|vectorized|unrolled|reduce|copy|cat|fill|where|add|mul", re.I)),
]


def _category(name):
    for cat, rx in CATS:
        if rx.search(name):
            return cat
    return "other"


def _install_profiler():
    out_dir = os.environ.get("MPT2_PROFILE_DIR")
    if not out_dir:
        return
    calls = {int(x) for x in os.environ.get("MPT2_PROFILE_CALLS", "3,10").split(",") if x.strip()}
    import comfy.model_base as mb
    from torch.profiler import ProfilerActivity, profile
    from torch.autograd import DeviceType

    orig = mb.BaseModel.apply_model
    state = {"n": 0}

    def apply_model(self, *args, **kwargs):
        state["n"] += 1
        n = state["n"]
        if n not in calls:
            return orig(self, *args, **kwargs)
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as prof:
            out = orig(self, *args, **kwargs)
            torch.cuda.synchronize()
        wall = time.perf_counter() - t0
        kernels, cats = {}, {}
        for e in prof.key_averages():
            if e.device_type != DeviceType.CUDA:
                continue
            us = getattr(e, "self_device_time_total", None)
            if us is None:
                us = getattr(e, "self_cuda_time_total", 0)
            if us <= 0:
                continue
            k = kernels.setdefault(e.key, {"us": 0.0, "count": 0, "cat": _category(e.key)})
            k["us"] += us
            k["count"] += e.count
        for name, k in kernels.items():
            c = cats.setdefault(k["cat"], {"s": 0.0, "kernels": 0})
            c["s"] += k["us"] / 1e6
            c["kernels"] += k["count"]
        gpu_s = sum(c["s"] for c in cats.values())
        x = args[0] if args else kwargs.get("x")
        shape = list(x.shape) if torch.is_tensor(x) else str(type(x).__name__)
        rep = {
            "call": n, "wall_s": round(wall, 3), "gpu_busy_s": round(gpu_s, 3),
            "gpu_busy_share": round(gpu_s / wall, 3) if wall else None,
            "x_shape": shape,
            "torch": torch.__version__, "cuda": torch.version.cuda,
            "device": torch.cuda.get_device_name(), "cc": list(torch.cuda.get_device_capability()),
            "categories": {k: {"s": round(v["s"], 3), "share_of_gpu": round(v["s"] / gpu_s, 3) if gpu_s else 0,
                               "kernels": v["kernels"]} for k, v in sorted(cats.items(), key=lambda kv: -kv[1]["s"])},
            "top_kernels": [{"name": name[:220], "cat": k["cat"], "s": round(k["us"] / 1e6, 4), "count": k["count"]}
                            for name, k in sorted(kernels.items(), key=lambda kv: -kv[1]["us"])[:45]],
        }
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, f"call_{n}.json"), "w") as f:
            json.dump(rep, f, indent=1)
        return out

    mb.BaseModel.apply_model = apply_model
    print(f"[mpt2] kernel profiler armed: calls {sorted(calls)} -> {out_dir}")


try:
    _install_profiler()
except Exception as e:  # never break ComfyUI startup because of the profiler
    print(f"[mpt2] profiler hook not installed: {e}")
