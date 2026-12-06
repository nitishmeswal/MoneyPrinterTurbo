"""Build data + sound, render, finish, for many viral shorts.

    python -u viral-shorts/batch.py all | Tee-Object viral-shorts/out/batch1.log    # everything not finished yet
    python -u viral-shorts/batch.py play                                             # all interactive (i..)
    python -u viral-shorts/batch.py mech                                             # all physics (p..)
    python -u viral-shorts/batch.py i04-reaction-d1 p03-press-d2                     # just these
    python viral-shorts/batch.py all --rebuild     # redo seed searches / designs
    python viral-shorts/batch.py all --redo        # re-render + re-finish finished videos
    python viral-shorts/batch.py --posts           # only rewrite posts.csv

Finished videos land in out/<play|mech>/<id>.mp4. progress.py reads this script's log.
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
    spec = load_spec(vid)
    if (DATA / f"{vid}.json").exists() and not rebuild:
        return f"kept {vid}"
    t0 = time.time()
    if spec["engine"] == "play":
        import play
        play.build(spec)
    elif spec["engine"] == "breaker":
        import breaker
        breaker.build(spec)
    elif spec["engine"] == "cups":
        import cups
        cups.build(spec)
    elif spec["engine"] == "spin":
        import spin
        spin.build(spec)
    elif spec["engine"] == "pixel":
        import pixel
        pixel.build(spec)
    elif spec["engine"] == "rings":
        import rings
        rings.build(spec)
    else:
        import mech
        mech.build(spec)
    return f"built {vid} in {time.time() - t0:.0f}s"


def posts(specs: list[dict]):
    rank = {"mech": 0, "play": 1, "breaker": 2, "cups": 3, "spin": 4, "pixel": 5, "rings": 6}  # new series go to the end, old post numbers stay
    order = list(dict.fromkeys(s["idea"] for s in sorted(specs, key=lambda s: rank.get(s["engine"], 9))))
    rows = []
    for idea in order:
        for s in sorted((s for s in specs if s["idea"] == idea), key=lambda s: s["day"]):
            rows.append({"post": len(rows) + 1, "heading": f"{s['series']} | Day {s['day']}", "caption": s["caption"], "hashtags": s["hashtags"],
                         "file": str((OUT / s["account"] / f"{s['id']}.mp4").relative_to(ROOT)), "posted": ""})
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
    ap.add_argument("--posts", action="store_true")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    specs = all_specs()
    if a.posts:
        posts(specs)
        return
    if a.ids in (["all"], ["play"], ["mech"], ["breaker"], ["cups"], ["spin"], ["pixel"]):
        ids = [s["id"] for s in specs if a.ids[0] == "all" or s["engine"] == a.ids[0]]
    else:
        ids = a.ids
    ids.sort()
    t0 = time.time()
    failed = []
    with ProcessPoolExecutor(a.jobs) as pool:
        futs = {pool.submit(build_one, v, a.rebuild): v for v in ids}
        for fu in as_completed(futs):
            try:
                print(fu.result(), flush=True)
            except BaseException as e:  # noqa: BLE001  (one stubborn video must not stop the batch)
                failed.append(futs[fu])
                print(f"skipped {futs[fu]} (build: {type(e).__name__}: {e})", flush=True)
    ids = [v for v in ids if v not in failed]
    print(f"built {len(ids)} in {time.time() - t0:.0f}s" + (f", skipped {len(failed)}: {' '.join(failed)}" if failed else ""))

    todo = [v for v in ids if a.redo or not (OUT / load_spec(v)["account"] / f"{v}.mp4").exists()]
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
