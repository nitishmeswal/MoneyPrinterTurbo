"""selfcast capture studio: a local director that calibrates the room and captures the user's face, body,
movement and voice with live checks. Everything stays on this PC.

  .venv\\Scripts\\python.exe selfcast\\capture\\server.py            # then open http://127.0.0.1:8765
  selfcast\\capture\\run.cmd                                         # same, and opens the browser

Data goes to selfcast/me/library/ (gitignored):
  sessions/<id>/manifest.json, stills/, clips/, voice/, plates/
  index.json  = every kept take across sessions, with tags (lighting, outfit, pose, expression, language)
"""
from __future__ import annotations

import base64
import json
import os
import re
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import qc  # noqa: E402
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect  # noqa: E402
from fastapi.responses import FileResponse, JSONResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from fastapi.concurrency import run_in_threadpool  # noqa: E402

SELFCAST = HERE.parent
LIB = SELFCAST / "me" / "library"
SESS = LIB / "sessions"
PLANS = HERE / "plans"
SCRIPTS = HERE / "scripts"
STATIC = HERE / "static"
SESS.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="selfcast capture")
_lock = threading.Lock()
WHISPER = {"state": "idle", "error": None}

SUBDIR = {"still": "stills", "plate": "plates", "clip": "clips", "voice": "voice", "roomtone": "voice"}
SAFE = re.compile(r"[^A-Za-z0-9_.-]+")


def _warm_whisper():
    if os.environ.get("SELFCAST_NO_WHISPER"):
        WHISPER["state"] = "off"
        return
    WHISPER["state"] = "loading"
    try:
        qc.whisper()
        WHISPER["state"] = f"ready ({qc._W['name']} on {qc._W['device']})"
    except Exception as e:  # noqa: BLE001
        WHISPER["state"], WHISPER["error"] = "failed", str(e)[:300]


@app.on_event("startup")
def _startup():
    threading.Thread(target=_warm_whisper, daemon=True).start()


# ---------------------------------------------------------------- helpers
def _read(p: Path, default=None):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def _write(p: Path, data):
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def _manifest(sid: str) -> tuple[Path, dict]:
    d = SESS / SAFE.sub("", sid)
    m = _read(d / "manifest.json")
    if not m:
        raise HTTPException(404, "no such session")
    return d, m


def _plan(name: str) -> dict:
    """Load a plan and expand {"use": "<library key>", ...overrides} steps from plans/_steps.json."""
    p = PLANS / f"{SAFE.sub('', name)}.json"
    if not p.exists() or p.stem.startswith("_"):
        raise HTTPException(404, f"no plan {name}")
    plan = json.loads(p.read_text(encoding="utf-8"))
    lib = json.loads((PLANS / "_steps.json").read_text(encoding="utf-8"))
    steps, seen = [], set()
    for s in plan.get("steps", []):
        if "use" in s:
            if s["use"] not in lib:
                raise HTTPException(400, f"plan {name}: unknown step '{s['use']}'")
            base = json.loads(json.dumps(lib[s["use"]]))
            base.update({k: v for k, v in s.items() if k != "use"})
            base.setdefault("id", s["use"])
            s = base
        if "id" not in s or s["id"] in seen:
            raise HTTPException(400, f"plan {name}: step id missing or repeated: {s.get('id')}")
        seen.add(s["id"])
        steps.append(s)
    plan["steps"] = steps
    plan["name"] = p.stem
    return plan


def rebuild_index() -> dict:
    """Flatten every kept take of every session into library/index.json."""
    items = []
    for mf in sorted(SESS.glob("*/manifest.json")):
        m = _read(mf, {})
        for step_id, st in (m.get("steps") or {}).items():
            for t in st.get("takes", []):
                if not t.get("kept"):
                    continue
                items.append({
                    "session": m["id"], "step": step_id, "kind": t["kind"],
                    "file": f"sessions/{m['id']}/{t['file']}",
                    "mp4": (f"sessions/{m['id']}/{Path(t['file']).parent.as_posix()}/{t['qc']['metrics']['mp4']}"
                            if t["kind"] == "clip" and t.get("qc", {}).get("metrics", {}).get("mp4") else None),
                    "score": t.get("qc", {}).get("score"), "verdict": t.get("qc", {}).get("verdict"),
                    "tags": t.get("tags", {}), "at": t.get("at"),
                })
    idx = {"updated": datetime.now().isoformat(timespec="seconds"), "count": len(items), "items": items}
    _write(LIB / "index.json", idx)
    return idx


