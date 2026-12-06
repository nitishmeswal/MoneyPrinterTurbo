"""Host agent: lets this PC take paid GPU jobs from a gpu-rewards coordinator.

The agent only makes OUTBOUND HTTPS calls (register, heartbeat, long-poll for
work, upload results), so it works behind any home router with no port
forwarding: the same pull model Salad's job worker and Vast's host daemon use.

Trust model:
  * The agent's ed25519 key signs a usage receipt every minute while a job runs
    (job, time window, measured GPU load). The coordinator bills only signed,
    in-order receipts with real load, so it can't overbill the renter and the
    host can't inflate hours either.
  * A new host must first pass a proof-of-GPU challenge (exact integer maths +
    a VRAM fill/readback) that the coordinator re-checks on its own CPU.
  * By default it only works while the owner is away (no keyboard/mouse for
    N minutes) and stops the moment the owner comes back.

    GPUScope.exe --agent        run headless with the saved config
"""
from __future__ import annotations

import base64
import json
import os
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from collections import deque

AGENT_DIR = os.environ.get("GPUSCOPE_AGENT_DIR") or os.path.join(
    os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "GPUScope", "agent")
CFG = os.path.join(AGENT_DIR, "config.json")
KEY = os.path.join(AGENT_DIR, "node_key.pem")
# comfy_url: point this at a ComfyUI instance dedicated to rented jobs (e.g. a second copy on port 8189),
# not the one you use yourself. The agent still refuses to submit while that ComfyUI has queued work.
# max_temp_c: a rented job is stopped (and handed back to the queue) if the GPU reaches this temperature.
DEFAULTS = {"server": "http://127.0.0.1:8797", "name": "", "comfy_url": "http://127.0.0.1:8189",
            "only_when_away": True, "away_minutes": 10, "max_owner_util": 40, "max_temp_c": 88}
# ComfyUI node types a job can ask for in spec.nodes; the agent reports which ones this host has.
PROBE_NODES = ("MeshLoadCond", "VHS_VideoCombine", "LTXVImgToVideoInplace", "LTXVDualCFGGuider", "UnetLoaderGGUF")


def load_cfg() -> dict:
    try:
        with open(CFG, encoding="utf-8") as f:
            return {**DEFAULTS, **json.load(f)}
    except Exception:
        return dict(DEFAULTS)


def save_cfg(c: dict):
    os.makedirs(AGENT_DIR, exist_ok=True)
    with open(CFG, "w", encoding="utf-8") as f:
        json.dump(c, f, indent=1)


# ------------------------------------------------------------------ keys + receipts
def _key():
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    os.makedirs(AGENT_DIR, exist_ok=True)
    if os.path.exists(KEY):
        with open(KEY, "rb") as f:
            return serialization.load_pem_private_key(f.read(), password=None)
    k = Ed25519PrivateKey.generate()
    with open(KEY, "wb") as f:
        f.write(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    return k


def public_pem(k) -> str:
    from cryptography.hazmat.primitives import serialization
    return k.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo).decode()


def sign_receipt(k, r: dict) -> dict:
    # must match core/receipts.js: JSON.stringify([job, node, seq, t0, t1, avgUtil, outHash])
    canon = json.dumps([r["job"], r["node"], r["seq"], r["t0"], r["t1"], r["avgUtil"], r.get("outHash")],
                       separators=(",", ":"), ensure_ascii=False).encode()
    return {**r, "sig": base64.b64encode(k.sign(canon)).decode()}


# ------------------------------------------------------------------ http
class Http:
    def __init__(self, base, token=None):
        self.base, self.token = base.rstrip("/"), token

    def call(self, method, path, body=None, raw: bytes | None = None, timeout=30):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        req = urllib.request.Request(self.base + path, data=data, method=method)
        if self.token:
            req.add_header("Authorization", "Bearer " + self.token)
        req.add_header("Content-Type", "application/octet-stream" if raw is not None else "application/json")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if r.status == 204:
                    return None
                txt = r.read()
                return json.loads(txt) if txt else None
        except urllib.error.HTTPError as e:
            try:
                msg = json.loads(e.read()).get("error")
            except Exception:
                msg = str(e)
            raise HttpError(e.code, f"{method} {path}: {e.code} {msg}") from None

    def get_raw(self, path, timeout=300) -> bytes:
        req = urllib.request.Request(self.base + path, method="GET")
        if self.token:
            req.add_header("Authorization", "Bearer " + self.token)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            raise HttpError(e.code, f"GET {path}: {e.code}") from None


