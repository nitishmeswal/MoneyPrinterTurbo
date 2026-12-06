"""Parse the bible's script DSL into events (shared by voice.py and kit.py)."""
import hashlib
import os
import re

import bible

RAW = r"D:\whatif-raw"
REACTS = {"laugh": "laugh", "laugh big": "laugh_big", "laugh small": "laugh_small", "ooh": "ooh", "aww": "aww",
          "gasp": "gasp"}


def base(name):
    return name.split("_")[0]


def parse(eid):
    ev = []
    n_line = 0
    for raw in bible.EPS[eid].strip().splitlines():
        s = raw.strip()
        if not s:
            continue
        if s.startswith("@"):
            parts = s[1:].split()
            cast = []
            for c in parts[1:]:
                who, pos = c.rsplit(":", 1)
                nm, _, pose = who.partition("/")
                cast.append((nm, pose or None, pos))
            ev.append({"t": "shot", "kind": "set", "set": parts[0], "cast": cast})
        elif s.startswith("+"):
            ev.append({"t": "prop", "name": s[1:].strip()})
        elif s.startswith("["):
            body = s.strip("[]").strip()
            if body in REACTS:
                ev.append({"t": "react", "kind": REACTS[body]})
            elif body.startswith("look "):
                ev.append({"t": "look", "who": body[5:].strip()})
            elif body.startswith("zoom "):
                ev.append({"t": "zoom", "who": body[5:].strip()})
            elif body.startswith("stamp "):
                ev.append({"t": "stamp", "text": body[6:].strip()})
            elif body.startswith("beat"):
                ev.append({"t": "beat", "s": float(body.split()[1])})
            else:
                raise ValueError(f"{eid}: unknown cue {s}")
        else:
            head, text = s.split(":", 1)
            head, text = head.strip(), text.strip()
            mode = "say"
            if head == "vo":
                mode, head = "vo", "dexter"
            elif head.startswith("th "):
                mode, head = "th", head[3:].strip()
            elif head.startswith("close "):
                mode, head = "close", head[6:].strip()
            who, _, pose = head.partition("/")
            n_line += 1
            ev.append({"t": "line", "mode": mode, "who": who, "pose": pose or None, "text": text, "k": n_line})
    return ev


def speech(text):
    """(text spoken by TTS, has_bleep, caption text)"""
    if "{bleep}" in text:
        pre, post = text.split("{bleep}", 1)
        return pre.rstrip(), True, pre + "#@%!" + post.strip("!")
    return text, False, text


def voice_of(who):
    return bible.VOICES[base(who)]


def line_key(ev):
    v = voice_of(ev["who"])
    return hashlib.sha1((speech(ev["text"])[0] + "|" + "|".join(v)).encode()).hexdigest()[:12]


def line_path(ev):
    return os.path.join(RAW, "tts", line_key(ev) + ".mp3")


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())
