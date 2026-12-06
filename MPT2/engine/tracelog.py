"""Retrace layer: every stage of every run leaves one JSON line with what went in and what the machine did.

    with Tracer(log_path) as tr:
        with tr.stage("stage1", shot="s004", key=k, env="cu130"):
            ...

Each stage line holds wall time, GPU power/clock/temp/VRAM peaks, PCIe host->GPU traffic, RAM headroom and pagefile
growth (the measured 2026-12-01 bottleneck: ComfyUI held 24 GB private with 2.7 GB resident = DiT paged to disk).
NVML is read-only, so sampling is safe while another job owns the GPU.
"""
import json
import os
import threading
import time
from contextlib import contextmanager

try:
    import psutil
except ImportError:  # the repo .venv has it; keep the module importable anywhere
    psutil = None
try:
    import pynvml as N
except ImportError:
    N = None


class _Sampler(threading.Thread):
    def __init__(self, hz=5):
        super().__init__(daemon=True)
        self.dt, self.rows, self._halt = 1.0 / hz, [], threading.Event()   # not _stop: Thread uses that name
        self.h = None
        if N:
            try:
                N.nvmlInit()
                self.h = N.nvmlDeviceGetHandleByIndex(0)
            except Exception:
                self.h = None

    def run(self):
        while not self._halt.is_set():
            r = {"t": time.time()}
            if self.h:
                try:
                    r.update(
                        util=N.nvmlDeviceGetUtilizationRates(self.h).gpu,
                        power_w=N.nvmlDeviceGetPowerUsage(self.h) / 1000,
                        sm_mhz=N.nvmlDeviceGetClockInfo(self.h, N.NVML_CLOCK_SM),
                        temp=N.nvmlDeviceGetTemperature(self.h, N.NVML_TEMPERATURE_GPU),
                        vram_mb=N.nvmlDeviceGetMemoryInfo(self.h).used // 2**20,
                        pcie_rx_mbs=N.nvmlDeviceGetPcieThroughput(self.h, N.NVML_PCIE_UTIL_RX_BYTES) / 1024,
                    )
                except Exception:
                    pass
            if psutil:
                vm, sw = psutil.virtual_memory(), psutil.swap_memory()
                r.update(ram_avail_gb=vm.available / 2**30, swap_gb=sw.used / 2**30)
            self.rows.append(r)
            self._halt.wait(self.dt)

    def stop(self):
        self._halt.set()
        self.join(timeout=2)


def _summ(rows):
    if not rows:
        return {}
    def col(k):
        return [r[k] for r in rows if k in r]
    out = {}
    for k, agg in (("util", "mean"), ("power_w", "mean"), ("sm_mhz", "mean"), ("temp", "max"), ("vram_mb", "max"),
                   ("pcie_rx_mbs", "mean"), ("ram_avail_gb", "min")):
        v = col(k)
        if v:
            out[f"{k}_{agg}"] = round(max(v) if agg == "max" else min(v) if agg == "min" else sum(v) / len(v), 1)
    sw = col("swap_gb")
    if sw:
        out["swap_growth_gb"] = round(sw[-1] - sw[0], 2)
        out["swap_gb_end"] = round(sw[-1], 1)
    rx = col("pcie_rx_mbs")
    if rx:
        out["pcie_rx_gb_total"] = round(sum(rx) * (rows[-1]["t"] - rows[0]["t"]) / len(rx) / 1024, 1)
    return out


class Tracer:
    def __init__(self, path, run_id=None, **common):
        self.path, self.common = path, dict(common)
        self.common["run"] = run_id or time.strftime("%Y%m%d-%H%M%S")
        os.makedirs(os.path.dirname(path), exist_ok=True)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def write(self, **row):
        row = {**self.common, "ts": time.strftime("%Y-%m-%d %H:%M:%S"), **row}
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row

    @contextmanager
    def stage(self, name, **info):
        s = _Sampler()
        s.start()
        t0, err = time.time(), None
        extra = {}
        try:
            yield extra                         # callers may add fields (output path, cache hit, scores...)
        except BaseException as e:
            err = f"{type(e).__name__}: {e}"[:500]
            raise
        finally:
            s.stop()
            self.write(stage=name, sec=round(time.time() - t0, 2), ok=err is None, error=err,
                       **info, **extra, machine=_summ(s.rows))


def report(path, run=None):
    """Per-stage totals for one run (default: the latest) -> printable table."""
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    if not rows:
        return "no trace rows"
    run = run or rows[-1]["run"]
    rows = [r for r in rows if r.get("run") == run and "stage" in r]
    agg = {}
    for r in rows:
        a = agg.setdefault(r["stage"], {"n": 0, "sec": 0.0, "fail": 0, "cached": 0, "swap": 0.0, "ram_min": 99.0})
        a["n"] += 1
        a["sec"] += r["sec"]
        a["fail"] += 0 if r["ok"] else 1
        a["cached"] += 1 if r.get("cached") else 0
        a["swap"] += r.get("machine", {}).get("swap_growth_gb", 0) or 0
        a["ram_min"] = min(a["ram_min"], r.get("machine", {}).get("ram_avail_gb_min", 99))
    lines = [f"run {run}", f"{'stage':14s} {'n':>4s} {'cached':>6s} {'fail':>4s} {'total':>9s} {'avg':>7s} {'swap+GB':>8s} {'RAMmin':>6s}"]
    for k, a in agg.items():
        lines.append(f"{k:14s} {a['n']:4d} {a['cached']:6d} {a['fail']:4d} {a['sec']/60:8.1f}m {a['sec']/max(1,a['n']):6.1f}s "
                     f"{a['swap']:8.2f} {a['ram_min']:6.1f}")
    return "\n".join(lines)
