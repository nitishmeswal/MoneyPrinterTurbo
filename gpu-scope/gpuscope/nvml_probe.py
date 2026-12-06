"""NVML probe: everything the NVIDIA driver will tell us about each NVIDIA GPU.

NVML (nvml.dll, ships with the driver) reads telemetry that the GPU's own
on-board microcontroller collects: temperatures, clocks, power, why the clocks
are being held back, PCIe traffic, memory use. It runs on the CPU and asks the
driver; nothing here puts load on the GPU.
"""
from __future__ import annotations

import time

try:
    import pynvml as N
except Exception:  # pragma: no cover
    N = None

ARCH = {2: "Kepler", 3: "Maxwell", 4: "Pascal", 5: "Volta", 6: "Turing", 7: "Ampere",
        8: "Ada Lovelace", 9: "Hopper", 10: "Blackwell", 13: "Rubin"}

# clock-event-reason bits (nvml.h). 0x200/0x400 exist in newer drivers only.
REASONS = [
    (0x1, "GpuIdle", "Idle", "Nothing to do, so the GPU drops its clocks to save power."),
    (0x2, "AppClocks", "App clocks", "An application or admin locked the clocks to a set value."),
    (0x4, "SwPowerCap", "Power cap", "Power draw reached the power limit (TGP), so the driver lowers clocks to stay under it."),
    (0x8, "HwSlowdown", "HW slowdown", "Hardware emergency slowdown (heat or a power-supply signal). Clocks are cut hard."),
    (0x10, "SyncBoost", "Sync boost", "Clocks matched to another GPU in a group."),
    (0x20, "SwThermal", "SW thermal", "Driver lowers clocks because the GPU or memory is near its temperature target."),
    (0x40, "HwThermal", "HW thermal", "Hardware cut clocks because it got too hot. Seeing this often means cooling is not keeping up."),
    (0x80, "HwPowerBrake", "Power brake", "External power-brake signal (e.g. the PSU or board) forced a slowdown."),
    (0x100, "DisplayClock", "Display clock", "Clocks held for the display."),
    (0x200, "BoardLimit", "Board limit", "A limit set by the board/VBIOS design."),
    (0x400, "Reliability", "Reliability", "Voltage/reliability limit: the chip is at the highest voltage NVIDIA allows for long-term health, so boost can't go higher. Normal at full boost."),
]

PERF_POLICY = {"power": 0, "thermal": 1}


def _call(fn, *a, default=None):
    try:
        return fn(*a)
    except Exception:
        return default


def _s(v):
    return v.decode() if isinstance(v, bytes) else v


