"""GPU Week: a consent-based, local-only, week-long recording of how a GPU is really used.

Why: before anyone can rent out "idle GPU power" we need to know how much of it
actually exists on normal people's PCs, when it's free, how hot those GPUs run,
and what it would earn. This module records that and explains every number it
derives from the recording.

What is recorded (every `interval` seconds, default 5):
  GPU load, memory-controller load, VRAM used/total, temperature, power, power
  limit, SM/memory clocks, fan, P-state, clock-limiter bits, PCIe gen,
  seconds since the last keyboard/mouse input (a number only, never keys),
  and (only if the participant agrees) the name of the app using the GPU most.
What is NOT recorded: files, keystrokes, screens, browsing, location, accounts.
Nothing is uploaded. The participant exports a zip and decides whether to send it.

    GPUScope.exe --collect   runs the background recorder (no window)
"""
from __future__ import annotations

import csv
import ctypes as C
import datetime as dt
import glob
import hashlib
import io
import json
import os
import platform
import subprocess
import sys
import time
import uuid
import zipfile
from collections import defaultdict

import psutil

BASE = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "GPUScope", "experiment")
CFG = os.path.join(BASE, "config.json")
PIDF = os.path.join(BASE, "collector.pid")
STATUS = os.path.join(BASE, "status.json")
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_NAME = "GPUScopeWeek"
COLS = ["time", "gpu", "name", "util", "mem_util", "vram_used_mb", "vram_total_mb", "temp", "power_w", "power_limit_w",
        "sm_mhz", "mem_mhz", "fan", "pstate", "reasons", "pcie_gen", "user_idle_s", "top_app", "top_app_util"]
VERSION = 1

RENTABLE_USER_IDLE_S = 600   # participant away for 10+ minutes
IDLE_UTIL = 5                # GPU under 5 % load
BUSY_UTIL = 10


