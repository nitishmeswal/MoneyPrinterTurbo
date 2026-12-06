"""Studio viewer: a live terminal dashboard of the whole video pipeline, so the founder can check progress any time
without asking Claude. Reads studio/runs/<id>/run.json (updated by Claude) and probes the real files on disk.

  studio\\view.cmd                       opens it in its own window (latest run)
  .venv\\Scripts\\python.exe studio\\view.py [run id] [--once]
Keys: [a] approve what is waiting · [o] open it · [f] open the output folder · [n]/[p] next/previous run · [q] quit
"""
from __future__ import annotations

import os
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
from rich import box  # noqa: E402
from rich.console import Console, Group  # noqa: E402
from rich.layout import Layout  # noqa: E402
from rich.live import Live  # noqa: E402
from rich.panel import Panel  # noqa: E402
from rich.table import Table  # noqa: E402
from rich.text import Text  # noqa: E402

COLOR = {"done": "green", "running": "cyan", "waiting": "bold yellow", "failed": "red", "pending": "grey50",
         "skipped": "grey50"}


def bar(frac: float, width: int = 18) -> Text:
    frac = max(0.0, min(1.0, frac))
    full = int(round(frac * width))
    t = Text("█" * full, style="cyan")
    t.append("░" * (width - full), style="grey35")
    t.append(f" {frac * 100:3.0f}%", style="bold")
    return t


def elapsed(iso: str) -> str:
    try:
        return core.fmt_dur((datetime.now() - datetime.fromisoformat(iso)).total_seconds())
    except ValueError:
        return "—"