# ---------------------------------------------------------------- API
@app.get("/api/config")
def config():
    plans = []
    for p in sorted(PLANS.glob("*.json")):
        if p.stem.startswith("_"):
            continue
        try:
            d = _plan(p.stem)
            plans.append({"name": p.stem, "title": d.get("title"), "minutes": d.get("minutes"),
                          "about": d.get("about"), "steps": len(d.get("steps", []))})
        except (json.JSONDecodeError, HTTPException) as e:
            plans.append({"name": p.stem, "error": str(getattr(e, "detail", e))})
    langs = sorted(p.stem for p in (STATIC / "i18n").glob("*.json"))
    scripts = sorted(p.stem for p in SCRIPTS.glob("*.json"))
    return {"plans": plans, "ui_langs": langs, "script_langs": scripts, "whisper": WHISPER}


@app.get("/api/plan/{name}")
def plan(name: str):
    return _plan(name)


@app.get("/api/script/{lang}")
def script(lang: str):
    p = SCRIPTS / f"{SAFE.sub('', lang)}.json"
    if not p.exists():
        raise HTTPException(404)
    return json.loads(p.read_text(encoding="utf-8"))


@app.get("/api/sessions")
def sessions():
    out = []
    for mf in sorted(SESS.glob("*/manifest.json"), reverse=True):
        m = _read(mf, {})
        steps = m.get("steps", {})
        done = sum(1 for s in steps.values() if s.get("done") or s.get("skipped"))
        out.append({"id": m.get("id"), "plan": m.get("plan"), "label": m.get("label"), "created": m.get("created"),
                    "done": done, "total": m.get("total_steps")})
    return out


@app.post("/api/session")
async def new_session(req: Request):
    body = await req.json()
    p = _plan(body["plan"])
    sid = datetime.now().strftime("%Y%m%d-%H%M%S") + "_" + SAFE.sub("-", body["plan"])
    d = SESS / sid
    for sub in set(SUBDIR.values()):
        (d / sub).mkdir(parents=True, exist_ok=True)
    m = {
        "id": sid, "plan": body["plan"], "plan_title": p.get("title"), "total_steps": len(p.get("steps", [])),
        "created": datetime.now().isoformat(timespec="seconds"), "label": body.get("label", ""),
        "ui_lang": body.get("ui_lang", "en"), "script_lang": body.get("script_lang", "en"),
        "outfit": body.get("outfit", "outfit-1"), "lighting": [], "current_lighting": None,
        "devices": body.get("devices", {}), "steps": {},
    }
    _write(d / "manifest.json", m)
    return m


@app.get("/api/session/{sid}")
def get_session(sid: str):
    return _manifest(sid)[1]


@app.post("/api/session/{sid}/set")
async def set_fields(sid: str, req: Request):
    """Update session-level tags: outfit, devices, script_lang, ui_lang, label."""
    body = await req.json()
    with _lock:
        d, m = _manifest(sid)
        for k in ("outfit", "devices", "script_lang", "ui_lang", "label"):
            if k in body:
                m[k] = body[k]
        _write(d / "manifest.json", m)
    return m


@app.post("/api/session/{sid}/lighting")
async def lighting(sid: str, req: Request):
    body = await req.json()
    with _lock:
        d, m = _manifest(sid)
        entry = {"label": body["label"], "at": datetime.now().isoformat(timespec="seconds"),
                 "metrics": body.get("metrics", {}), "camera": body.get("camera", {})}
        m["lighting"].append(entry)
        m["current_lighting"] = body["label"]
        _write(d / "manifest.json", m)
    return m


@app.post("/api/session/{sid}/step/{step}")
async def step_state(sid: str, step: str, req: Request):
    """{"done": true} / {"skipped": true} / {"keep": "<file>"} / {"discard": "<file>"} / {"reset": true}"""
    body = await req.json()
    with _lock:
        d, m = _manifest(sid)
        st = m["steps"].setdefault(step, {"takes": []})
        if body.get("reset"):
            st.update({"done": False, "skipped": False})
        for k in ("done", "skipped"):
            if k in body:
                st[k] = bool(body[k])
        if "keep" in body:
            for t in st["takes"]:
                if t["file"] == body["keep"]:
                    t["kept"] = True
            if body.get("only"):
                for t in st["takes"]:
                    t["kept"] = t["file"] == body["keep"]
        if "discard" in body:
            for t in st["takes"]:
                if t["file"] == body["discard"]:
                    t["kept"] = False
        _write(d / "manifest.json", m)
    rebuild_index()
    return st