class HttpError(RuntimeError):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code


# ------------------------------------------------------------------ the agent
class Agent:
    def __init__(self, cfg: dict | None = None):
        self.cfg = cfg or load_cfg()
        self.state = "stopped"
        self.job = None
        self.events = deque(maxlen=200)
        self.stop_ev = threading.Event()
        self.thread = None
        self.key = None
        self.nv = None
        self.verified = None
        self.last_error = None

    # ---------------------------------------------------------- lifecycle
    def log(self, msg, level="info"):
        self.events.append({"t": time.time(), "level": level, "msg": msg})

    def start(self):
        if self.thread and self.thread.is_alive():
            return
        self.stop_ev.clear()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_ev.set()
        self.state = "stopped"
        self.log("agent stopped")

    def status(self):
        return {"state": self.state, "job": self.job, "verified": self.verified, "error": self.last_error,
                "cfg": {k: v for k, v in self.cfg.items() if k != "token"}, "registered": bool(self.cfg.get("host_id")),
                "events": list(self.events)[-60:]}

    # ---------------------------------------------------------- environment
    def _util(self):
        try:
            return self.nv.live(0)["util"] or 0
        except Exception:
            return 0

    def _comfy(self, path, body=None, timeout=10, raw=False):
        url = self.cfg["comfy_url"].rstrip("/") + path
        req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                                     method="POST" if body is not None else "GET")
        req.add_header("Content-Type", "application/json")
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read()
            return data if raw else json.loads(data)

    def card(self) -> dict:
        from .nvml_probe import NvmlProbe
        from . import experiment as X
        c = {"models": [], "comfyui": False}
        if self.nv and self.nv.ok:
            s = self.nv.static(0)
            c.update(gpu=s["name"], vramGB=round((s["mem_total"] or 0) / 2**30), cc=float(s["cc"]) if s["cc"] else None,
                     loadW=s.get("power_default_w") or 200, driver=s["driver"], arch=s["arch"])
        xc = X.load_cfg()
        b = xc.get("benchmark") or {}
        if b.get("compute", {}).get("fp32"):
            c["fp32Tflops"] = round(b["compute"]["fp32"]["tflops"], 1)
            if b["compute"].get("tensor_fp16_fp16acc"):
                c["tensorTflops"] = round(b["compute"]["tensor_fp16_fp16acc"]["tflops"])
        try:  # measured availability from GPU Week, if the owner ran it
            s = X.summary({})
            if not s.get("empty"):
                c.update(availability=s["heatmap"], rentableHoursPerDay=round(s["hours"]["rentable_per_day"], 2),
                         historyDays=round(s["period"]["observed_days"], 1), loadW=round(s["energy"]["load_w"]))
        except Exception:
            pass
        try:
            self._comfy("/system_stats", timeout=3)
            c["comfyui"] = True
            models = []
            for node, field in (("CheckpointLoaderSimple", "ckpt_name"), ("UNETLoader", "unet_name"), ("UnetLoaderGGUF", "unet_name")):
                try:
                    info = self._comfy(f"/object_info/{node}", timeout=5)
                    opts = info[node]["input"]["required"][field][0]
                    models += [m for m in opts if isinstance(m, str)]
                except Exception:
                    pass
            c["models"] = sorted(set(models))[:300]
            nodes = []
            for node in PROBE_NODES:
                try:
                    if self._comfy(f"/object_info/{node}", timeout=5).get(node):
                        nodes.append(node)
                except Exception:
                    pass
            c["nodes"] = nodes
        except Exception:
            pass
        return c

    def _owner_away(self):
        from .experiment import user_idle_seconds
        idle = user_idle_seconds() or 0
        return idle >= self.cfg["away_minutes"] * 60, idle

    # ---------------------------------------------------------- main loop
    def _run(self):
        from .nvml_probe import NvmlProbe
        try:
            self.nv = NvmlProbe()
            self.key = _key()
            api = Http(self.cfg["server"])
            if self.cfg.get("registered_with") not in (None, self.cfg["server"]):
                # pointed at a different coordinator: the old host id means nothing there
                self.cfg.pop("host_id", None); self.cfg.pop("token", None)
            if not self.cfg.get("host_id"):
                self._register(api)
            api.token = self.cfg["token"]
            self.api = api
            threading.Thread(target=self._heartbeat_loop, args=(api,), daemon=True).start()
            self.log(f"connected to {self.cfg['server']}")
            while not self.stop_ev.is_set():
                # Proof jobs run regardless, so a new host gets verified quickly; paid jobs only when allowed.
                away, idle = self._owner_away()
                busy_owner = self._util() > self.cfg["max_owner_util"]
                if self.verified and ((self.cfg["only_when_away"] and not away) or busy_owner):
                    self.state = "waiting (you're using the PC)" if not away else "waiting (GPU busy with your apps)"
                    self.stop_ev.wait(10)
                    continue
                self.state = "idle: waiting for a job"
                try:
                    job = api.call("GET", "/v1/agent/next", timeout=35)
                except HttpError as e:
                    self.last_error = str(e)
                    if e.code == 401:  # the coordinator was reset or moved and no longer knows this host
                        self.log("coordinator doesn't know this PC any more: registering again", "error")
                        self._register(api)
                        continue
                    self.state = "offline: retrying"
                    self.stop_ev.wait(10)
                    continue
                except Exception as e:
                    self.last_error = str(e)
                    self.state = "offline: retrying"
                    self.stop_ev.wait(10)
                    continue
                if not job or job.get("busy"):
                    continue
                self._execute(api, job)
        except Exception as e:
            self.last_error = repr(e)
            self.state = "error"
            self.log(f"agent error: {e}", "error")

    def _register(self, api):
        self.state = "registering"
        self.verified = None
        name = self.cfg.get("name") or os.environ.get("COMPUTERNAME", "host")
        api.token = None
        r = api.call("POST", "/v1/hosts", {"name": name, "publicKey": public_pem(self.key), "card": self.card(),
                                            "onlyWhenAway": self.cfg["only_when_away"]})
        self.cfg.update(host_id=r["id"], token=r["token"], name=name, registered_with=self.cfg["server"])
        save_cfg(self.cfg)
        api.token = r["token"]
        self.log(f"registered as {r['id']}: proof-of-GPU challenge queued")

    def _too_hot(self):
        try:
            t = self.nv.live(0).get("temp") if self.nv and self.nv.ok else None
        except Exception:
            t = None
        return (t is not None and t >= self.cfg.get("max_temp_c", 88)), t

    def _heartbeat_loop(self, api):
        n = 0
        while not self.stop_ev.is_set():
            try:
                L = self.nv.live(0) if self.nv and self.nv.ok else {}
                away, idle = self._owner_away()
                body = {"live": {"util": L.get("util"), "temp": L.get("temp"), "power_w": L.get("power_w"),
                                 "vram_used": L.get("vram_used"), "vram_total": L.get("vram_total"),
                                 "owner_idle_s": round(idle), "state": self.state}}
                if n % 20 == 0:
                    body["card"] = self.card()  # refresh models / availability every ~5 min
                r = api.call("POST", "/v1/agent/heartbeat", body, timeout=15)
                if r and r.get("verified") is not None:
                    if r["verified"] and not self.verified:
                        self.log("proof-of-GPU passed: this PC can now take paid jobs")
                    self.verified = r["verified"]
                self.last_error = None
            except Exception as e:
                self.last_error = str(e)
            n += 1
            self.stop_ev.wait(15)

    # ---------------------------------------------------------- jobs
    def _execute(self, api, job):
        jid, typ = job["id"], job["type"]
        self.job = {"id": jid, "type": typ, "started": time.time()}
        self.state = f"running {typ} job {jid}"
        self.log(f"got job {jid} ({typ})" + (f": {job['quote']['ratePerHour'] / 100:.2f}/h" if job.get("quote") else ""))
        meter = _Meter(self, api, jid, job.get("receiptEverySec", 60))
        meter.start()
        try:
            if typ == "proof":
                res = self._lab("proof", job["payload"])
                meter.finish()
                r = api.call("POST", f"/v1/agent/jobs/{jid}/complete", {"result": res})
                self.verified = bool(r and r.get("verified"))
                self.log("proof-of-GPU " + ("PASSED" if self.verified else "FAILED"), "info" if self.verified else "error")
            elif typ == "compute-check":
                out = os.path.join(tempfile.gettempdir(), f"gpurewards_{jid}.bin")
                self._lab("workchunks", {**job["payload"], "out": out}, timeout=job["payload"]["seconds"] + 120)
                meter.finish()
                with open(out, "rb") as f:
                    api.call("PUT", f"/v1/agent/jobs/{jid}/outputs/chunks.bin", raw=f.read(), timeout=120)
                os.remove(out)
                r = api.call("POST", f"/v1/agent/jobs/{jid}/complete", {})
                v = (r or {}).get("verification") or {}
                self.log(f"job {jid} done: server re-checked {len(v.get('checked', []))} random chunks: {'all correct' if v.get('pass') else 'MISMATCH'}")
            elif typ == "comfyui":
                self._comfyui(api, job, meter)
            else:
                raise RuntimeError(f"unknown job type {typ}")
        except Exception as e:
            meter.finish()
            self.log(f"job {jid} failed: {e}", "error")
            try:
                api.call("POST", f"/v1/agent/jobs/{jid}/complete", {"failed": True, "error": str(e)})
            except Exception:
                pass
        finally:
            meter.finish()
            self.job = None

    def _lab(self, test, params, timeout=180):
        from .app import lab_cmd, resource
        out_path = os.path.join(tempfile.gettempdir(), f"gpuscope_agent_{uuid.uuid4().hex}.json")
        p = subprocess.run(lab_cmd(test, params, out_path), cwd=resource(), timeout=timeout,
                           capture_output=True, text=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if not os.path.exists(out_path):
            raise RuntimeError(f"lab {test} produced no result: {(p.stderr or '')[-400:]}")
        with open(out_path, encoding="utf-8") as f:
            res = json.load(f)
        os.remove(out_path)
        if not res.get("ok"):
            raise RuntimeError(res.get("error"))
        return res["result"]

    def _comfyui(self, api, job, meter):
        jid = job["id"]
        wf = job["payload"]["workflow"]
        # Never jump into the owner's own work: only run if their ComfyUI queue is empty.
        # (Recommended: hosts run a separate ComfyUI instance just for rented jobs.)
        q = self._comfy("/queue", timeout=30)
        if q.get("queue_running") or q.get("queue_pending"):
            raise RuntimeError("host's ComfyUI is busy with the owner's own work: handed back to the queue")
        for inp in job["payload"].get("inputs") or []:
            self._place_input(api, jid, inp)
        r = self._comfy("/prompt", {"prompt": wf, "client_id": "gpu-rewards-" + jid}, timeout=60)
        pid = r["prompt_id"]
        self.log(f"job {jid}: queued in local ComfyUI as {pid}")
        deadline = time.time() + job.get("maxMinutes", 30) * 60
        hist, misses = None, 0
        while time.time() < deadline and not self.stop_ev.is_set():
            away, _ = self._owner_away()
            if self.cfg["only_when_away"] and not away:
                self._comfy("/interrupt", {}, timeout=30)
                raise RuntimeError("owner came back: job handed back to the queue")
            hot, temp = self._too_hot()
            if hot:
                self._comfy("/interrupt", {}, timeout=30)
                raise RuntimeError(f"GPU reached {temp} °C (limit {self.cfg.get('max_temp_c', 88)} °C): stopped to protect the card")
            try:
                h = self._comfy(f"/history/{pid}", timeout=60)
                misses = 0
            except Exception as e:  # ComfyUI can stall while a node holds the GIL; don't give up on one slow reply
                misses += 1
                if misses >= 5:
                    raise RuntimeError(f"local ComfyUI stopped answering ({e})")
                time.sleep(3)
                continue
            if pid in h:
                hist = h[pid]
                st = hist.get("status", {})
                if st.get("completed") or st.get("status_str") in ("success", "error"):
                    break
            time.sleep(2)
        if not hist:
            try:
                self._comfy("/interrupt", {}, timeout=30)
            except Exception:
                pass
            raise RuntimeError(f"job did not finish within {job.get('maxMinutes', 30)} min")
        if hist.get("status", {}).get("status_str") == "error":
            raise RuntimeError("ComfyUI reported an error: " + json.dumps(hist["status"].get("messages", []))[-400:])
        meter.finish()
        n = 0
        for node_out in hist.get("outputs", {}).values():
            for kind in ("images", "gifs", "videos"):
                for it in node_out.get(kind, []):
                    if it.get("type") not in ("output", None):
                        continue
                    q = urllib.parse.urlencode({"filename": it["filename"], "subfolder": it.get("subfolder", ""), "type": it.get("type", "output")})
                    data = self._comfy(f"/view?{q}", timeout=60, raw=True)
                    api.call("PUT", f"/v1/agent/jobs/{jid}/outputs/{it['filename']}", raw=data, timeout=300)
                    n += 1
        api.call("POST", f"/v1/agent/jobs/{jid}/complete", {"result": {"outputs": n, "prompt_id": pid}})
        self.log(f"job {jid} done: {n} output file(s) uploaded")

    def _place_input(self, api, jid, inp):
        """Fetch one input file from the coordinator, check its hash, and put it in the rented ComfyUI's input
        folder (via ComfyUI's own upload endpoint, which refuses paths outside that folder)."""
        import hashlib
        name, want = inp["name"], inp["sha256"]
        if os.path.basename(name) != name or name.startswith("."):
            raise RuntimeError(f"refusing input name {name!r}")
        data = api.get_raw(f"/v1/agent/jobs/{jid}/inputs/{want}")
        if hashlib.sha256(data).hexdigest() != want:
            raise RuntimeError(f"input {name} arrived corrupted (hash mismatch)")
        boundary = "gpumesh" + uuid.uuid4().hex
        parts = []
        for k, v in (("overwrite", "true"), ("type", "input")):
            parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{name}\"\r\n"
                     f"Content-Type: application/octet-stream\r\n\r\n".encode() + data + b"\r\n")
        parts.append(f"--{boundary}--\r\n".encode())
        req = urllib.request.Request(self.cfg["comfy_url"].rstrip("/") + "/upload/image", data=b"".join(parts), method="POST")
        req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
        with urllib.request.urlopen(req, timeout=120) as r:
            got = json.loads(r.read())
        if got.get("name") != name:
            raise RuntimeError(f"ComfyUI stored input {name} as {got.get('name')}")
        self.log(f"job {jid}: input {name} ready ({len(data) / 2**20:.1f} MB)")


