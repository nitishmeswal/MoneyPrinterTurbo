"""Writes the human-readable storybook (STORYBOOK.md) and posting copy (posts.csv) from the story data.

  python panchtantra/engine/storybook.py
"""

import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from stories import LONGS, SHORTS  # noqa: E402

TAGS = "#panchtantra #panchatantra #storytime #moralstories #kidsstories #childhoodmemories #nostalgia #indianfolktales #bedtimestories #animation"


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def main():
    md = ["# Panchtantra — the storybook", "",
          "Original retellings of the classic Panchatantra fables (public domain, about 2,000 years old), written for "
          "this series. Shorts are 45–60 seconds for Instagram; the long tellings are about 5 minutes for YouTube.", ""]
    md += ["## Instagram shorts (60)", ""]
    for st in SHORTS:
        md += [f"### {st.id.upper()} · {st.title}", "", f"*Hook:* {st.hook}", ""]
        md += [" ".join(st.narration()), "", f"**Moral:** {st.moral}", ""]
    md += ["## YouTube long tellings (12)", ""]
    for st in LONGS:
        md += [f"### {st.id.upper()} · {st.title}", "", f"*{st.intro}*", ""]
        for _, n in st.scenes:
            md += [n, ""]
        md += [f"**Moral:** {st.moral}", ""]
    with open(os.path.join(ROOT, "STORYBOOK.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    rows = []
    for st in SHORTS:
        rows.append(dict(
            id=st.id, platform="instagram", file=f"out/shorts/{st.id}-{slug(st.title)}.mp4", title=st.title,
            caption=f"{st.hook} 🐒🌳\n\n{st.title} — a Panchtantra tale.\n\nMoral: {st.moral}\n\n"
                    f"Which childhood story should we tell next? 👇\n\n{TAGS}"))
    for st in LONGS:
        rows.append(dict(
            id=st.id, platform="youtube", file=f"out/youtube/{st.id}-{slug(st.title)}.mp4",
            title=f"{st.title} | Panchtantra Stories | Moral Story for Kids",
            caption=f"{st.intro}\n\nA gentle, nostalgic retelling of the classic Panchtantra fable, \"{st.title}\".\n\n"
                    f"Moral of the story: {st.moral}\n\nThe Panchatantra is a collection of ancient Indian fables, "
                    f"traditionally credited to the teacher Vishnu Sharma, who told them to three young princes to "
                    f"teach them wisdom.\n\n{TAGS}"))
    with open(os.path.join(ROOT, "posts.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "platform", "file", "title", "caption"])
        w.writeheader()
        w.writerows(rows)
    print("wrote STORYBOOK.md and posts.csv:", len(rows), "posts")


if __name__ == "__main__":
    main()
