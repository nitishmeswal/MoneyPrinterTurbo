"""GPU Scope entry point.

    GPUScope.exe                 -> opens the monitor window
    GPUScope.exe --lab <test> {} -> runs one Kernel Lab test, prints JSON, exits
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import threading
import time


def resource(*parts):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base, *parts)


def lab_cmd(test, params, out_path):
    if getattr(sys, "frozen", False):
        return [sys.executable, "--lab", test, json.dumps(params), out_path]
    return [sys.executable, "-m", "gpuscope.app", "--lab", test, json.dumps(params), out_path]


class Api:
    def __init__(self, mon):
        self._mon = mon
        self._lab_lock = threading.Lock()

    # ---------------------------------------------------------------- data
    def static(self):
        m = self._mon
        return {"nvidia": m.static, "adapters": m.adapters, "nvml_error": m.nv.error, "pdh_ok": m.win.ok,
                "log_dir": __import__("gpuscope.monitor", fromlist=["LOG_DIR"]).LOG_DIR,
                "lab_device": m.lab_device, "cpu": _cpu_info()}

    def snapshot(self, since_event=0):
        m = self._mon
        for _ in range(30):
            if m.latest is not None:
                break
            time.sleep(0.1)
        with m.lock:
            s = m.latest
        return {"snap": s, "events": m.events_since(int(since_event or 0))}

    def history(self):
        return self._mon.history()

    def driver_events(self):
        from . import events
        return events.read_events(200)

    def set_interval(self, sec):
        self._mon.interval = max(0.25, min(10.0, float(sec)))
        return self._mon.interval

    # ---------------------------------------------------------------- processes
    def kill(self, pids):
        from .procs import kill
        res = kill([int(p) for p in pids])
        for r in res:
            self._mon.event("kill", "info" if r["ok"] else "warn",
                           f"{'Closed' if r['ok'] else 'Could not close'} {r['name']} (pid {r['pid']})", r["msg"])
        self._mon._pcache.clear()
        return res

    # ---------------------------------------------------------------- lab
    def lab(self, test, params=None):
        params = params or {}
        if not self._lab_lock.acquire(blocking=False):
            return {"ok": False, "error": "Another Kernel Lab test is still running."}
        try:
            self._mon.event("lab", "info", f"Kernel Lab: {test} started",
                            ", ".join(f"{k}={v}" for k, v in params.items() if k != "device"))
            t0 = time.time()
            p = None
            out_path = os.path.join(tempfile.gettempdir(), f"gpuscope_lab_{os.getpid()}_{int(t0 * 1000)}.json")
            try:
                p = subprocess.Popen(lab_cmd(test, params, out_path), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                     text=True, cwd=resource(),
                                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                self._mon._self_tree.add(p.pid)  # our own child: never list it as a killable app
                _, stderr = p.communicate(timeout=180)
                if os.path.exists(out_path):
                    with open(out_path, encoding="utf-8") as f:
                        res = json.load(f)
                else:
                    res = {"ok": False, "error": (stderr or "")[-2000:] or f"lab process exited with code {p.returncode}"}
            except subprocess.TimeoutExpired:
                p.kill()
                res = {"ok": False, "error": "Test timed out after 180 s"}
            except Exception as e:
                res = {"ok": False, "error": repr(e)}
            finally:
                try:
                    os.remove(out_path)
                except OSError:
                    pass
            res["started"] = t0
            if res.get("ok"):
                self._mon.event("lab", "info", f"Kernel Lab: {test} finished", _lab_summary(test, res["result"]))
                if test == "device":
                    self._mon.lab_device = res["result"]
            else:
                self._mon.event("lab", "error", f"Kernel Lab: {test} failed", res.get("error", "")[:500])
            try:
                from .monitor import LOG_DIR
                slim = {k: v for k, v in res.items()}
                if test == "jit":
                    slim = {**res, "result": {**res["result"], "ptx": "(omitted)"}} if res.get("ok") else res
                with open(os.path.join(LOG_DIR, "lab_runs.jsonl"), "a", encoding="utf-8") as f:
                    f.write(json.dumps(slim) + "\n")
            except Exception:
                pass
            return res
        finally:
            self._lab_lock.release()

    # ---------------------------------------------------------------- GPU Week experiment
    def exp_status(self):
        from . import experiment as X
        return X.status()

    def exp_consent(self, opts):
        from . import experiment as X
        st = X.give_consent(opts or {})
        self._mon.event("experiment", "info", "GPU Week recording started",
                        f"participant {st['cfg'].get('participant')} · every {st['cfg'].get('interval')} s · "
                        f"app names {'on' if opts.get('include_apps') else 'hidden'} · autostart {'on' if st['autostart'] else 'off'}")
        if opts.get("benchmark"):
            threading.Thread(target=self.exp_benchmark, daemon=True).start()
        return st

    def exp_toggle(self, run):
        from . import experiment as X
        if run:
            X.start_collector()
        else:
            X.stop_collector()
        self._mon.event("experiment", "info", f"GPU Week recorder {'started' if run else 'stopped'}", "")
        return X.status()

    def exp_autostart(self, on):
        from . import experiment as X
        X.set_autostart(bool(on))
        return X.status()

    def exp_withdraw(self, delete):
        from . import experiment as X
        st = X.withdraw(bool(delete))
        self._mon.event("experiment", "warn", "GPU Week data deleted" if delete else "GPU Week recording withdrawn", "")
        return st

    def exp_summary(self, settings=None):
        from . import experiment as X
        return X.summary(settings or {})

    def exp_export(self, settings=None):
        from . import experiment as X
        path = X.export(settings or {})
        self._mon.event("experiment", "info", "GPU Week report exported", path)
        return path

    def exp_benchmark(self):
        from . import experiment as X
        out = {"at": time.time()}
        for t in ("compute", "bandwidth", "pcie", "launch"):
            r = self.lab(t, {})
            out[t] = r.get("result") if r.get("ok") else {"error": r.get("error")}
        X.save_benchmark(out)
        return out

    def exp_open_folder(self):
        from . import experiment as X
        os.makedirs(X.BASE, exist_ok=True)
        os.startfile(X.BASE)
        return True

    # ---------------------------------------------------------------- Earn (host agent)
    def _ag(self):
        from . import agent as A
        if getattr(self, "_agent", None) is None:
            self._agent = A.Agent()
        return self._agent

    def agent_status(self):
        return self._ag().status()

    def agent_start(self, cfg):
        from . import agent as A
        a = self._ag()
        if a.thread and a.thread.is_alive():
            return a.status()
        old = A.load_cfg()
        new = {**old, **{k: v for k, v in (cfg or {}).items() if v not in (None, "")}}
        if new.get("server") != old.get("server"):  # different network: register fresh
            new.pop("host_id", None)
            new.pop("token", None)
        A.save_cfg(new)
        a.cfg = new
        a.start()
        self._mon.event("earn", "info", "Earn agent started", f"network {new['server']}")
        return a.status()

    def agent_stop(self):
        self._ag().stop()
        self._mon.event("earn", "info", "Earn agent stopped", "")
        return self._ag().status()

    def agent_me(self):
        from . import agent as A
        a = self._ag()
        if not a.cfg.get("token"):
            return {"error": "not registered"}
        try:
            return A.Http(a.cfg["server"], a.cfg["token"]).call("GET", "/v1/me", timeout=10)
        except Exception as e:
            return {"error": str(e)}

    def open_url(self, url):
        import webbrowser
        if str(url).startswith(("http://", "https://")):
            webbrowser.open(url)
        return True

    def js_error(self, msg):
        self._mon.event("app", "error", "UI error", str(msg)[:1000])
        return True

    def open_logs(self):
        from .monitor import LOG_DIR
        os.startfile(LOG_DIR)
        return True


def _lab_summary(test, r):
    try:
        if test == "compute":
            s = f"FP32 {r['fp32']['tflops']:.1f} TFLOPS · FP64 {r['fp64']['tflops']:.2f}"
            if r.get("tensor_fp16_fp16acc"):
                s += (f" · Tensor FP16 {r['tensor_fp16_fp16acc']['tflops']:.0f}"
                      f" (FP32-acc {r['tensor_fp16_fp32acc']['tflops']:.0f})")
            return s
        if test == "bandwidth":
            return f"{r['gb_per_s']:.0f} GB/s of {r['theoretical_gb_per_s']:.0f} theoretical"
        if test == "latency":
            pts = r["points"]
            return f"L1 ≈ {pts[0]['ns']:.0f} ns · far memory ≈ {pts[-1]['ns']:.0f} ns"
        if test == "pcie":
            return f"pinned H2D {r['pinned']['h2d_gb_s']:.1f} GB/s · D2H {r['pinned']['d2h_gb_s']:.1f} GB/s"
        if test == "launch":
            return f"{r['gpu_us_per_launch']:.1f} µs per kernel launch"
        if test == "smmap":
            return f"{r['grid']} blocks over {r['distinct_sms_used']} SMs in {r['kernel_ms']:.1f} ms"
        if test == "sustain":
            return f"{r['first_tflops']:.1f} → {r['last_tflops']:.1f} TFLOPS over {r['seconds']} s"
        if test == "device":
            return f"{len(r['attributes'])} hardware attributes read"
        if test == "jit":
            return f"PTX JIT-compiled in {r['jit']['jit_ms']} ms"
    except Exception:
        pass
    return ""


def _cpu_info():
    import platform
    try:
        import psutil
        return {"name": platform.processor(), "cores": psutil.cpu_count(logical=False),
                "threads": psutil.cpu_count(), "ram": psutil.virtual_memory().total}
    except Exception:
        return {}


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--lab":
        from gpuscope import lab
        lab.main(sys.argv[2:])
        return
    if len(sys.argv) > 1 and sys.argv[1] == "--agent":
        from gpuscope import agent
        agent.headless()
        return
    if len(sys.argv) > 1 and sys.argv[1] == "--collect":
        from gpuscope import experiment
        experiment.collector_main()
        return
    import webview
    from gpuscope.monitor import Monitor
    mon = Monitor(1.0)
    api = Api(mon)
    threading.Thread(target=lambda: api.lab("device", {}), daemon=True).start()
    win = webview.create_window("GPU Scope", resource("ui", "index.html"), js_api=api,
                                width=1440, height=920, min_size=(1100, 700), background_color="#0b0e13")
    if "--selftest" in sys.argv:
        threading.Thread(target=_selftest, args=(win, mon, api), daemon=True).start()
    webview.start(debug="--debug" in sys.argv)
    mon.stop()


def _selftest(win, mon, api):
    """Open every view in the real window, run one lab test, write a report, exit."""
    from .monitor import LOG_DIR
    report = {"views": {}, "ok": True}
    time.sleep(8)
    checks = {"overview": "#ov-tiles .tile", "pipeline": "#pipe svg .smt", "procs": "#pr-t tbody tr",
              "lab": "#lab-cards .card", "week": "#wk-body .panel", "earn": "#earn-body .panel", "logs": "#lg-list .e", "specs": "#sp-body .specgrp", "learn": "#ln-list .term"}
    for v, sel in checks.items():
        try:
            win.evaluate_js(f'document.querySelector(\'#nav a[data-v="{v}"]\').click()')
            time.sleep(2.5)
            n = win.evaluate_js(f'document.querySelectorAll("{sel}").length')
            report["views"][v] = n
            report["ok"] &= bool(n)
        except Exception as e:
            report["views"][v] = repr(e)
            report["ok"] = False
    r = api.lab("launch", {})
    report["lab_launch_ok"] = r.get("ok")
    report["lab_launch_us"] = r.get("result", {}).get("gpu_us_per_launch") if r.get("ok") else r.get("error")
    report["ui_errors"] = [e["detail"] for e in mon.events if e["title"] == "UI error"]
    report["ok"] &= bool(r.get("ok")) and not report["ui_errors"]
    report["events"] = [f'{e["kind"]}: {e["title"]}' for e in mon.events][-25:]
    with open(os.path.join(LOG_DIR, "selftest.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1)
    win.destroy()


if __name__ == "__main__":
    main()
