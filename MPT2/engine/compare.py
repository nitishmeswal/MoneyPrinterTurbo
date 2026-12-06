"""Season timing report from the MPT2 trace vs the old pipeline's measured numbers (intime, 2026-11-30).

    .venv\\Scripts\\python.exe MPT2\\engine\\compare.py turbotoli
"""
import json
import os
import re
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(ROOT)


def old_pipeline():
    """intime run.log: 'eNN clips X min' lines + clip counts on D:."""
    log = os.path.join(REPO, "realdrama", "series", "intime", "run.log")
    rows = []
    for line in open(log, encoding="utf-8", errors="replace"):
        mm = re.search(r"(e\d\d) clips ([\d.]+) min", line)
        if mm:
            ep, mins = mm.group(1), float(mm.group(2))
            d = rf"D:\intime-raw\rd\intime-{ep}\clips"
            n = len([f for f in os.listdir(d) if f.endswith(".mp4")]) if os.path.isdir(d) else 0
            if n:
                rows.append((ep, n, mins))
    return rows


def main(show):
    rows = [json.loads(l) for l in open(os.path.join(ROOT, "runs", show, "trace.jsonl"), encoding="utf-8") if l.strip()]
    rows = [r for r in rows if r.get("ok") and "stage" in r]
    since = datetime.fromisoformat(open(os.path.join(ROOT, "runs", show, "stills_v3_start.txt")).read().strip()[:19])
    rows = [r for r in rows if datetime.strptime(r["ts"], "%Y-%m-%d %H:%M:%S") >= since]
    agg = {}
    for r in rows:
        a = agg.setdefault(r["stage"], [0, 0.0])
        a[0] += 1
        a[1] += r["sec"]
    print(f"MPT2 season run ({show}) since {since:%H:%M}:")
    for k, (n, s) in agg.items():
        print(f"  {k:12s} {n:4d} x  {s / 60:7.1f} min   ({s / max(n, 1):5.1f} s each)")
    clips = min(agg.get("stage1", [0])[0], agg.get("stage2", [0])[0]) or agg.get("stage1", [0])[0]
    gpu = sum(agg.get(k, [0, 0])[1] for k in ("still", "encode_all", "stage1", "stage2"))
    per_clip = (agg.get("stage1", [0, 0])[1] / max(1, agg.get("stage1", [1])[0]) +
                agg.get("stage2", [0, 0])[1] / max(1, agg.get("stage2", [1])[0]))
    print(f"  GPU total (stills+encode+stage1+stage2): {gpu / 3600:.2f} h  | per clip (s1+s2): {per_clip:.0f} s")
    old = old_pipeline()
    if old:
        n = sum(r[1] for r in old)
        mins = sum(r[2] for r in old)
        op = mins * 60 / n
        print(f"\nOld pipeline (intime, cu128, after its restart fix): {n} clips in {mins:.0f} min = {op:.0f} s per clip")
        for ep, k, m in old:
            print(f"  {ep}: {k} clips  {m:.1f} min")
        if per_clip:
            print(f"\nSpeed-up per clip: {op / per_clip:.1f}x  | same {clips} clips on the old pipeline: "
                  f"{clips * op / 3600:.1f} h vs {clips * per_clip / 3600:.1f} h now")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "turbotoli")
