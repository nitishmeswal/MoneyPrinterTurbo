"""Windows-side GPU view: every adapter (NVIDIA, AMD, Intel), every engine,
every process. Same source Task Manager uses (WDDM performance counters),
but nothing is hidden or merged here.

- DXGI tells us which adapters exist and their LUID (the ID Windows uses).
- PDH counters "GPU Engine", "GPU Process Memory", "GPU Adapter Memory" give
  per-process, per-engine utilisation and memory for every adapter.
"""
from __future__ import annotations

import ctypes as C
import re
import time
from collections import defaultdict

try:
    import win32pdh
except Exception:  # pragma: no cover
    win32pdh = None


# ----------------------------------------------------------------------- DXGI
class LUID(C.Structure):
    _fields_ = [("LowPart", C.c_uint32), ("HighPart", C.c_int32)]


class DXGI_ADAPTER_DESC1(C.Structure):
    _fields_ = [("Description", C.c_wchar * 128), ("VendorId", C.c_uint), ("DeviceId", C.c_uint),
                ("SubSysId", C.c_uint), ("Revision", C.c_uint), ("DedicatedVideoMemory", C.c_size_t),
                ("DedicatedSystemMemory", C.c_size_t), ("SharedSystemMemory", C.c_size_t),
                ("AdapterLuid", LUID), ("Flags", C.c_uint)]


class GUID(C.Structure):
    _fields_ = [("Data1", C.c_uint32), ("Data2", C.c_uint16), ("Data3", C.c_uint16), ("Data4", C.c_ubyte * 8)]


IID_IDXGIFactory1 = GUID(0x770AAE78, 0xF26F, 0x4DBA, (C.c_ubyte * 8)(0xA8, 0x29, 0x25, 0x3C, 0x83, 0xD1, 0xB3, 0x87))
VENDORS = {0x10DE: "NVIDIA", 0x1002: "AMD", 0x8086: "Intel", 0x1414: "Microsoft"}


def _vcall(obj, index, restype, *argtypes):
    vtbl = C.cast(obj, C.POINTER(C.POINTER(C.c_void_p))).contents
    return C.WINFUNCTYPE(restype, C.c_void_p, *argtypes)(vtbl[index])


def dxgi_adapters() -> list[dict]:
    out = []
    try:
        dxgi = C.WinDLL("dxgi.dll")
        fac = C.c_void_p()
        if dxgi.CreateDXGIFactory1(C.byref(IID_IDXGIFactory1), C.byref(fac)) != 0:
            return out
        i = 0
        while True:
            ad = C.c_void_p()
            hr = _vcall(fac, 12, C.c_long, C.c_uint, C.POINTER(C.c_void_p))(fac, i, C.byref(ad))
            if hr != 0:
                break
            d = DXGI_ADAPTER_DESC1()
            _vcall(ad, 10, C.c_long, C.POINTER(DXGI_ADAPTER_DESC1))(ad, C.byref(d))
            luid = f"luid_0x{d.AdapterLuid.HighPart & 0xFFFFFFFF:08X}_0x{d.AdapterLuid.LowPart:08X}"
            out.append({"name": d.Description, "vendor_id": d.VendorId, "vendor": VENDORS.get(d.VendorId, hex(d.VendorId)),
                        "device_id": d.DeviceId, "subsys_id": d.SubSysId, "revision": d.Revision,
                        "dedicated_vram": d.DedicatedVideoMemory, "dedicated_sys": d.DedicatedSystemMemory,
                        "shared_sys": d.SharedSystemMemory, "luid": luid, "software": bool(d.Flags & 2)})
            _vcall(ad, 2, C.c_ulong)(ad)
            i += 1
        _vcall(fac, 2, C.c_ulong)(fac)
    except Exception:
        pass
    return out