@app.post("/api/take")
async def take(req: Request, session: str, step: str, kind: str, ext: str = "png"):
    if kind not in SUBDIR:
        raise HTTPException(400, "bad kind")
    raw = req.headers.get("X-Meta", "")
    meta = json.loads(base64.b64decode(raw).decode("utf-8")) if raw else {}
    data = await req.body()
    if not data:
        raise HTTPException(400, "empty body")
    d, m = _manifest(session)
    if kind == "voice":  # resolve what the user was meant to say, so qc can check it with Whisper
        sc = _read(SCRIPTS / f"{SAFE.sub('', m.get('script_lang', 'en'))}.json", {}) or {}
        meta["whisper_lang"] = sc.get("whisper_lang")
        ref = str(meta.get("script_ref") or "")
        item = None
        if ref == "passage":
            item = sc.get("passage")
        elif ref.startswith("line:"):
            lines = sc.get("lines") or []
            i = int(ref[5:]) - 1
            item = lines[i] if 0 <= i < len(lines) else None
        if item:
            meta["expect"], meta["expect_check"] = item.get("text"), item.get("check")
    step_s, ext_s = SAFE.sub("", step), SAFE.sub("", ext)[:5] or "bin"
    with _lock:
        st = m["steps"].setdefault(step, {"takes": []})
        n = len(st["takes"]) + 1
    rel = f"{SUBDIR[kind]}/{step_s}__t{n:02d}.{ext_s}"
    path = d / rel
    path.write_bytes(data)
    meta = {**meta, "kind": kind}
    fn = {"still": qc.check_still, "plate": qc.check_still, "clip": qc.check_clip,
          "voice": qc.check_voice, "roomtone": qc.check_roomtone}[kind]
    t0 = time.time()
    try:
        result = await run_in_threadpool(fn, path, meta)
    except Exception as e:  # noqa: BLE001
        result = {"verdict": "ok", "score": 50, "issues": [{"code": "qc_error", "sev": "warn"}],
                  "metrics": {"error": str(e)[:300]}}
    result["seconds"] = round(time.time() - t0, 1)
    with _lock:
        d, m = _manifest(session)
        st = m["steps"].setdefault(step, {"takes": []})
        tags = {**(meta.get("tags") or {}), "lighting": m.get("current_lighting"), "outfit": m.get("outfit"),
                "script_lang": m.get("script_lang") if kind == "voice" else None, "mic": meta.get("mic"),
                "light_temp": result.get("metrics", {}).get("light_temp")}
        entry = {"file": rel, "kind": kind, "at": datetime.now().isoformat(timespec="seconds"), "qc": result,
                 "tags": {k: v for k, v in tags.items() if v is not None},
                 "live": {k: meta.get(k) for k in ("yaw", "pitch", "roll", "yaw_abs", "pitch_abs", "pr", "blend",
                                                    "face_box", "framing",
                                                    "face_ratio", "motion", "camera") if k in meta},
                 "kept": False}
        st["takes"].append(entry)
        _write(d / "manifest.json", m)
    return {"take": entry, "step": step}


@app.get("/api/library")
def library():
    return rebuild_index()


@app.get("/media/{sid}/{sub}/{name}")
def media(sid: str, sub: str, name: str):
    p = SESS / SAFE.sub("", sid) / SAFE.sub("", sub) / SAFE.sub("", name)
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(p)


# ---------------------------------------------------------------- iPhone camera (C:\Users\nitis\camera)
# The user's "Local 4K Camera Studio" (Node, https://localhost:8443) streams the iPhone over WebRTC.
# Its certificate is only trusted on the phone, so this server relays the signalling socket and the
# pairing QR; the video itself still goes phone -> browser directly over Wi-Fi.
CAMERA = os.environ.get("SELFCAST_IPHONE", "localhost:8443")


def _camera_ssl():
    import ssl
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


@app.get("/api/iphone/info")
async def iphone_info():
    import httpx
    try:
        async with httpx.AsyncClient(verify=False, timeout=4) as c:
            d = (await c.get(f"https://{CAMERA}/api/info")).json()
        return {"ok": True, **{k: d.get(k) for k in ("phoneUrl", "phoneQr", "setupUrl", "setupQr", "token", "primaryIp")}}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": f"camera server not reachable at {CAMERA}: {str(e)[:160]}"}


@app.websocket("/iphone/ws")
async def iphone_ws(ws: WebSocket):
    import asyncio
    import websockets
    await ws.accept()
    try:
        async with websockets.connect(f"wss://{CAMERA}/ws", ssl=_camera_ssl(), max_size=None) as up:
            async def down_to_up():
                while True:
                    await up.send(await ws.receive_text())

            async def up_to_down():
                async for msg in up:
                    await ws.send_text(msg if isinstance(msg, str) else msg.decode("utf-8"))

            tasks = [asyncio.create_task(down_to_up()), asyncio.create_task(up_to_down())]
            _done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            for p in pending:
                p.cancel()
    except (WebSocketDisconnect, RuntimeError):
        pass
    except Exception as e:  # noqa: BLE001
        try:
            await ws.send_text(json.dumps({"type": "bridge-error", "message": f"camera server: {str(e)[:160]}"}))
        except Exception:  # noqa: BLE001
            pass
    finally:
        try:
            await ws.close()
        except Exception:  # noqa: BLE001
            pass


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-store"})


app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.exception_handler(HTTPException)
async def _http_err(_req, exc: HTTPException):
    return JSONResponse({"error": exc.detail}, status_code=exc.status_code)


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("SELFCAST_PORT", "8765"))
    print(f"selfcast capture studio -> http://127.0.0.1:{port}")
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
