"""Reads an episode file (episodes/eNN.txt) into a list of events, and pre-fetches every voice line.

  python spare/engine/script.py info  e01     word count and rough running time
  python spare/engine/script.py voice e01     download all lines into the cache (safe to re-run)
"""

from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import CAST  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ep_path(ep):
    return os.path.join(ROOT, "episodes", f"{ep}.txt")


LINE = re.compile(r"^([a-z0-9_]+)(?:/([a-z]+))?:\s*(.+)$")


def parse(ep):
    """-> dict(title, num, bg{key:prompt}, ins{key:prompt}, guests{name:dict}, events[list of dict])"""
    out = dict(ep=ep, title=ep, num=0, bg={}, ins={}, stk={}, guests={}, events=[])
    ev = out["events"]
    src = []
    for name in ("common", ep):
        if os.path.exists(ep_path(name)):
            with open(ep_path(name), encoding="utf-8-sig") as f:
                src += f.readlines()
    if True:
        for n, raw in enumerate(src, 1):
            s = raw.strip()
            if not s or s.startswith("#") or s.startswith("=="):
                continue
            if s.startswith("TITLE "):
                out["title"] = s[6:].strip()
            elif s.startswith("NUM "):
                out["num"] = int(s[4:])
            elif s.startswith("BG "):
                k, p = s[3:].split(":", 1)
                out["bg"][k.strip()] = p.strip()
            elif s.startswith("INS "):
                k, p = s[4:].split(":", 1)
                out["ins"][k.strip()] = p.strip()
            elif s.startswith("STK "):
                k, p = s[4:].split(":", 1)
                out["stk"][k.strip()] = p.strip()
            elif s.startswith("GUEST "):
                name, voice, rate, pitch, look = [x.strip() for x in s[6:].split("|", 4)]
                out["guests"][name] = dict(voice=voice, rate=rate, pitch=pitch, look=look, h=0.6)
            elif s.startswith("@"):
                p = s[1:].split()
                ev.append(dict(k="scene", bg=p[0], mood=p[1] if len(p) > 1 else "="))
            elif s.startswith("+"):
                ev.append(dict(k="cast", who=[_place(x) for x in s[1:].split()]))
            elif s.startswith("["):
                body = s[1:-1].strip() if s.endswith("]") else s[1:].strip()
                cmd, _, arg = body.partition(" ")
                arg = arg.strip()
                if cmd == "enter":
                    ev.append(dict(k="enter", who=_place(arg)))
                elif cmd == "exit":
                    ev.append(dict(k="exit", name=arg))
                elif cmd == "sfx":
                    ev.append(dict(k="sfx", name=arg))
                elif cmd in ("beat", "hold"):
                    ev.append(dict(k="beat", d=float(arg or 1)))
                elif cmd == "ins":
                    a = arg.split()
                    ev.append(dict(k="ins", key=a[0], d=float(a[1]) if len(a) > 1 else 3.0))
                elif cmd.startswith("screen"):
                    d = float(cmd.split(":")[1]) if ":" in cmd else 3.2
                    ev.append(dict(k="screen", rows=[x.strip() for x in arg.split("|")], d=d))
                elif cmd == "memory":                        # [memory key secs | caption]
                    head, _, cap = arg.partition("|")
                    a = head.split()
                    ev.append(dict(k="memory", key=a[0], d=float(a[1]) if len(a) > 1 else 3.2,
                                   cap=cap.strip() or "NOT YOUR MEMORY"))
                elif cmd == "zine":                          # [zine big words | small print]
                    big, _, small = arg.partition("|")
                    ev.append(dict(k="zine", big=big.strip(), small=small.strip(), d=2.6))
                elif cmd == "parts":                         # [parts heading | row | row]
                    ev.append(dict(k="parts", rows=[x.strip() for x in arg.split("|")], d=3.2))
                elif cmd == "red":
                    ev.append(dict(k="red"))
                elif cmd == "card":
                    ev.append(dict(k="card", text=arg, d=2.2))
                elif cmd == "title":
                    ev.append(dict(k="title", d=4.6))
                elif cmd == "music":
                    ev.append(dict(k="music", mood=arg))
                elif cmd == "end":
                    ev.append(dict(k="end", d=4.2))
                else:
                    raise SystemExit(f"{ep}:{n}: unknown command {s}")
            else:
                m = LINE.match(s)
                if not m:
                    raise SystemExit(f"{ep}:{n}: cannot read: {s}")
                ev.append(dict(k="say", who=m.group(1), pose=m.group(2) or "neutral", text=m.group(3).strip()))
    return out


def _place(tok):
    name, _, x = tok.partition("@")
    return dict(name=name, x=float(x) if x else 0.5)


def voice_of(script, who):
    v = CAST.get(who) or script["guests"].get(who)
    if v is None:
        raise SystemExit(f"{script['ep']}: no voice for '{who}'")
    return v


def spoken(text):
    """What the voice actually says: no stage quotes that trip the synthesiser."""
    return text.replace("“", '"').replace("”", '"').replace("...", ",")


def lines(script):
    return [(e["who"], e["text"]) for e in script["events"] if e["k"] == "say"]


if __name__ == "__main__":
    cmd, ep = sys.argv[1], sys.argv[2]
    sc = parse(ep)
    ls = lines(sc)
    words = sum(len(t.split()) for _, t in ls)
    extra = sum(e.get("d", 0) for e in sc["events"] if e["k"] in ("beat", "ins", "screen", "card", "title", "end", "memory",
                                                                  "zine", "parts"))
    print(f"{ep} '{sc['title']}': {len(ls)} lines, {words} words, about {(words / 2.62 + len(ls) * 0.12 + extra) / 60:.1f} min")
    for e in sc["events"]:
        if e["k"] == "say":
            voice_of(sc, e["who"])
    if cmd == "voice":
        import sound
        for i, (who, text) in enumerate(ls):
            sound.tts_fetch(spoken(text), voice_of(sc, who))
            if i % 10 == 0:
                print(f"  {i + 1}/{len(ls)}", flush=True)
        print("voices ready", flush=True)