# ------------------------------------------------------------------------ PDH
ENG_RE = re.compile(r"pid_(\d+)_(luid_0x[0-9A-Fa-f]+_0x[0-9A-Fa-f]+)_phys_(\d+)_eng_(\d+)_engtype_(.*)$")
MEM_RE = re.compile(r"pid_(\d+)_(luid_0x[0-9A-Fa-f]+_0x[0-9A-Fa-f]+)_phys_(\d+)$")
AD_RE = re.compile(r"(luid_0x[0-9A-Fa-f]+_0x[0-9A-Fa-f]+)_phys_(\d+)$")


class WinGpu:
    def __init__(self):
        self.adapters = [a for a in dxgi_adapters() if not a["software"]]
        self.ok = win32pdh is not None
        self.q = None
        self.err = None
        if self.ok:
            try:
                self.q = win32pdh.OpenQuery()
                add = lambda p: win32pdh.AddEnglishCounter(self.q, p)
                self.c_eng = add(r"\GPU Engine(*)\Utilization Percentage")
                self.c_pded = add(r"\GPU Process Memory(*)\Dedicated Usage")
                self.c_pshr = add(r"\GPU Process Memory(*)\Shared Usage")
                self.c_pcom = add(r"\GPU Process Memory(*)\Total Committed")
                self.c_aded = add(r"\GPU Adapter Memory(*)\Dedicated Usage")
                self.c_ashr = add(r"\GPU Adapter Memory(*)\Shared Usage")
                win32pdh.CollectQueryData(self.q)
                time.sleep(0.2)
            except Exception as e:
                self.ok = False
                self.err = str(e)

    def _arr(self, c, fmt):
        try:
            return win32pdh.GetFormattedCounterArray(c, fmt)
        except Exception:
            return {}

    def sample(self) -> dict:
        res = {"adapters": {a["luid"]: {"engines": {}, "util": 0.0, "ded": 0, "shr": 0} for a in self.adapters},
               "procs": {}}
        if not self.ok:
            return res
        try:
            win32pdh.CollectQueryData(self.q)
        except Exception:
            return res
        D, L = win32pdh.PDH_FMT_DOUBLE, win32pdh.PDH_FMT_LARGE
        eng = self._arr(self.c_eng, D)
        engines = defaultdict(float)
        procs = defaultdict(lambda: {"engines": defaultdict(float), "ded": 0, "shr": 0, "commit": 0, "luids": set()})
        for inst, v in eng.items():
            m = ENG_RE.match(inst)
            if not m:
                continue
            pid, luid, _phys, eidx, etype = int(m[1]), m[2], m[3], int(m[4]), m[5]
            engines[(luid, eidx, etype)] += v
            if v > 0:
                p = procs[(pid, luid)]
                p["engines"][etype] += v
        for (luid, eidx, etype), v in engines.items():
            ad = res["adapters"].setdefault(luid, {"engines": {}, "util": 0.0, "ded": 0, "shr": 0})
            ad["engines"][f"{eidx}:{etype}"] = min(100.0, v)
            ad["util"] = max(ad["util"], min(100.0, v))
        for cname, field in ((self.c_pded, "ded"), (self.c_pshr, "shr"), (self.c_pcom, "commit")):
            for inst, v in self._arr(cname, L).items():
                m = MEM_RE.match(inst)
                if m:
                    procs[(int(m[1]), m[2])][field] = v
        for cname, field in ((self.c_aded, "ded"), (self.c_ashr, "shr")):
            for inst, v in self._arr(cname, L).items():
                m = AD_RE.match(inst)
                if m and m[1] in res["adapters"]:
                    res["adapters"][m[1]][field] = v
        for (pid, luid), p in procs.items():
            if not p["engines"] and not p["ded"] and not p["shr"]:
                continue
            res["procs"].setdefault(pid, {})[luid] = {
                "engines": {k: round(min(100.0, v), 2) for k, v in p["engines"].items()},
                "ded": p["ded"], "shr": p["shr"], "commit": p["commit"]}
        return res