class NvmlProbe:
    def __init__(self):
        self.ok = False
        self.error = None
        self.handles = []
        self._last_proc_ts = {}
        self._energy_prev = {}
        if N is None:
            self.error = "pynvml not available"
            return
        try:
            N.nvmlInit()
            self.handles = [N.nvmlDeviceGetHandleByIndex(i) for i in range(N.nvmlDeviceGetCount())]
            self.ok = True
        except Exception as e:
            self.error = f"NVML init failed: {e}"

    # ------------------------------------------------------------------ static
    def static(self, i: int) -> dict:
        h = self.handles[i]
        pci = _call(N.nvmlDeviceGetPciInfo_v3, h)
        mem = _call(N.nvmlDeviceGetMemoryInfo, h, N.nvmlMemory_v2) if hasattr(N, "nvmlMemory_v2") else None
        bar1 = _call(N.nvmlDeviceGetBAR1MemoryInfo, h)
        arch = _call(N.nvmlDeviceGetArchitecture, h)
        cc = _call(N.nvmlDeviceGetCudaComputeCapability, h)
        cores = _call(N.nvmlDeviceGetNumGpuCores, h)
        cons = _call(N.nvmlDeviceGetPowerManagementLimitConstraints, h)
        cuda = _call(N.nvmlSystemGetCudaDriverVersion_v2)
        dm = _call(N.nvmlDeviceGetDriverModel, h)
        sms = None
        if cores and cc:
            # FP32 cores per SM, from the CUDA Programming Guide per compute capability
            per_sm = 64 if cc in ((6, 0), (7, 0), (7, 2), (7, 5), (8, 0)) else 128
            sms = cores // per_sm
        perf_levels = []
        raw = _call(N.nvmlDeviceGetPerformanceModes, h) if hasattr(N, "nvmlDeviceGetPerformanceModes") else None
        if raw is not None:
            txt = _s(getattr(raw, "str", raw))
            if not isinstance(txt, str):
                txt = str(raw)
            for part in txt.split(";"):
                d = {}
                for kv in part.split(","):
                    if "=" in kv:
                        k, v = kv.strip().split("=", 1)
                        d[k.strip()] = v.strip()
                if d:
                    perf_levels.append(d)
        return {
            "index": i,
            "name": _s(_call(N.nvmlDeviceGetName, h)),
            "uuid": _s(_call(N.nvmlDeviceGetUUID, h)),
            "vbios": _s(_call(N.nvmlDeviceGetVbiosVersion, h)),
            "driver": _s(_call(N.nvmlSystemGetDriverVersion)),
            "nvml": _s(_call(N.nvmlSystemGetNVMLVersion)),
            "cuda_driver": f"{cuda // 1000}.{(cuda % 1000) // 10}" if cuda else None,
            "arch_id": arch, "arch": ARCH.get(arch, f"id {arch}"),
            "cc": f"{cc[0]}.{cc[1]}" if cc else None,
            "cuda_cores": cores, "sms_est": sms,
            "tensor_cores_est": sms * 4 if sms and cc and cc[0] >= 7 else None,
            "rt_cores_est": sms if sms and cc and (cc[0] >= 8 or cc == (7, 5)) else None,
            "bus_width": _call(N.nvmlDeviceGetMemoryBusWidth, h),
            "mem_total": getattr(mem, "total", None), "mem_reserved": getattr(mem, "reserved", None),
            "bar1_total": getattr(bar1, "bar1Total", None),
            "pci_bus_id": _s(getattr(pci, "busId", None)) if pci else None,
            "pci_device_id": getattr(pci, "pciDeviceId", None), "pci_subsys_id": getattr(pci, "pciSubSystemId", None),
            "pcie_max_gen_gpu": _call(N.nvmlDeviceGetGpuMaxPcieLinkGeneration, h),
            "pcie_max_gen_link": _call(N.nvmlDeviceGetMaxPcieLinkGeneration, h),
            "pcie_max_width": _call(N.nvmlDeviceGetMaxPcieLinkWidth, h),
            "max_clocks": {k: _call(N.nvmlDeviceGetMaxClockInfo, h, c) for k, c in
                           (("graphics", 0), ("sm", 1), ("mem", 2), ("video", 3))},
            "power_default_w": (_call(N.nvmlDeviceGetPowerManagementDefaultLimit, h) or 0) / 1000 or None,
            "power_min_w": cons[0] / 1000 if cons else None, "power_max_w": cons[1] / 1000 if cons else None,
            "mem_clocks_supported": _call(N.nvmlDeviceGetSupportedMemoryClocks, h),
            "perf_levels": perf_levels,
            "num_fans": _call(N.nvmlDeviceGetNumFans, h),
            "driver_model": {0: "WDDM", 1: "TCC", 2: "MCDM"}.get(dm[0], dm[0]) if dm else None,
            "compute_mode": {0: "Default (shared)", 1: "Exclusive thread", 2: "Prohibited", 3: "Exclusive process"}.get(
                _call(N.nvmlDeviceGetComputeMode, h), None),
            "display_active": bool(_call(N.nvmlDeviceGetDisplayActive, h)),
            "brand": _call(N.nvmlDeviceGetBrand, h),
            "supported_reasons": _call(N.nvmlDeviceGetSupportedClocksEventReasons, h),
            "serial": _s(_call(N.nvmlDeviceGetSerial, h)),
            "board_part": _s(_call(N.nvmlDeviceGetBoardPartNumber, h)),
        }

    # ------------------------------------------------------------------ live
    def live(self, i: int) -> dict:
        h = self.handles[i]
        now = time.time()
        u = _call(N.nvmlDeviceGetUtilizationRates, h)
        mem = _call(N.nvmlDeviceGetMemoryInfo, h, N.nvmlMemory_v2) if hasattr(N, "nvmlMemory_v2") else _call(N.nvmlDeviceGetMemoryInfo, h)
        bar1 = _call(N.nvmlDeviceGetBAR1MemoryInfo, h)
        reasons = _call(N.nvmlDeviceGetCurrentClocksEventReasons, h, default=0) or 0
        nf = _call(N.nvmlDeviceGetNumFans, h) or 0
        energy = _call(N.nvmlDeviceGetTotalEnergyConsumption, h)
        pwr = _call(N.nvmlDeviceGetPowerUsage, h)
        vio = {}
        for k, pol in PERF_POLICY.items():
            v = _call(N.nvmlDeviceGetViolationStatus, h, pol)
            if v is not None:
                vio[k] = v.violationTime / 1e9  # ns -> s
        counters = {}
        for key, fname in (("sw_power_cap", "NVML_FI_DEV_CLOCKS_EVENT_REASON_SW_POWER_CAP"),
                           ("sync_boost", "NVML_FI_DEV_CLOCKS_EVENT_REASON_SYNC_BOOST"),
                           ("sw_thermal", "NVML_FI_DEV_CLOCKS_EVENT_REASON_SW_THERM_SLOWDOWN"),
                           ("hw_thermal", "NVML_FI_DEV_CLOCKS_EVENT_REASON_HW_THERM_SLOWDOWN"),
                           ("hw_power_brake", "NVML_FI_DEV_CLOCKS_EVENT_REASON_HW_POWER_BRAKE_SLOWDOWN")):
            fid = getattr(N, fname, None)
            if fid is None:
                continue
            fv = _call(N.nvmlDeviceGetFieldValues, h, [fid])
            if fv and fv[0].nvmlReturn == 0:
                counters[key] = fv[0].value.ullVal / 1e9  # ns -> s
        comp = {p.pid for p in (_call(N.nvmlDeviceGetComputeRunningProcesses, h, default=[]) or [])}
        gfx = {p.pid for p in (_call(N.nvmlDeviceGetGraphicsRunningProcesses, h, default=[]) or [])}
        putil = {}
        last = self._last_proc_ts.get(i, 0)
        samples = _call(N.nvmlDeviceGetProcessUtilization, h, last, default=None)
        if samples:
            for s in samples:
                putil[s.pid] = {"sm": s.smUtil, "mem": s.memUtil, "enc": s.encUtil, "dec": s.decUtil}
            self._last_proc_ts[i] = max(s.timeStamp for s in samples)
        enc = _call(N.nvmlDeviceGetEncoderUtilization, h)
        dec = _call(N.nvmlDeviceGetDecoderUtilization, h)
        jpg = _call(N.nvmlDeviceGetJpgUtilization, h) if hasattr(N, "nvmlDeviceGetJpgUtilization") else None
        ofa = _call(N.nvmlDeviceGetOfaUtilization, h) if hasattr(N, "nvmlDeviceGetOfaUtilization") else None
        rr = _call(N.nvmlDeviceGetRemappedRows, h)
        return {
            "t": now,
            "util": getattr(u, "gpu", None), "mem_util": getattr(u, "memory", None),
            "enc": enc[0] if enc else None, "dec": dec[0] if dec else None,
            "jpg": jpg[0] if jpg else None, "ofa": ofa[0] if ofa else None,
            "vram_total": getattr(mem, "total", None), "vram_used": getattr(mem, "used", None),
            "vram_free": getattr(mem, "free", None), "vram_reserved": getattr(mem, "reserved", None),
            "bar1_used": getattr(bar1, "bar1Used", None), "bar1_total": getattr(bar1, "bar1Total", None),
            "temp": _call(N.nvmlDeviceGetTemperature, h, 0),
            "temp_margin": _call(N.nvmlDeviceGetMarginTemperature, h) if hasattr(N, "nvmlDeviceGetMarginTemperature") else None,
            "fans": [_call(N.nvmlDeviceGetFanSpeed_v2, h, f) for f in range(nf)],
            "power_w": pwr / 1000 if pwr is not None else None,
            "power_limit_w": (_call(N.nvmlDeviceGetEnforcedPowerLimit, h) or 0) / 1000 or None,
            "energy_kwh": energy / 3.6e9 if energy else None,
            "clk_graphics": _call(N.nvmlDeviceGetClockInfo, h, 0), "clk_sm": _call(N.nvmlDeviceGetClockInfo, h, 1),
            "clk_mem": _call(N.nvmlDeviceGetClockInfo, h, 2), "clk_video": _call(N.nvmlDeviceGetClockInfo, h, 3),
            "pstate": _call(N.nvmlDeviceGetPerformanceState, h),
            "reasons": reasons,
            "reasons_active": [r[1] for r in REASONS if reasons & r[0]],
            "violation_s": vio, "reason_counters_s": counters,
            "pcie_gen": _call(N.nvmlDeviceGetCurrPcieLinkGeneration, h),
            "pcie_width": _call(N.nvmlDeviceGetCurrPcieLinkWidth, h),
            "pcie_tx_kbs": _call(N.nvmlDeviceGetPcieThroughput, h, 0),
            "pcie_rx_kbs": _call(N.nvmlDeviceGetPcieThroughput, h, 1),
            "pcie_replay": _call(N.nvmlDeviceGetPcieReplayCounter, h),
            "compute_pids": sorted(comp), "graphics_pids": sorted(gfx), "proc_util": putil,
            "remapped_rows": list(rr) if rr else None,
        }
