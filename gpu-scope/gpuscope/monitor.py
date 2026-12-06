"""Background sampler: pulls NVML + Windows counters once per interval,
keeps a history ring, detects state changes and writes them to disk."""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import threading
import time
from collections import deque

import psutil

from . import events as winevents
from .nvml_probe import NvmlProbe, REASONS
from .procs import classify, _self_tree
from .winperf import WinGpu

LOG_DIR = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "GPUScope", "logs")
REASON_NAME = {r[1]: r[2] for r in REASONS}
PSTATE_HINT = {0: "max performance", 2: "compute/heavy", 3: "", 5: "", 8: "idle / light desktop", 12: "deep idle"}


class Monitor:
    def __init__(self, interval: float = 1.0):
        os.makedirs(LOG_DIR, exist_ok=True)
        self.interval = interval
        self.nv = NvmlProbe()
        self.win = WinGpu()
        self.static = [self.nv.static(i) for i in range(len(self.nv.handles))] if self.nv.ok else []
        self.adapters = self.win.adapters
        self._map_adapters()
        self.hist = deque(maxlen=1800)       # ~30 min at 1 Hz
        self.events = deque(maxlen=5000)
        self._eid = 0
        self.latest = None
        self.lock = threading.Lock()
        self._prev = {}
        self._pcache = {}
        self._self_tree = _self_tree()
        self._last_evtlog = None
        self._evt_check = 0
        self._me = psutil.Process(os.getpid())
        self._me.cpu_percent(None)
        self.lab_device = {}
        self.event("app", "info", "GPU Scope started", f"logs: {LOG_DIR}")
        for s in self.static:
            self.event("gpu", "info", f"Found {s['name']}",
                       f"{s['arch']} · compute capability {s['cc']} · {s['cuda_cores']} CUDA cores · driver {s['driver']}")
        for a in self.adapters:
            if a["vendor"] != "NVIDIA":
                self.event("gpu", "info", f"Found {a['name']}", f"{a['vendor']} adapter · Windows counters only")
        self._stop = False
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    # ------------------------------------------------------------ adapters
    def _map_adapters(self):
        used = set()
        for a in self.adapters:
            a["nv_index"] = None
            if a["vendor_id"] != 0x10DE:
                continue
            for s in self.static:
                if s["index"] in used:
                    continue
                did = (s.get("pci_device_id") or 0) >> 16
                if did == a["device_id"] and (s.get("pci_subsys_id") in (None, a["subsys_id"])):
                    a["nv_index"] = s["index"]
                    s["luid"] = a["luid"]
                    used.add(s["index"])
                    break

    # ------------------------------------------------------------ events
    def event(self, kind, level, title, detail="", gpu=None):
        self._eid += 1
        e = {"id": self._eid, "t": time.time(), "kind": kind, "level": level, "title": title,
             "detail": detail, "gpu": gpu}
        self.events.append(e)
        try:
            with open(os.path.join(LOG_DIR, "events.jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps(e) + "\n")
        except Exception:
            pass
        return e

    def events_since(self, eid: int):
        return [e for e in self.events if e["id"] > eid]

    # ------------------------------------------------------------ loop
    def _loop(self):
        while not self._stop:
            t0 = time.time()
            try:
                snap = self._sample()
                with self.lock:
                    self.latest = snap
                    self.hist.append(self._hist_row(snap))
                self._write_csv(snap)
            except Exception as e:  # keep sampling no matter what
                self.event("app", "warn", "Sampler error", repr(e))
            self._evt_check += 1
            if self._evt_check % 30 == 1:
                self._check_evtlog()
            # forget dead pids, re-classify anything that turned out to be ours
            self._self_tree = {p for p in self._self_tree if psutil.pid_exists(p)}
            for pid in list(self._pcache):
                if pid in self._self_tree and self._pcache[pid][1]["category"] != "self":
                    del self._pcache[pid]
            time.sleep(max(0.05, self.interval - (time.time() - t0)))

    def _proc_info(self, pid):
        try:
            ct = psutil.Process(pid).create_time()
        except Exception:
            ct = None
        c = self._pcache.get(pid)
        if c and c[0] == ct:
            return c[1]
        info = classify(pid, self._self_tree)
        self._pcache[pid] = (ct, info)
        return info

    def _sample(self):
        t = time.time()
        self._self_tree |= _self_tree()  # our window (WebView2) and Kernel Lab children appear after start-up
        for pid in [p for p in self._pcache if p in self._self_tree and self._pcache[p][1]["category"] != "self"]:
            del self._pcache[pid]
        nv = []
        for i in range(len(self.nv.handles)):
            live = self.nv.live(i)
            nv.append({"index": i, "luid": self.static[i].get("luid"), "live": live})
        w = self.win.sample()
        adapters = []
        for a in self.adapters:
            wa = w["adapters"].get(a["luid"], {})
            adapters.append({**a, "util": wa.get("util", 0), "engines": wa.get("engines", {}),
                             "ded_used": wa.get("ded", 0), "shr_used": wa.get("shr", 0)})
        # processes: union of NVML lists and Windows per-process counters
        pids = set(w["procs"].keys())
        for g in nv:
            pids |= set(g["live"]["compute_pids"]) | set(g["live"]["graphics_pids"])
        procs = []
        for pid in pids:
            info = self._proc_info(pid)
            if info["category"] == "gone":
                continue
            per = w["procs"].get(pid, {})
            types = {}
            sm = {}
            for g in nv:
                ty = ("C" if pid in g["live"]["compute_pids"] else "") + ("+G" if pid in g["live"]["graphics_pids"] else "")
                ty = ty.lstrip("+")
                if ty:
                    types[g["luid"] or g["index"]] = ty
                pu = g["live"]["proc_util"].get(pid)
                if pu:
                    sm[g["luid"] or g["index"]] = pu
            procs.append({**{k: info[k] for k in ("pid", "name", "exe", "category", "protected", "why", "user", "ram")},
                          "per_adapter": per, "types": types, "nv_util": sm})
        # state-change detection
        for g in nv:
            self._detect(g["index"], g["live"])
        self._detect_procs(procs)
        cpu = self._me.cpu_percent(None)
        return {"t": t, "nvidia": nv, "adapters": adapters, "procs": procs,
                "self": {"cpu": cpu, "ram": self._me.memory_info().rss, "pid": os.getpid()},
                "last_event": self._eid}

    def _detect(self, i, L):
        name = self.static[i]["name"]
        p = self._prev.get(i)
        self._prev[i] = L
        if p is None:
            return
        if L["pstate"] != p["pstate"]:
            self.event("state", "info", f"P-state P{p['pstate']} → P{L['pstate']}",
                       f"{PSTATE_HINT.get(L['pstate'], '')} · SM {L['clk_sm']} MHz, mem {L['clk_mem']} MHz", name)
        on = set(L["reasons_active"]) - set(p["reasons_active"])
        off = set(p["reasons_active"]) - set(L["reasons_active"])
        for r in on:
            lvl = "warn" if r in ("HwThermal", "HwSlowdown", "HwPowerBrake", "SwThermal") else "info"
            self.event("clock", lvl, f"Clock limiter ON: {REASON_NAME.get(r, r)}",
                       f"SM {L['clk_sm']} MHz · {L['power_w'] or 0:.0f} W · {L['temp']} °C", name)
        for r in off:
            self.event("clock", "info", f"Clock limiter off: {REASON_NAME.get(r, r)}", "", name)
        for th in (70, 80, 85):
            if (L["temp"] or 0) >= th > (p["temp"] or 0):
                self.event("thermal", "warn" if th >= 80 else "info", f"Temperature crossed {th} °C",
                           f"fan {L['fans']} % · {L['power_w'] or 0:.0f} W", name)
        if L["pcie_gen"] != p["pcie_gen"]:
            self.event("pcie", "info", f"PCIe link Gen{p['pcie_gen']} → Gen{L['pcie_gen']} x{L['pcie_width']}",
                       "The link drops to Gen1 at idle to save power and jumps back up under load.", name)
        tot, used = L["vram_total"] or 1, L["vram_used"] or 0
        if used / tot >= 0.9 > (p["vram_used"] or 0) / tot:
            self.event("memory", "warn", "VRAM over 90 % full", f"{used / 2**30:.1f} / {tot / 2**30:.1f} GiB", name)
        if (L["pcie_replay"] or 0) > (p["pcie_replay"] or 0):
            self.event("pcie", "warn", "PCIe replay errors increased",
                       f"{L['pcie_replay']} total. Packets had to be re-sent: check the card is seated and the riser/cable.", name)

    def _detect_procs(self, procs):
        cur = {p["pid"]: p for p in procs if not p["protected"] and (p["types"] or any(
            v.get("ded", 0) > 50 * 2**20 for v in p["per_adapter"].values()))}
        prev = self._prev.get("procs")
        self._prev["procs"] = cur
        if prev is None:
            return
        for pid in cur.keys() - prev.keys():
            p = cur[pid]
            self.event("process", "info", f"{p['name']} started using the GPU",
                       f"pid {pid} · {','.join(p['types'].values()) or 'Windows counters'}")
        for pid in prev.keys() - cur.keys():
            self.event("process", "info", f"{prev[pid]['name']} stopped using the GPU", f"pid {pid}")

    def _check_evtlog(self):
        try:
            r = winevents.read_events(20)
        except Exception:
            return
        evs = r.get("events", [])
        if not evs:
            return
        newest = evs[0]["time"]
        if self._last_evtlog is not None:
            for e in evs:
                if e["time"] > self._last_evtlog:
                    self.event("driver", "error" if e["level"] in ("Error", "Critical") else "warn",
                               f"Windows log: {e['provider']} event {e['id']}", e["meaning"])
        self._last_evtlog = newest

    # ------------------------------------------------------------ history / csv
    def _hist_row(self, s):
        row = {"t": s["t"], "gpus": [], "adapters": {a["luid"]: round(a["util"], 1) for a in s["adapters"]}}
        for g in s["nvidia"]:
            L = g["live"]
            row["gpus"].append({k: L[k] for k in ("util", "mem_util", "temp", "power_w", "clk_sm", "clk_mem",
                                                  "vram_used", "pcie_tx_kbs", "pcie_rx_kbs", "enc", "dec", "pstate")}
                               | {"fan": (L["fans"] or [None])[0], "reasons": L["reasons"]})
        return row

    def history(self):
        with self.lock:
            return list(self.hist)

    def _write_csv(self, s):
        day = dt.datetime.fromtimestamp(s["t"]).strftime("%Y-%m-%d")
        path = os.path.join(LOG_DIR, f"telemetry-{day}.csv")
        new = not os.path.exists(path)
        try:
            with open(path, "a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                if new:
                    w.writerow(["time", "gpu", "util_pct", "mem_util_pct", "vram_used_mb", "temp_c", "power_w",
                                "sm_mhz", "mem_mhz", "fan_pct", "pstate", "clock_reasons_hex", "pcie_gen",
                                "pcie_tx_kbs", "pcie_rx_kbs", "nvenc_pct", "nvdec_pct"])
                ts = dt.datetime.fromtimestamp(s["t"]).isoformat(timespec="seconds")
                for g in s["nvidia"]:
                    L = g["live"]
                    w.writerow([ts, g["index"], L["util"], L["mem_util"], (L["vram_used"] or 0) // 2**20, L["temp"],
                                round(L["power_w"] or 0, 1), L["clk_sm"], L["clk_mem"], (L["fans"] or [None])[0],
                                L["pstate"], hex(L["reasons"] or 0), L["pcie_gen"], L["pcie_tx_kbs"],
                                L["pcie_rx_kbs"], L["enc"], L["dec"]])
        except Exception:
            pass

    def stop(self):
        self._stop = True