# ------------------------------------------------------------------ config
def load_cfg() -> dict:
    try:
        with open(CFG, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_cfg(c: dict):
    os.makedirs(BASE, exist_ok=True)
    with open(CFG, "w", encoding="utf-8") as f:
        json.dump(c, f, indent=1)


def user_idle_seconds() -> float | None:
    class LASTINPUTINFO(C.Structure):
        _fields_ = [("cbSize", C.c_uint), ("dwTime", C.c_uint)]
    li = LASTINPUTINFO()
    li.cbSize = C.sizeof(li)
    try:
        if C.windll.user32.GetLastInputInfo(C.byref(li)):
            return ((C.windll.kernel32.GetTickCount() - li.dwTime) & 0xFFFFFFFF) / 1000.0
    except Exception:
        pass
    return None


# ------------------------------------------------------------------ collector process
def _exe_cmd(*args):
    if getattr(sys, "frozen", False):
        return [sys.executable, *args]
    return [sys.executable, "-m", "gpuscope.app", *args]


def collector_pid() -> int | None:
    try:
        pid = int(open(PIDF).read().strip())
        p = psutil.Process(pid)
        cmd = " ".join(p.cmdline())
        if "--collect" in cmd:
            return pid
    except Exception:
        pass
    return None


def start_collector() -> int | None:
    if collector_pid():
        return collector_pid()
    flags = 0x00000008 | 0x00000200 | 0x08000000  # DETACHED_PROCESS | NEW_PROCESS_GROUP | NO_WINDOW
    cwd = getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p = subprocess.Popen(_exe_cmd("--collect"), creationflags=flags, close_fds=True, cwd=cwd,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(30):
        time.sleep(0.2)
        if collector_pid():
            break
    return p.pid


def stop_collector() -> bool:
    pid = collector_pid()
    if not pid:
        return False
    try:
        p = psutil.Process(pid)
        procs = [p]
        try:  # the single-file .exe runs as launcher + child; stop both
            par = p.parent()
            if par and "--collect" in " ".join(par.cmdline()):
                procs.append(par)
        except Exception:
            pass
        for q in procs:
            q.terminate()
        psutil.wait_procs(procs, timeout=5)
    except Exception:
        pass
    try:
        os.remove(PIDF)
    except OSError:
        pass
    return True


def set_autostart(on: bool) -> bool:
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE) as k:
        if on:
            exe = sys.executable if getattr(sys, "frozen", False) else None
            if not exe:  # running from source: point at pythonw + module
                pyw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
                root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                cmd = f'cmd /c cd /d "{root}" && "{pyw}" -m gpuscope.app --collect'
            else:
                cmd = f'"{exe}" --collect'
            winreg.SetValueEx(k, RUN_NAME, 0, winreg.REG_SZ, cmd)
        else:
            try:
                winreg.DeleteValue(k, RUN_NAME)
            except FileNotFoundError:
                pass
    return autostart_on()


def autostart_on() -> bool:
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            winreg.QueryValueEx(k, RUN_NAME)
            return True
    except Exception:
        return False


def collector_main():
    """Entry point for `GPUScope.exe --collect`."""
    os.makedirs(BASE, exist_ok=True)
    if collector_pid() and collector_pid() != os.getpid():
        return  # one recorder per user
    with open(PIDF, "w") as f:
        f.write(str(os.getpid()))
    cfg = load_cfg()
    if not cfg.get("consent", {}).get("agreed"):
        return
    from .nvml_probe import NvmlProbe
    from .winperf import WinGpu
    nv = NvmlProbe()
    win = WinGpu()
    names = [nv.static(i)["name"] for i in range(len(nv.handles))] if nv.ok else []
    nv_luids = set()
    if nv.ok:
        for a in win.adapters:
            if a["vendor_id"] == 0x10DE:
                nv_luids.add(a["luid"])
    rows = 0
    interval = max(2, int(cfg.get("interval", 5)))
    include_apps = bool(cfg["consent"].get("include_apps"))
    name_cache = {}
    while True:
        t0 = time.time()
        try:
            cfg_now = load_cfg()
            if not cfg_now.get("consent", {}).get("agreed"):
                break  # consent withdrawn or data deleted: stop for good
            if cfg_now.get("paused"):
                time.sleep(interval)
                continue
            ws = win.sample()
            top, top_u = "", 0.0
            for pid, per in ws["procs"].items():
                u = sum(sum(v["engines"].values()) for l, v in per.items() if not nv_luids or l in nv_luids)
                if u > top_u:
                    top, top_u = pid, u
            if top:
                if top not in name_cache:
                    try:
                        name_cache[top] = psutil.Process(top).name()
                    except Exception:
                        name_cache[top] = "?"
                nm = name_cache[top]
                top = nm if include_apps else ("app-" + hashlib.sha1(nm.encode()).hexdigest()[:6])
            idle = user_idle_seconds()
            now = dt.datetime.now()
            path = os.path.join(BASE, f"samples-{now:%Y-%m-%d}.csv")
            new = not os.path.exists(path)
            with open(path, "a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                if new:
                    w.writerow(COLS)
                ts = now.isoformat(timespec="seconds")
                for i in range(len(nv.handles)):
                    L = nv.live(i)
                    w.writerow([ts, i, names[i], L["util"], L["mem_util"], (L["vram_used"] or 0) // 2**20,
                                (L["vram_total"] or 0) // 2**20, L["temp"], round(L["power_w"] or 0, 1),
                                round(L["power_limit_w"] or 0), L["clk_sm"], L["clk_mem"], (L["fans"] or [None])[0],
                                L["pstate"], L["reasons"], L["pcie_gen"], round(idle or 0), top, round(top_u, 1)])
                    rows += 1
                if not nv.ok:  # non-NVIDIA PCs: Windows counters only
                    for j, a in enumerate(win.adapters):
                        wa = ws["adapters"].get(a["luid"], {})
                        w.writerow([ts, f"w{j}", a["name"], round(wa.get("util", 0)), "", wa.get("ded", 0) // 2**20,
                                    a["dedicated_vram"] // 2**20, "", "", "", "", "", "", "", "", "", round(idle or 0),
                                    top, round(top_u, 1)])
                        rows += 1
            with open(STATUS, "w", encoding="utf-8") as f:
                json.dump({"pid": os.getpid(), "last": time.time(), "rows_this_run": rows, "interval": interval}, f)
        except Exception as e:
            try:
                with open(os.path.join(BASE, "collector-errors.log"), "a", encoding="utf-8") as f:
                    f.write(f"{dt.datetime.now().isoformat()} {e!r}\n")
            except Exception:
                pass
        time.sleep(max(0.5, interval - (time.time() - t0)))


# ------------------------------------------------------------------ status / consent
def status() -> dict:
    cfg = load_cfg()
    st = {}
    try:
        with open(STATUS, encoding="utf-8") as f:
            st = json.load(f)
    except Exception:
        pass
    files = sorted(glob.glob(os.path.join(BASE, "samples-*.csv")))
    size = sum(os.path.getsize(f) for f in files)
    return {"cfg": cfg, "running": bool(collector_pid()), "pid": collector_pid(), "autostart": autostart_on(),
            "last_sample": st.get("last"), "files": [os.path.basename(f) for f in files], "bytes": size,
            "folder": BASE}


def give_consent(opts: dict) -> dict:
    cfg = load_cfg()
    cfg.setdefault("participant", "P-" + uuid.uuid4().hex[:8].upper())
    cfg["consent"] = {"agreed": True, "at": time.time(), "version": VERSION,
                      "include_apps": bool(opts.get("include_apps")),
                      "benchmark": bool(opts.get("benchmark"))}
    cfg.setdefault("started", time.time())
    cfg["interval"] = int(opts.get("interval", 5))
    cfg["paused"] = False
    save_cfg(cfg)
    if opts.get("autostart"):
        set_autostart(True)
    start_collector()
    return status()


def withdraw(delete: bool) -> dict:
    stop_collector()
    set_autostart(False)
    cfg = load_cfg()
    if delete:
        for f in glob.glob(os.path.join(BASE, "*")):
            try:
                os.remove(f)
            except OSError:
                pass
        return status()
    cfg.setdefault("consent", {})["agreed"] = False
    save_cfg(cfg)
    return status()


# ------------------------------------------------------------------ analysis
def _rows():
    # A hard shutdown or crash can leave a run of NUL bytes (and a half-written line) in the CSV that was
    # open at the time; seen on 2026-11-27. Strip the NULs and skip any row whose time doesn't parse,
    # so one crash never breaks the whole report.
    for path in sorted(glob.glob(os.path.join(BASE, "samples-*.csv"))):
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read().replace("\x00", "")
        for r in csv.DictReader(io.StringIO(text)):
            try:
                dt.datetime.fromisoformat(r.get("time") or "")
            except ValueError:
                continue
            if r.get("gpu") is None:
                continue
            yield r


def _num(v, default=None):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def summary(settings: dict | None = None) -> dict:
    """Every derived number with its formula, so nothing is a black box."""
    # Same numbers the network uses (gpu-rewards core/pricing.js: 12 GB class ₹9/h, 15% fee, ₹8/kWh),
    # so the earnings a friend sees here match what the network would pay them.
    s = {"currency": "₹", "rate_per_hour": 9.0, "electricity_per_kwh": 8.0, "platform_fee_pct": 15.0}
    s.update({k: v for k, v in (settings or {}).items() if v is not None})
    cfg = load_cfg()
    interval = float(cfg.get("interval", 5))
    gap_cap = interval * 3            # a longer gap = PC off/asleep: not counted as observed time
    by_gpu = defaultdict(list)
    for r in _rows():
        by_gpu[r["gpu"]].append(r)
    if not by_gpu:
        return {"empty": True, "settings": s}
    gpu = sorted(by_gpu, key=lambda g: (not str(g).isdigit(), g))[0]
    R = by_gpu[gpu]
    R.sort(key=lambda r: r["time"])
    T = [dt.datetime.fromisoformat(r["time"]) for r in R]
    obs = busy = idle = rentable = idle_present = 0.0
    hot80 = hot85 = thermal_s = powercap_s = 0.0
    energy_j = 0.0
    load_pw = []
    temps_busy = []
    temp_max = None
    heat = [[{"obs": 0.0, "rent": 0.0} for _ in range(24)] for _ in range(7)]
    days = defaultdict(lambda: {"obs": 0.0, "busy": 0.0, "rent": 0.0, "kwh": 0.0})
    apps = defaultdict(float)
    vram_hi = 0.0
    fan100 = 0.0
    for i, r in enumerate(R):
        d = (T[i + 1] - T[i]).total_seconds() if i + 1 < len(R) else interval
        if d <= 0:
            continue
        d = min(d, gap_cap) if d <= gap_cap else interval
        util = _num(r["util"], 0)
        temp = _num(r["temp"])
        pw = _num(r["power_w"])
        uidle = _num(r["user_idle_s"], 0)
        reasons = int(_num(r["reasons"], 0) or 0)
        obs += d
        day = T[i].strftime("%Y-%m-%d")
        days[day]["obs"] += d
        heat[T[i].weekday()][T[i].hour]["obs"] += d
        if util >= BUSY_UTIL:
            busy += d
            days[day]["busy"] += d
            if temp is not None:
                temps_busy.append(temp)
            if r.get("top_app") and _num(r.get("top_app_util"), 0) >= BUSY_UTIL:
                apps[r["top_app"]] += d
        if util < IDLE_UTIL:
            idle += d
            if uidle >= RENTABLE_USER_IDLE_S:
                rentable += d
                days[day]["rent"] += d
                heat[T[i].weekday()][T[i].hour]["rent"] += d
            else:
                idle_present += d
        if util >= 90 and pw:
            load_pw.append(pw)
        if temp is not None:
            temp_max = temp if temp_max is None else max(temp_max, temp)
            if temp >= 80:
                hot80 += d
            if temp >= 85:
                hot85 += d
        if reasons & (0x20 | 0x40 | 0x8):
            thermal_s += d
        if reasons & 0x4:
            powercap_s += d
        if pw:
            energy_j += pw * d
            days[day]["kwh"] += pw * d / 3.6e6
        vt, vu = _num(r["vram_total_mb"]), _num(r["vram_used_mb"])
        if vt and vu and vu / vt >= 0.9:
            vram_hi += d
        if _num(r["fan"], 0) >= 99:
            fan100 += d
    h = lambda sec: sec / 3600.0
    n_days = max(1e-9, obs / 86400.0)
    plimit = _num(R[-1]["power_limit_w"]) or 200
    load_w = (sum(load_pw) / len(load_pw)) if load_pw else plimit
    rent_per_day = h(rentable) / n_days
    gross = h(rentable) * s["rate_per_hour"]
    elec = h(rentable) * load_w / 1000 * s["electricity_per_kwh"]
    fee = gross * s["platform_fee_pct"] / 100
    net = gross - fee - elec
    month = 30 * rent_per_day
    m_gross = month * s["rate_per_hour"]
    m_elec = month * load_w / 1000 * s["electricity_per_kwh"]
    m_fee = m_gross * s["platform_fee_pct"] / 100
    findings = []
    if temp_max is not None and temp_max >= 83:
        findings.append({"level": "warn", "title": f"Ran as hot as {temp_max:.0f} °C",
                         "detail": f"{h(hot80):.1f} h at 80 °C or more. Cooling is the limit. Lowering the power limit to ~80 % "
                                   "(nvidia-smi -pl, as admin) usually costs <10 % speed and cuts temperature a lot; also clean dust."})
    if thermal_s > 60:
        findings.append({"level": "warn", "title": f"Slowed down by heat for {h(thermal_s):.1f} h",
                         "detail": "The GPU lowered its own clocks because it got too hot: better airflow = more speed for free."})
    if fan100 > 600:
        findings.append({"level": "info", "title": f"Fans at 100 % for {h(fan100):.1f} h",
                         "detail": "The cooler had no headroom left. Fans wear faster at full speed."})
    if vram_hi > 600:
        findings.append({"level": "info", "title": f"VRAM over 90 % full for {h(vram_hi):.1f} h",
                         "detail": "When VRAM fills, data spills to system RAM over PCIe and things get much slower."})
    crashes = sum(1 for e in power_events(T[0]) if e["kind"] == "crash")
    if crashes:
        findings.append({"level": "warn", "title": f"{crashes} crash / power-cut restart(s)",
                         "detail": "Windows logged restarts without a clean shutdown (Kernel-Power 41): a crash, a power cut or a held power button. "
                                   "Repeated ones under GPU load can mean an unstable overclock, PSU limits or heat."})
    if busy and h(busy) / n_days < 1:
        findings.append({"level": "ok", "title": "This GPU is mostly idle",
                         "detail": f"Busy only {h(busy) / n_days:.1f} h a day on average. That idle time is what a rental network would use."})
    try:
        from . import events
        since = dt.datetime.fromtimestamp(cfg.get("started", 0), dt.timezone.utc).isoformat()
        errs = [e for e in events.read_events(200)["events"] if e["time"] >= since and e["provider"] == "nvlddmkm"]
        if errs:
            findings.append({"level": "warn", "title": f"{len(errs)} NVIDIA driver error(s) during the recording",
                             "detail": "Driver resets (TDR) usually come from a crashed/hung GPU job, unstable overclocks or heat."})
    except Exception:
        errs = []
    heatmap = [[round(c["rent"] / c["obs"], 3) if c["obs"] > 0 else None for c in row] for row in heat]
    # Why were there holes in the recording? Match each gap against the Windows power log.
    evs = power_events(T[0])
    gaps = []
    tail = dt.datetime.now()
    for a, b in list(zip(T, T[1:])) + [(T[-1], tail)]:
        if (b - a).total_seconds() > gap_cap:
            gaps.append({"from": a.isoformat(timespec="minutes"), "to": b.isoformat(timespec="minutes"),
                         "hours": round((b - a).total_seconds() / 3600, 2), "why": classify_gap(a, b, evs),
                         "ongoing": b is tail})
    off_hours = defaultdict(float)
    off_counts = defaultdict(int)
    for g in gaps:
        off_hours[g["why"]] += g["hours"]
        off_counts[g["why"]] += 1
    return {
        "empty": False, "participant": cfg.get("participant"), "gpu": R[-1]["name"], "settings": s,
        "period": {"first": R[0]["time"], "last": R[-1]["time"], "samples": len(R), "observed_h": h(obs),
                   "observed_days": n_days},
        "hours": {"busy": h(busy), "idle": h(idle), "rentable": h(rentable), "idle_while_present": h(idle_present),
                  "busy_per_day": h(busy) / n_days, "rentable_per_day": rent_per_day},
        "thermal": {"max": temp_max, "avg_busy": sum(temps_busy) / len(temps_busy) if temps_busy else None,
                    "h_over_80": h(hot80), "h_over_85": h(hot85), "h_thermal_limited": h(thermal_s),
                    "h_power_capped": h(powercap_s), "h_fan_100": h(fan100)},
        "energy": {"kwh": energy_j / 3.6e6, "cost": energy_j / 3.6e6 * s["electricity_per_kwh"],
                   "load_w": load_w, "load_w_source": "measured average at ≥90 % load" if load_pw else "power limit (no full-load samples yet)"},
        "earnings": {"period": {"hours": h(rentable), "gross": gross, "fee": fee, "electricity": elec, "net": net},
                     "month": {"hours": month, "gross": m_gross, "fee": m_fee, "electricity": m_elec,
                               "net": m_gross - m_fee - m_elec},
                     "formula": "gross = rentable hours × rate · electricity = rentable hours × load W ÷ 1000 × price per kWh · "
                                "fee = gross × platform fee % · net = gross − fee − electricity · month = 30 × rentable hours per day"},
        "definitions": {"busy": f"GPU load ≥ {BUSY_UTIL} %", "idle": f"GPU load < {IDLE_UTIL} %",
                        "rentable": f"GPU load < {IDLE_UTIL} % AND no keyboard/mouse input for ≥ {RENTABLE_USER_IDLE_S // 60} min",
                        "observed": f"time the PC was on and recording (gaps longer than {gap_cap:.0f} s count as off)"},
        "days": [{"day": k, **{kk: (h(vv) if kk != "kwh" else vv) for kk, vv in v.items()}} for k, v in sorted(days.items())],
        "heatmap": heatmap,
        "apps": sorted(([k, h(v)] for k, v in apps.items()), key=lambda x: -x[1])[:10],
        "offline": {"gaps": gaps[-40:], "hours": dict(off_hours), "counts": dict(off_counts),
                    "boots": sum(1 for e in evs if e["kind"] == "boot"), "crashes": sum(1 for e in evs if e["kind"] == "crash"),
                    "sleeps": sum(1 for e in evs if e["kind"] == "sleep")},
        "findings": findings, "driver_errors": len(errs),
        "machine": machine_info(),
    }


# Windows System-log events that explain why the recorder went quiet.
POWER_EVENTS = {
    ("Microsoft-Windows-Kernel-General", 13): "shutdown",       # the OS is shutting down
    ("Microsoft-Windows-Kernel-General", 12): "boot",           # the OS started
    ("Microsoft-Windows-Kernel-Power", 41): "crash",            # rebooted without a clean shutdown (crash, power cut, hard reset)
    ("Microsoft-Windows-Kernel-Power", 42): "sleep",            # entering sleep/hibernate
    ("Microsoft-Windows-Kernel-Power", 107): "wake",            # resumed from sleep
    ("Microsoft-Windows-Power-Troubleshooter", 1): "wake",
}


def power_events(since: dt.datetime) -> list[dict]:
    """Shutdown / boot / crash / sleep / wake events since `since` (local time)."""
    try:
        import win32evtlog
        import xml.etree.ElementTree as ET
    except Exception:
        return []
    ns = {"e": "http://schemas.microsoft.com/win/2004/08/events/event"}
    since_utc = since.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    xp = ("*[System[(Provider[@Name='Microsoft-Windows-Kernel-General'] and (EventID=12 or EventID=13)) or "
          "(Provider[@Name='Microsoft-Windows-Kernel-Power'] and (EventID=41 or EventID=42 or EventID=107)) or "
          "(Provider[@Name='Microsoft-Windows-Power-Troubleshooter'] and EventID=1)] and "
          f"System[TimeCreated[@SystemTime>='{since_utc}']]]")
    out = []
    try:
        q = win32evtlog.EvtQuery("System", win32evtlog.EvtQueryForwardDirection, xp)
        while True:
            batch = win32evtlog.EvtNext(q, 100)
            if not batch:
                break
            for ev in batch:
                x = ET.fromstring(win32evtlog.EvtRender(ev, win32evtlog.EvtRenderEventXml))
                s = x.find("e:System", ns)
                prov, eid = s.find("e:Provider", ns).get("Name"), int(s.find("e:EventID", ns).text)
                kind = POWER_EVENTS.get((prov, eid))
                if not kind:
                    continue
                t = s.find("e:TimeCreated", ns).get("SystemTime").replace("Z", "")[:26]
                when = dt.datetime.fromisoformat(t).replace(tzinfo=dt.timezone.utc).astimezone().replace(tzinfo=None)
                out.append({"time": when, "kind": kind})
    except Exception:
        pass
    return out


def classify_gap(start: dt.datetime, end: dt.datetime, evs: list[dict]) -> str:
    kinds = [e["kind"] for e in evs if start <= e["time"] <= end]
    if "crash" in kinds:
        return "crash or power cut"
    if "shutdown" in kinds or "boot" in kinds:
        return "restart" if (end - start).total_seconds() < 15 * 60 else "shut down"
    if "sleep" in kinds or "wake" in kinds:
        return "asleep"
    return "PC on, recorder not running"


def machine_info() -> dict:
    info = {"os": platform.platform(), "cpu": platform.processor(), "threads": psutil.cpu_count(),
            "ram_gb": round(psutil.virtual_memory().total / 2**30, 1)}
    try:
        from .nvml_probe import NvmlProbe
        nv = NvmlProbe()
        info["gpus"] = [{k: s.get(k) for k in ("name", "arch", "cc", "cuda_cores", "mem_total", "bus_width", "driver",
                                               "power_default_w", "pcie_max_gen_gpu", "pcie_max_gen_link")}
                        for s in (nv.static(i) for i in range(len(nv.handles)))] if nv.ok else []
    except Exception:
        info["gpus"] = []
    return info


def save_benchmark(result: dict):
    cfg = load_cfg()
    cfg["benchmark"] = result
    save_cfg(cfg)


def export(settings: dict | None = None) -> str:
    cfg = load_cfg()
    rep = summary(settings)
    desk = os.path.join(os.path.expanduser("~"), "Desktop")
    out_dir = desk if os.path.isdir(desk) else BASE
    path = os.path.join(out_dir, f"GPUWeek-{cfg.get('participant', 'P')}-{dt.datetime.now():%Y%m%d-%H%M}.zip")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(glob.glob(os.path.join(BASE, "samples-*.csv"))):
            z.write(f, os.path.basename(f))
        z.writestr("summary.json", json.dumps(rep, indent=1, default=str))
        z.writestr("consent.json", json.dumps({k: cfg.get(k) for k in ("participant", "consent", "started", "interval")}, indent=1))
        if cfg.get("benchmark"):
            z.writestr("benchmark.json", json.dumps(cfg["benchmark"], indent=1))
        z.writestr("README.txt", __doc__)
    return path