class _Meter:
    """Samples GPU load and sends a signed receipt every `every` seconds."""

    def __init__(self, agent, api, job, every):
        self.a, self.api, self.job, self.every = agent, api, job, max(10, int(every))
        self.seq, self.t0, self.samples = 0, int(time.time() * 1000), []
        self.done = threading.Event()
        self.lock = threading.Lock()

    def start(self):
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        last = time.time()
        while not self.done.is_set():
            self.samples.append(self.a._util())
            if time.time() - last >= self.every:
                self._send()
                last = time.time()
            self.done.wait(0.5)

    def _send(self):
        with self.lock:
            t1 = int(time.time() * 1000)
            if t1 - self.t0 < 1000 or not self.samples:
                return
            avg = int(round(sum(self.samples) / len(self.samples)))
            r = sign_receipt(self.a.key, {"job": self.job, "node": self.a.cfg["host_id"], "seq": self.seq,
                                          "t0": self.t0, "t1": t1, "avgUtil": avg, "outHash": None})
            try:
                self.api.call("POST", f"/v1/agent/jobs/{self.job}/receipts", r, timeout=15)
                self.a.log(f"receipt #{self.seq} signed: {(t1 - self.t0) / 1000:.0f} s at {avg}% GPU load")
            except Exception as e:
                self.a.log(f"receipt #{self.seq} rejected: {e}", "error")
            self.seq += 1
            self.t0, self.samples = t1, []

    def finish(self):
        if not self.done.is_set():
            self.done.set()
            self._send()


def headless():
    a = Agent()
    a.start()
    while True:
        time.sleep(3600)
