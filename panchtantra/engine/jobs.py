"""Validate the storybook and write image-generation jobs.

  python panchtantra/engine/jobs.py check            word counts + placeholder check for every story
  python panchtantra/engine/jobs.py job NAME IDS     write D:/panchtantra-raw/jobs/NAME.json for story ids (e.g. s01-s10,y01)
"""

from __future__ import annotations

import json
import os
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from stories import ALL, LONGS, SHORTS  # noqa: E402

RAW = os.environ.get("PANCH_RAW", r"D:\panchtantra-raw")
JOBS = os.path.join(RAW, "jobs")


def expand(spec: str) -> list[str]:
    out = []
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-")
            pre = a[0]
            out += [f"{pre}{i:02d}" for i in range(int(a[1:]), int(b[1:]) + 1)]
        elif part:
            out.append(part)
    return out


def scenes_for(story):
    shape = "portrait" if story.kind == "short" else "landscape"
    base = zlib.crc32(story.id.encode()) % 100000
    rows = []
    for i in range(len(story.scenes)):
        rows.append(dict(job=story.id, id=f"sc{i + 1:02d}", prompt=story.prompt(i), shape=shape, seed=base + i * 31,
                         check=story.scenes[i][0].format(**{k: k for k in story.chars}).replace("{", "")))
    return rows


def check():
    bad = 0
    for st in SHORTS + LONGS:
        for i in range(len(st.scenes)):
            try:
                st.prompt(i)
            except ValueError as e:
                print("ERROR", e)
                bad += 1
        w = st.words()
        flag = ""
        if st.kind == "short" and not (115 <= w <= 165):
            flag = "  <-- length"
        if st.kind == "long" and not (560 <= w <= 820):
            flag = "  <-- length"
        print(f"{st.id} {len(st.scenes):2d} scenes {w:4d} words  {st.title}{flag}")
    print(f"{len(SHORTS)} shorts, {len(LONGS)} long tellings, {bad} errors")
    return bad


def pass2():
    """Scenes listed in need2.txt (one key per line, e.g. s09__sc06) get a 2-candidate job."""
    keys = [k.strip() for k in open(os.path.join(RAW, "need2.txt")).read().split() if k.strip()]
    rows = []
    for k in dict.fromkeys(keys):
        sid, sc = k.split("__")
        rows += [r for r in scenes_for(ALL[sid]) if r["id"] == sc]
    path = os.path.join(JOBS, "pass2.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dict(name="pass2", candidates=2, scenes=rows), f, indent=1)
    print(path, len(rows), "scenes")


if __name__ == "__main__":
    if sys.argv[1] == "pass2":
        pass2()
        sys.exit(0)
    if sys.argv[1] == "check":
        sys.exit(1 if check() else 0)
    name, ids = sys.argv[2], expand(sys.argv[3])
    rows = [r for sid in ids for r in scenes_for(ALL[sid])]
    os.makedirs(JOBS, exist_ok=True)
    path = os.path.join(JOBS, name + ".json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dict(name=name, candidates=int(os.environ.get("CANDS", 2)), scenes=rows), f, indent=1)
    print(path, len(rows), "scenes")
