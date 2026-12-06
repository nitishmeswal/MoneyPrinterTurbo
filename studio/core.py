"""Studio runs: one record per production (a web-series episode, a vlog, a clip job), shared by Claude and the viewer.

A run = the founder's brief + deliverables + stages + approvals + events + outputs, stored in studio/runs/<id>/run.json.
Claude updates it while working (studio/run.py); heavy stages are also *probed* from disk, so the viewer stays accurate
even between updates: realdrama episodes (stills, faces, clips, Whisper check, cut), clip jobs (prep, pick, render),
selfcast capture sessions, and the machine (GPU, ComfyUI queue, disk).
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import statistics
import subprocess
import time
import urllib.request
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RUNS = REPO / "studio" / "runs"
RAW = Path(r"C:\AI\realdrama-raw")

# Stage templates per kind of production. (key, title, probe) — probe = where live progress comes from, if anywhere.
TEMPLATES: dict[str, list[tuple[str, str, str | None]]] = {
    "webseries": [
        ("brief", "Brief from the founder", None),
        ("script", "Bible + episode script", None),
        ("stills", "First frames (Z-Image, 2 per shot)", "rd.stills"),
        ("review_stills", "Founder approves the stills sheet", "approval"),
        ("faces", "Face pass (Qwen-Edit)", "rd.faces"),
        ("clips", "Video + dialogue (LTX-2.5)", "rd.clips"),
        ("qc", "QC: Whisper check + frame sheets", "rd.check"),
        ("review_cut", "Founder approves a partial cut", "approval"),
        ("cut", "Final cut (music, fx, subtitles)", "rd.cut"),
        ("shorts", "Clips: prep -> pick -> render", "clip.all"),
        ("review_shorts", "Founder approves episode + clips", "approval"),
        ("flayel", "Logged to Flayel", None),
    ],
    "vlog": [
        ("brief", "Brief from the founder", None),
        ("capture", "Calibration / capture (selfcast)", "sc.capture"),
        ("script", "Hook-first script in beats", None),
        ("voice", "Founder's voice (clone or recorded)", None),
        ("frames", "First frames in the background (Qwen-Edit)", None),
        ("clips", "Talking clips (LTX-2.5 image + audio)", None),
        ("qc", "QC: face match, lip sync, jitter", None),
        ("review_test", "Founder approves a test clip", "approval"),
        ("edit", "Edit: jump cuts, captions, music", None),
        ("shorts", "Clips: prep -> pick -> render", "clip.all"),
        ("review_final", "Founder approves", "approval"),
        ("flayel", "Logged to Flayel", None),
    ],
    "clips": [
        ("prep", "Download + transcript", "clip.prep"),
        ("pick", "Claude picks moments + copy", "clip.pick"),
        ("render", "Render (landscape / vertical)", "clip.render"),
        ("review", "Founder approves", "approval"),
    ],
}
ICON = {"done": "✔", "running": "▶", "waiting": "⏸", "failed": "✖", "pending": "·", "skipped": "–"}


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


# ------------------------------------------------------------------ run records
def run_dir(rid: str) -> Path:
    return RUNS / rid


def load(rid: str) -> dict:
    return json.loads((run_dir(rid) / "run.json").read_text(encoding="utf-8"))


def save(run: dict) -> None:
    d = run_dir(run["id"])
    d.mkdir(parents=True, exist_ok=True)
    run["updated"] = now()
    tmp = d / "run.json.tmp"
    tmp.write_text(json.dumps(run, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, d / "run.json")


def all_runs() -> list[dict]:
    out = []
    for p in sorted(RUNS.glob("*/run.json")):
        try:
            out.append(json.loads(p.read_text(encoding="utf-8")))
        except (OSError, json.JSONDecodeError):
            pass
    return sorted(out, key=lambda r: r.get("updated", ""), reverse=True)


def new_run(kind: str, title: str, brief: str, deliverables: list[str], links: dict) -> dict:
    slug = "".join(c if c.isalnum() else "-" for c in title.lower()).strip("-")[:40]
    rid = f"{datetime.now():%Y%m%d-%H%M}_{slug}"
    stages = [{"key": k, "title": t, "probe": p, "status": "pending", "note": ""} for k, t, p in TEMPLATES[kind]]
    stages[0].update(status="done", note="received")
    run = {"id": rid, "kind": kind, "title": title, "brief": brief, "deliverables": deliverables, "links": links,
           "created": now(), "status": "running", "stages": stages, "approvals": [], "outputs": [],
           "events": [{"at": now(), "text": f"Run created: {title}"}]}
    save(run)
    return run


def stage(run: dict, key: str) -> dict:
    for s in run["stages"]:
        if s["key"] == key:
            return s
    s = {"key": key, "title": key, "probe": None, "status": "pending", "note": ""}
    run["stages"].append(s)
    return s


def event(run: dict, text: str) -> None:
    run["events"].append({"at": now(), "text": text})
    run["events"] = run["events"][-200:]


# ------------------------------------------------------------------ probes
def _ep_module(ep: str):
    """Load realdrama/series/<show>/<ep>.py directly (pure data; avoids build.py side effects)."""
    show, name = ep.split(".", 1)
    path = REPO / "realdrama" / "series" / show / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"_rd_{show}_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_EP_CACHE: dict[str, tuple[float, object]] = {}


def probe_realdrama(ep: str) -> dict:
    path = REPO / "realdrama" / "series" / ep.split(".")[0] / (ep.split(".", 1)[1] + ".py")
    mt = path.stat().st_mtime if path.exists() else 0
    if ep not in _EP_CACHE or _EP_CACHE[ep][0] != mt:
        _EP_CACHE[ep] = (mt, _ep_module(ep))
    m = _EP_CACHE[ep][1]
    raw = RAW / ep.replace(".", "-")
    shots = [s for s in m.SHOTS if not s.get("card")]
    still_ids = [s["id"] for s in shots if s.get("still") and not s.get("reuse")]
    sd = raw / "stills"
    stills = sum(1 for i in still_ids if (sd / f"{i}_a.png").exists() and (sd / f"{i}_b.png").exists())
    faces = len(list(sd.glob("*_f.png"))) if sd.exists() else 0
    cd = raw / "clips"
    have = [s for s in shots if (cd / f"{s['id']}.mp4").exists()]
    missing = [s["id"] for s in shots if not (cd / f"{s['id']}.mp4").exists()]
    mts = sorted((cd / f"{s['id']}.mp4").stat().st_mtime for s in have)
    gaps = [b - a for a, b in zip(mts, mts[1:]) if 20 < b - a < 1500]
    per = statistics.median(gaps) if len(gaps) >= 3 else 210.0
    chk = {}
    if (raw / "check.json").exists():
        try:
            chk = json.loads((raw / "check.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            chk = {}
    bad = sorted(k for k, v in chk.items() if v.get("score", 1) < 0.6)
    outname = ep.replace(".", "-").replace("_", "-")
    final = REPO / "realdrama" / "out" / f"{outname}.mp4"
    clean = REPO / "realdrama" / "out" / f"{outname}-clean.mp4"
    words = sum(len(t.split()) for s in shots for _, t, _ in s.get("lines", []))
    last = max(mts) if mts else 0
    return {
        "title": f"{getattr(m, 'TITLE', ep)} · {getattr(m, 'EP', '')}",
        "shots": len(shots), "words": words,
        "rd.stills": dict(done=stills, total=len(still_ids), detail="shots with 2 candidate first frames"),
        # The face pass only touches shots with a cast reference, so it is complete once clips are being made from it.
        "rd.faces": dict(done=faces, total=faces if have and faces else len(still_ids),
                         detail=f"{faces} stills face-passed (shots with a cast reference)" if faces else "not run"),
        "rd.clips": dict(done=len(have), total=len(shots),
                         detail=(f"next {missing[0]} · ~{per / 60:.1f} min/clip · ETA {fmt_dur(per * len(missing))}"
                                 if missing else "all clips rendered"),
                         eta=per * len(missing), active=bool(missing and last and time.time() - last < per * 2.5)),
        "rd.check": dict(done=len(chk), total=len(shots),
                         detail=(f"{len(chk)} checked · below 0.6: {' '.join(bad[:8])}{' …' if len(bad) > 8 else ''}"
                                 if bad else f"{len(chk)} checked · all pass" if chk else "not run")),
        "rd.cut": dict(done=int(final.exists()), total=1,
                       detail=(f"{final.name} {final.stat().st_size / 1e6:.0f} MB"
                               + (f" + {clean.name}" if clean.exists() else "")) if final.exists() else "not cut"),
        "outputs": [str(p) for p in (final, clean, raw / "contact.jpg", raw / "faces.jpg") if p.exists()],
    }


def probe_clipjob(job: str) -> dict:
    j = Path(job)
    prep = (j / "for_claude.md").exists()
    picks = 0
    if (j / "clips.json").exists():
        try:
            c = json.loads((j / "clips.json").read_text(encoding="utf-8"))
            picks = len(c["shorts"] if isinstance(c, dict) else c)
        except (OSError, json.JSONDecodeError, KeyError):
            picks = 0
    rendered = {f: len(list((j / "out" / f).glob("clip_*.mp4"))) if (j / "out" / f).exists() else 0
                for f in ("landscape", "vertical")}
    plan = {}
    if (j / "out" / "plan.json").exists():  # written by clipper.py render: the formats it is making
        try:
            plan = json.loads((j / "out" / "plan.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            plan = {}
    fmts = plan.get("formats") or [f for f, n in rendered.items() if n] or ["landscape", "vertical"]
    rendered = {f: rendered.get(f, 0) for f in fmts}
    total = picks * len(fmts)
    done = sum(rendered[f] for f in fmts)
    src = json.loads((j / "source.json").read_text(encoding="utf-8")) if (j / "source.json").exists() else {}
    outs = [str(j / "out" / f) for f, n in rendered.items() if n]
    return {
        "clip.prep": dict(done=int(prep), total=1, detail=f"{src.get('duration', 0):.0f} s transcribed" if prep else "waiting"),
        "clip.pick": dict(done=int(picks > 0), total=1, detail=f"{picks} clips picked" if picks else "waiting for Claude"),
        "clip.render": dict(done=done, total=max(total, 1),
                            detail=" · ".join(f"{f} {n}/{picks}" for f, n in rendered.items()) if picks else "waiting"),
        "clip.all": dict(done=(int(prep) + int(picks > 0) + done), total=2 + max(total, 1),
                         detail=f"prep {'✔' if prep else '·'} · {picks} picked · "
                                + " · ".join(f"{f} {n}/{picks}" for f, n in rendered.items())),
        "outputs": outs + ([str(j / "out" / "captions.txt")] if (j / "out" / "captions.txt").exists() else []),
    }


def probe_selfcast(session: str | None) -> dict:
    lib = REPO / "selfcast" / "me" / "library" / "sessions"
    mfs = sorted(lib.glob("*/manifest.json")) if lib.exists() else []
    if session:
        mfs = [p for p in mfs if p.parent.name == session] or mfs
    if not mfs:
        return {"sc.capture": dict(done=0, total=1, detail="no capture session yet (selfcast\\capture\\run.cmd)")}
    m = json.loads(mfs[-1].read_text(encoding="utf-8"))
    steps = m.get("steps", {})
    done = sum(1 for s in steps.values() if s.get("done") or s.get("skipped"))
    kept = sum(1 for s in steps.values() for t in s.get("takes", []) if t.get("kept"))
    total = m.get("total_steps") or max(done, 1)
    return {"sc.capture": dict(done=done, total=total,
                               detail=f"{m['id']} · {kept} takes kept · light {m.get('current_lighting') or '—'}")}


def probe_system() -> dict:
    out: dict = {}
    try:
        q = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw",
                            "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=3).stdout.strip()
        u, mu, mt, t, p = [x.strip() for x in q.split(",")]
        out["gpu"] = f"{u}% · {int(mu) / 1024:.1f}/{int(mt) / 1024:.0f} GB · {t} °C · {float(p):.0f} W"
        out["gpu_hot"] = int(t) >= 83
    except Exception:  # noqa: BLE001
        out["gpu"] = "nvidia-smi unavailable"
    try:
        with urllib.request.urlopen("http://127.0.0.1:8188/queue", timeout=0.6) as r:
            q = json.loads(r.read())
        out["comfy"] = f"up · running {len(q.get('queue_running', []))} · queued {len(q.get('queue_pending', []))}"
    except Exception:  # noqa: BLE001
        out["comfy"] = "not running (starts on demand)"
    for d in ("C:\\", "D:\\"):
        try:
            out[f"disk_{d[0]}"] = f"{shutil.disk_usage(d).free / 1e9:.0f} GB free"
        except OSError:
            pass
    return out


def probe(run: dict) -> dict:
    """All live numbers for a run, keyed by probe name."""
    data: dict = {"outputs": []}
    links = run.get("links", {})
    try:
        if links.get("episode"):
            d = probe_realdrama(links["episode"])
            data["outputs"] += d.pop("outputs", [])
            data.update(d)
    except Exception as e:  # noqa: BLE001
        data["probe_error"] = f"episode: {e}"
    try:
        if links.get("clipjob"):
            d = probe_clipjob(links["clipjob"])
            data["outputs"] += d.pop("outputs", [])
            data.update(d)
    except Exception as e:  # noqa: BLE001
        data["probe_error"] = f"clipjob: {e}"
    if run.get("kind") == "vlog" or links.get("selfcast"):
        data.update(probe_selfcast(links.get("selfcast")))
    return data


def merged_stages(run: dict, live: dict) -> list[dict]:
    """Manual stage state from run.json, with live numbers on top. Approvals come from run['approvals']."""
    out = []
    waiting = {a["key"] for a in run.get("approvals", []) if a.get("status") == "waiting"}
    approved = {a["key"] for a in run.get("approvals", []) if a.get("status") == "approved"}
    for s in run["stages"]:
        s = dict(s)
        p = s.get("probe")
        if p == "approval":
            s["status"] = "waiting" if s["key"] in waiting else "done" if s["key"] in approved else s["status"]
        elif p and p in live:
            n = live[p]
            s.update(done=n["done"], total=n["total"], detail=n.get("detail", ""), eta=n.get("eta"))
            if s["status"] not in ("failed", "skipped"):
                if n["total"] and n["done"] >= n["total"]:
                    s["status"] = "done"
                elif n["done"] > 0 or n.get("active"):
                    s["status"] = "running" if s["status"] != "done" or n.get("soft") else s["status"]
        out.append(s)
    return out


def fmt_dur(sec: float | None) -> str:
    if not sec:
        return "—"
    sec = int(sec)
    h, m = divmod(sec // 60, 60)
    return f"{h}h{m:02d}m" if h else f"{m}m{sec % 60:02d}s"
