"""Update a studio run (Claude calls this while producing; the founder watches studio\\view.cmd).

  run.py new --kind webseries|vlog|clips --title "POWER LEVEL: 4 ep03" --brief "..." \\
             [--deliver "episode 16:9"] [--deliver "landscape clips"] [--deliver "vertical shorts"] \\
             [--episode powerlevel4.ep03] [--clipjob openshorts-local\\jobs\\...] [--selfcast <session id>]
  run.py link    <id|latest> [--episode ...] [--clipjob ...] [--selfcast ...]
  run.py stage   <id|latest> <stage> pending|running|done|failed|skipped [--note "..."]
  run.py event   <id|latest> "what is happening now"
  run.py wait    <id|latest> <stage> "what to look at" <path> [<path> ...]     # asks the founder for approval
  run.py approve <id|latest> <stage> [--note "..."]        (also: the viewer's [a] key)
  run.py changes <id|latest> <stage> --note "what to change"
  run.py output  <id|latest> <path> [--label "..."]
  run.py finish  <id|latest>
  run.py show    <id|latest>                               # JSON incl. approvals (Claude reads this to resume)
  run.py list
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402


def _rid(x: str) -> str:
    if x == "latest":
        runs = core.all_runs()
        if not runs:
            sys.exit("no runs yet")
        return runs[0]["id"]
    return x


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("--kind", required=True, choices=list(core.TEMPLATES))
    n.add_argument("--title", required=True)
    n.add_argument("--brief", default="")
    n.add_argument("--deliver", action="append", default=[])
    for p in (n, sub.add_parser("link")):
        if p is not n:
            p.add_argument("id")
        p.add_argument("--episode")
        p.add_argument("--clipjob")
        p.add_argument("--selfcast")
    s = sub.add_parser("stage")
    s.add_argument("id")
    s.add_argument("stage")
    s.add_argument("status", choices=list(core.ICON))
    s.add_argument("--note", default=None)
    e = sub.add_parser("event")
    e.add_argument("id")
    e.add_argument("text")
    w = sub.add_parser("wait")
    w.add_argument("id")
    w.add_argument("stage")
    w.add_argument("title")
    w.add_argument("paths", nargs="*")
    for name in ("approve", "changes"):
        a = sub.add_parser(name)
        a.add_argument("id")
        a.add_argument("stage")
        a.add_argument("--note", default="")
    o = sub.add_parser("output")
    o.add_argument("id")
    o.add_argument("path")
    o.add_argument("--label", default="")
    for name in ("finish", "show"):
        sub.add_parser(name).add_argument("id")
    sub.add_parser("list")
    a = ap.parse_args()

    if a.cmd == "list":
        for r in core.all_runs():
            waiting = [x["key"] for x in r.get("approvals", []) if x.get("status") == "waiting"]
            print(f"{r['id']}  {r['kind']:9} {r['status']:8} {r['title']}" + (f"  WAITING: {', '.join(waiting)}" if waiting else ""))
        return
    if a.cmd == "new":
        links = {k: v for k, v in (("episode", a.episode), ("clipjob", a.clipjob), ("selfcast", a.selfcast)) if v}
        if links.get("clipjob"):
            links["clipjob"] = str(Path(links["clipjob"]).resolve())
        r = core.new_run(a.kind, a.title, a.brief, a.deliver, links)
        print(r["id"])
        return

    run = core.load(_rid(a.id))
    if a.cmd == "show":
        print(json.dumps(run, indent=1, ensure_ascii=False))
        return
    if a.cmd == "link":
        for k in ("episode", "clipjob", "selfcast"):
            v = getattr(a, k)
            if v:
                run["links"][k] = str(Path(v).resolve()) if k == "clipjob" else v
        core.event(run, "linked " + ", ".join(f"{k}={v}" for k, v in run["links"].items()))
    elif a.cmd == "stage":
        st = core.stage(run, a.stage)
        st["status"] = a.status
        if a.note is not None:
            st["note"] = a.note
        core.event(run, f"{st['title']}: {a.status}" + (f" ({a.note})" if a.note else ""))
    elif a.cmd == "event":
        core.event(run, a.text)
    elif a.cmd == "wait":
        st = core.stage(run, a.stage)
        st["status"] = "waiting"
        run["approvals"] = [x for x in run["approvals"] if x["key"] != a.stage]
        run["approvals"].append({"key": a.stage, "title": a.title, "paths": [str(Path(p).resolve()) for p in a.paths],
                                 "status": "waiting", "asked": core.now(), "note": ""})
        core.event(run, f"WAITING FOR YOU: {a.title}")
    elif a.cmd in ("approve", "changes"):
        for x in run["approvals"]:
            if x["key"] == a.stage:
                x.update(status="approved" if a.cmd == "approve" else "changes", note=a.note, answered=core.now())
        st = core.stage(run, a.stage)
        st["status"] = "done" if a.cmd == "approve" else "failed"
        core.event(run, f"{'APPROVED' if a.cmd == 'approve' else 'CHANGES'}: {st['title']}" + (f" ({a.note})" if a.note else ""))
    elif a.cmd == "output":
        run["outputs"].append({"path": str(Path(a.path).resolve()), "label": a.label, "at": core.now()})
        core.event(run, f"output: {a.label or Path(a.path).name}")
    elif a.cmd == "finish":
        run["status"] = "done"
        core.event(run, "Run finished")
    core.save(run)
    print("ok")


if __name__ == "__main__":
    main()