def render(run: dict, live: dict, sysinfo: dict, idx: int, count: int) -> Layout:
    stages = core.merged_stages(run, live)
    fracs = []
    for s in stages:
        if s["status"] in ("done", "skipped"):
            fracs.append(1.0)
        elif s.get("total"):
            fracs.append(s.get("done", 0) / s["total"])
        else:
            fracs.append(0.5 if s["status"] in ("running", "waiting") else 0.0)
    overall = sum(fracs) / len(fracs) if fracs else 0
    eta = sum(s.get("eta") or 0 for s in stages if s["status"] != "done")
    waiting = [a for a in run.get("approvals", []) if a.get("status") == "waiting"]
    current = next((s for s in stages if s["status"] in ("running", "waiting")), None)

    # header
    h = Table.grid(expand=True)
    h.add_column(ratio=3)
    h.add_column(ratio=2, justify="right")
    title = Text(f" {run['title']}", style="bold white", no_wrap=True, overflow="ellipsis")
    title.append(f"   {run['kind']}", style="magenta")
    if live.get("title"):
        title.append(f"   {live['title']}", style="grey70")
    state = "WAITING FOR YOU" if waiting else run["status"].upper()
    h.add_row(title, Text(f"{state}  ·  run {idx + 1}/{count}", style="bold yellow" if waiting else "bold green"))
    h.add_row(Text(f" Brief: {run.get('brief') or '—'}", style="grey85", overflow="ellipsis", no_wrap=True),
              Text(f"started {run['created'][11:16]} · elapsed {elapsed(run['created'])} · ETA {core.fmt_dur(eta)}"))
    h.add_row(Text(" Deliver: " + (" · ".join(run.get("deliverables") or []) or "—"), style="grey70"), bar(overall, 24))
    if live.get("shots"):
        h.add_row(Text(f" {live['shots']} shots · {live['words']} words of dialogue", style="grey50"), Text(""))

    # stages
    t = Table(box=box.SIMPLE_HEAD, expand=True, show_edge=False)
    t.add_column("", width=2)
    t.add_column("Stage", min_width=34, no_wrap=True)
    t.add_column("Progress", width=16, no_wrap=True)
    t.add_column("Detail", ratio=1, overflow="fold")
    for s in stages:
        st = s["status"]
        frac = (s.get("done", 0) / s["total"]) if s.get("total") else (1.0 if st == "done" else 0.0)
        prog = bar(frac, 10) if (s.get("total") or st == "done") else Text("")
        detail = Text(f"{s.get('done', 0)}/{s['total']}  " if s.get("total") else "", style="bold")
        detail.append(s.get("detail") or s.get("note") or "", style="grey85" if st != "pending" else "grey50")
        t.add_row(Text(core.ICON.get(st, "?"), style=COLOR.get(st, "")), Text(s["title"], style=COLOR.get(st, "")),
                  prog, detail)

    # waiting for you
    if waiting:
        wt = Text()
        for a in waiting:
            wt.append(f"▶ {a['title']}\n", style="bold yellow")
            for p in a.get("paths", [])[:6]:
                wt.append(f"   {p}\n", style="white")
            wt.append(f"   asked {a.get('asked', '')[11:16]}\n", style="grey50")
        wt.append("[a] approve   [o] open   or tell Claude what to change", style="bold")
        wait_panel = Panel(wt, title="Waiting for you", border_style="yellow")
    else:
        wait_panel = Panel(Text("Nothing. Claude is working.", style="grey50"), title="Waiting for you", border_style="grey35")

    # now (events)
    ev = Text()
    if current:
        ev.append(f"Now: {current['title']}", style="bold cyan")
        if current.get("detail"):
            ev.append(f" — {current['detail']}", style="cyan")
        ev.append("\n")
    for e in run.get("events", [])[-9:][::-1]:
        ev.append(f"{e['at'][11:16]}  ", style="grey50")
        ev.append(e["text"] + "\n", style="yellow" if "WAITING" in e["text"] else "white")
    if live.get("probe_error"):
        ev.append(f"probe: {live['probe_error']}\n", style="red")

    # machine
    sm = Text()
    sm.append("GPU     ", style="grey50")
    sm.append(sysinfo.get("gpu", "") + "\n", style="red" if sysinfo.get("gpu_hot") else "white")
    sm.append("ComfyUI ", style="grey50")
    sm.append(sysinfo.get("comfy", "") + "\n")
    sm.append("Disk    ", style="grey50")
    sm.append(" · ".join(f"{k[-1]}: {v}" for k, v in sysinfo.items() if k.startswith("disk_")))

    # outputs
    outs = [o["path"] + (f"  ({o['label']})" if o.get("label") else "") for o in run.get("outputs", [])]
    outs += [p for p in live.get("outputs", []) if p not in outs]
    ot = Text("\n".join(outs[-8:]) if outs else "none yet", style="white" if outs else "grey50")
    keys = Text("[a] approve  [o] open waiting item  [f] open output folder  [n]/[p] next/prev run  [q] quit",
                style="grey62")

    lay = Layout()
    lay.split_column(Layout(Panel(h, border_style="magenta", title="STUDIO"), size=7), Layout(name="body"),
                     Layout(Panel(Group(ot, keys), title="Outputs", border_style="grey35"), size=min(12, 4 + len(outs[-8:]))))
    lay["body"].split_row(Layout(Panel(t, title="Pipeline", border_style="cyan"), ratio=7), Layout(name="side", ratio=4))
    lay["side"].split_column(Layout(wait_panel, ratio=2), Layout(Panel(ev, title="Activity", border_style="grey35"), ratio=3),
                             Layout(Panel(sm, title="Machine", border_style="grey35"), size=5))
    return lay


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    once = "--once" in sys.argv
    console = Console(width=150 if once else None, height=44 if once else None)
    runs = core.all_runs()
    if not runs:
        console.print("No runs yet. Claude creates one when a production starts (studio/run.py new ...).")
        return
    idx = next((i for i, r in enumerate(runs) if r["id"] == args[0]), 0) if args else 0
    sysinfo, sys_at = core.probe_system(), time.time()

    def frame():
        nonlocal sysinfo, sys_at
        run = core.load(runs[idx]["id"])
        if time.time() - sys_at > 4:
            sysinfo, sys_at = core.probe_system(), time.time()
        return run, render(run, core.probe(run), sysinfo, idx, len(runs))

    if once:
        console.print(frame()[1])
        return
    import msvcrt

    with Live(frame()[1], console=console, screen=True, refresh_per_second=2) as lv:
        while True:
            t0 = time.time()
            while time.time() - t0 < 1.5:
                if msvcrt.kbhit():
                    k = msvcrt.getwch().lower()
                    run = core.load(runs[idx]["id"])
                    waiting = [a for a in run.get("approvals", []) if a.get("status") == "waiting"]
                    if k == "q":
                        return
                    if k in "np":
                        runs[:] = core.all_runs()
                        idx = (idx + (1 if k == "n" else -1)) % len(runs)
                    elif k == "a" and waiting:
                        a = waiting[0]
                        a.update(status="approved", note="approved in the viewer", answered=core.now())
                        core.stage(run, a["key"])["status"] = "done"
                        core.event(run, f"APPROVED in viewer: {a['title']}")
                        core.save(run)
                    elif k == "o" and waiting and waiting[0].get("paths"):
                        os.startfile(waiting[0]["paths"][0])  # noqa: S606
                    elif k == "f":
                        live = core.probe(run)
                        outs = [o["path"] for o in run.get("outputs", [])] + live.get("outputs", [])
                        if outs:
                            p = Path(outs[-1])
                            os.startfile(p if p.is_dir() else p.parent)  # noqa: S606
                    break
                time.sleep(0.05)
            lv.update(frame()[1])


if __name__ == "__main__":
    main()
