"""Build (fight sim + sound), render, finish every Weapon Wars video; writes posts.csv.

    $env:WARS_RAW='D:\\weapon-wars-raw'; python -u weapon-wars/batch.py all | Tee-Object weapon-wars/out/batch1.log
    python weapon-wars/batch.py w01-wars-d3            # just this one
    python weapon-wars/batch.py all --rebuild          # redo the seed searches
    python weapon-wars/batch.py all --redo             # re-render finished videos
    python weapon-wars/progress.py                     # live progress screen (follows out/batch*.log)

Finished videos land in out/videos/<id>.mp4.
"""

from __future__ import annotations

import argparse
import csv
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "engine"))
from common import DATA, MOTION, OUT, all_specs, load_spec  # noqa: E402
from finish import finish  # noqa: E402


def build_one(vid: str, rebuild: bool) -> str:
    if (DATA / f"{vid}.json").exists() and not rebuild:
        return f"kept {vid}"
    import battle
    t0 = time.time()
    battle.build(load_spec(vid))
    return f"built {vid} in {time.time() - t0:.0f}s"


def posts(specs):
    rows = []
    for s in sorted(specs, key=lambda s: s["day"]):
        import json
        d = json.loads((DATA / f"{s['id']}.json").read_text(encoding="utf-8")) if (DATA / f"{s['id']}.json").exists() else None
        fight = f"{d['names'][0]} vs {d['names'][1]}" if d else ""
        rows.append({"post": len(rows) + 1, "heading": f"{s['series']} | Day {s['day']}", "fight": fight, "caption": s["caption"],
                     "hashtags": s["hashtags"], "file": f"out\\videos\\{s['id']}.mp4", "posted": ""})
    with open(ROOT / "posts.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"posts.csv: {len(rows)} rows")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--rebuild", action="store_true")
    ap.add_argument("--redo", action="store_true")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    specs = all_specs()
    ids = sorted((s["id"] for s in specs), key=lambda v: int(v.rsplit("d", 1)[1])) if a.ids in ([], ["all"]) else a.ids
    t0 = time.time()
    failed = []
    with ProcessPoolExecutor(a.jobs) as pool:
        futs = {pool.submit(build_one, v, a.rebuild): v for v in ids}
        for fu in as_completed(futs):
            try:
                print(fu.result(), flush=True)
            except BaseException as e:  # noqa: BLE001
                failed.append(futs[fu])
                print(f"skipped {futs[fu]} (build: {type(e).__name__}: {e})", flush=True)
    ids = [v for v in ids if v not in failed]
    print(f"built {len(ids)} in {time.time() - t0:.0f}s", flush=True)
    todo = [v for v in ids if a.redo or not (OUT / "videos" / f"{v}.mp4").exists()]
    print(f"plan: {' '.join(todo)}", flush=True)
    if todo:
        fpool = ThreadPoolExecutor(2)
        futs = []
        proc = subprocess.Popen(["node", "scripts/render.mjs", *todo], cwd=MOTION, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", shell=True)
        for line in proc.stdout:
            line = line.rstrip()
            if line.startswith("rendered "):
                print(line, flush=True)
                vid = line.split()[1]
                futs.append((vid, fpool.submit(finish, vid)))
            elif "error" in line.lower() or line.startswith("retry"):
                print(line, flush=True)
        proc.wait()
        for vid, fu in futs:
            fu.result()
        fpool.shutdown()
        if proc.returncode:
            raise SystemExit(f"FAILED at render (exit {proc.returncode}); see the lines above")
    posts(specs)
    print(f"done: {len(todo)} rendered and finished in {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
