"""Process classification and the kill / Free-GPU logic.

Rule: anything Windows needs to keep running is PROTECTED and can never be
killed from this app, even if the UI asks. That covers session-0 services,
the kernel, the desktop compositor (dwm.exe), the shell (explorer.exe),
everything that lives under C:\\Windows, GPU-driver helpers, and this app
itself (plus its own WebView2 window processes).
"""
from __future__ import annotations

import ctypes as C
import os

import psutil

CORE = {
    "system", "idle", "registry", "secure system", "memory compression", "smss.exe", "csrss.exe",
    "wininit.exe", "winlogon.exe", "services.exe", "lsass.exe", "lsaiso.exe", "svchost.exe", "dwm.exe",
    "explorer.exe", "fontdrvhost.exe", "sihost.exe", "ctfmon.exe", "taskhostw.exe", "runtimebroker.exe",
    "textinputhost.exe", "shellexperiencehost.exe", "startmenuexperiencehost.exe", "searchhost.exe",
    "searchapp.exe", "lockapp.exe", "shellhost.exe", "applicationframehost.exe", "dllhost.exe",
    "conhost.exe", "audiodg.exe", "securityhealthsystray.exe", "securityhealthservice.exe",
    "crossdeviceresume.exe", "widgets.exe", "widgetservice.exe", "systemsettings.exe", "smartscreen.exe",
    "userinit.exe", "logonui.exe", "wudfhost.exe", "spoolsv.exe", "msmpeng.exe", "nissrv.exe",
}
DRIVER_HINTS = ("nvcontainer", "nvdisplay", "nvidia", "nvsphelper", "nvbroadcast", "radeon", "amdrs",
                "cnext", "amdow", "atiesrxx", "atieclxx", "igfx", "intelgraphics")


def session_id(pid: int):
    sid = C.c_ulong()
    try:
        if C.windll.kernel32.ProcessIdToSessionId(C.c_ulong(pid), C.byref(sid)):
            return sid.value
    except Exception:
        pass
    return None


def _self_tree() -> set[int]:
    me = psutil.Process(os.getpid())
    pids = {me.pid}
    try:
        pids |= {c.pid for c in me.children(recursive=True)}
        p = me.parent()
        while p is not None:  # launcher chain (PyInstaller bootloader, terminal)
            pids.add(p.pid)
            p = p.parent()
    except Exception:
        pass
    return pids


def classify(pid: int, self_tree: set[int] | None = None) -> dict:
    self_tree = self_tree if self_tree is not None else _self_tree()
    info = {"pid": pid, "name": f"pid {pid}", "exe": None, "user": None, "session": session_id(pid),
            "cpu": None, "ram": None, "category": "app", "protected": False, "why": ""}
    try:
        p = psutil.Process(pid)
        with p.oneshot():
            info["name"] = p.name()
            try:
                info["exe"] = p.exe()
            except Exception:
                pass
            try:
                info["user"] = p.username()
            except Exception:
                pass
            try:
                info["ram"] = p.memory_info().rss
            except Exception:
                pass
    except psutil.NoSuchProcess:
        info.update(category="gone", protected=True, why="process has exited")
        return info
    except Exception:
        pass
    n = info["name"].lower()
    exe = (info["exe"] or "").lower()
    windir = os.environ.get("WINDIR", r"C:\Windows").lower()
    try:
        cmd = " ".join(psutil.Process(pid).cmdline()).lower()
    except Exception:
        cmd = ""
    if pid in self_tree:
        info.update(category="self", protected=True, why="this monitor (or its window)")
    elif "--collect" in cmd and "gpuscope" in cmd:
        info.update(category="self", protected=True, why="GPU Scope's GPU Week recorder (stop it from the GPU Week page)")
    elif pid <= 4 or info["session"] == 0:
        info.update(category="system", protected=True, why="system service (session 0)")
    elif n in CORE:
        info.update(category="windows", protected=True, why="Windows core process")
    elif exe.startswith(windir + "\\"):
        info.update(category="windows", protected=True, why="lives in C:\\Windows")
    elif any(h in n for h in DRIVER_HINTS):
        info.update(category="driver", protected=True, why="GPU driver helper")
    elif not exe and info["user"] is None:
        info.update(category="system", protected=True, why="no access (owned by another account)")
    return info


def kill(pids: list[int]) -> list[dict]:
    tree = _self_tree()
    results = []
    procs = []
    for pid in pids:
        c = classify(int(pid), tree)
        if c["protected"]:
            results.append({"pid": pid, "name": c["name"], "ok": False, "msg": f"refused: {c['why']}"})
            continue
        try:
            p = psutil.Process(int(pid))
            p.terminate()
            procs.append((p, c["name"]))
        except psutil.NoSuchProcess:
            results.append({"pid": pid, "name": c["name"], "ok": True, "msg": "already gone"})
        except psutil.AccessDenied:
            results.append({"pid": pid, "name": c["name"], "ok": False, "msg": "access denied (try running as administrator)"})
        except Exception as e:
            results.append({"pid": pid, "name": c["name"], "ok": False, "msg": str(e)})
    gone, alive = psutil.wait_procs([p for p, _ in procs], timeout=3)
    names = {p.pid: n for p, n in procs}
    for p in gone:
        results.append({"pid": p.pid, "name": names[p.pid], "ok": True, "msg": "closed"})
    for p in alive:
        try:
            p.kill()
            p.wait(2)
            results.append({"pid": p.pid, "name": names[p.pid], "ok": True, "msg": "force-killed"})
        except Exception as e:
            results.append({"pid": p.pid, "name": names[p.pid], "ok": False, "msg": f"could not kill: {e}"})
    return results
