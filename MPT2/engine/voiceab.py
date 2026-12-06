"""A/B the spoken-line wording on the SAME shots, seeds and stills (2026-12-01: the user hears "I want an APPLE?"
stress and broken phrasing in Hinglish lines, on both intime and TURBO TOLI).

Hypothesis under test: every voice is described as "speaking Hinglish, Hindi mixed with English words, in a strong
Indian accent" (both shows' _HI). "A strong Indian accent" describes an English speaker, so the model may read the
Hindi with English stress rules. Ellipses inside lines ("... ") may also split a sentence into restarts.
  A  as produced (control: same seed/still/prompt as the delivered clip)
  B  voice = native Hindi speaker, natural everyday Hinglish (accent phrase gone)
  C  B + ellipses inside the spoken line become commas
Each take = stage 1 + stage 2 on cu130, then speechqc.analyse (unprimed Whisper, per-word loudness/pitch).

  .venv\\Scripts\\python.exe MPT2\\engine\\voiceab.py run      # renders (~25 min), then measures + builds the reel
  .venv\\Scripts\\python.exe MPT2\\engine\\voiceab.py measure  # measure + reel only
Output: C:\\AI\\mpt2-raw\\voiceab\\*.mp4, MPT2/runs/voiceab.json, MPT2/out/voiceab_listen.mp4
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "realdrama", "engine"))
sys.path.insert(0, os.path.join(ROOT, "realdrama", "series"))
sys.path.insert(0, os.path.join(ROOT, "MPT2", "shows", "turbotoli"))

RAW = r"C:\AI\mpt2-raw\voiceab"
OLD_HI = "speaking Hinglish, Hindi mixed with English words, in a strong Indian accent"
NATIVE = ("a native Hindi speaker from Delhi talking in natural, fluent everyday Hinglish, "
          "with the normal rhythm and melody of spoken Hindi")
INTIME = [("intime.e08", "s001"), ("intime.e08", "s009"), ("intime.e07", "s010"), ("intime.e01", "s006")]
TURBO = ["p01s09", "p02s01"]


def tests():
    import build
    import render
    import season as m
    out = []
    for epn, sid in INTIME:
        ep = build.Ep(epn)
        s = ep.shot(sid)
        secs = ep.seconds(s)
        wh = ep.clip_size(secs)
        out.append(dict(name=f"{epn.split('.')[1]}_{sid}", still=ep.still_of(s), prompt=ep.av_prompt(s), sec=secs,
                        seed=int(sid[1:]) * 31 + 977 * ep.state.get("reclip", {}).get(sid, 0), w=wh["w"], h=wh["h"],
                        comp=getattr(ep.m, "IMG_COMPRESSION", 10), lines=[t for _, t, _ in s["lines"]]))
    st = render.state("turbotoli")
    sh = dict(render.shots(m, range(1, 11)))
    for sid in TURBO:
        s = sh[sid]
        out.append(dict(name=f"tt_{sid}", still=render.picked_still("turbotoli", sid, st),
                        prompt=render.clip_prompt(m, s, st.get("pv", {}).get(sid, 1)), sec=max(3, min(7, s.sec)),
                        seed=render.clip_seed(st, sid), w=m.W, h=m.H, comp=10,
                        lines=[t.split("||")[0].strip() for _, t, _ in s.lines]))
    return out


def variant(t, v):
    p = t["prompt"]
    assert OLD_HI in p, t["name"]
    if v in "BC":
        p = p.replace(OLD_HI, NATIVE)
    if v == "C":
        for ln in t["lines"]:
            p = p.replace(ln, re.sub(r"\s*(\.\.\.|…)\s*", ", ", ln).strip(", "))
    return p


def run():
    import comfyctl
    import ltx
    from comfyctl import rc
    os.makedirs(RAW, exist_ok=True)
    ts = tests()
    comfyctl.start("cu130")
    for t in ts:
        for v in "ABC":
            rc.encode(variant(t, v))
    rc.encode(rc.LTX_NEG)
    comfyctl.start("cu130", force_restart=True)
    for t in ts:
        for v in "ABC":
            out = os.path.join(RAW, f"{t['name']}_{v}.mp4")
            if os.path.exists(out):
                continue
            p = variant(t, v)
            key = ltx.shot_key(t["still"], p, t["sec"], t["seed"], t["w"], t["h"], 24, 1.0, t["comp"]) + "_cu130"
            ltx.stage1(t["still"], p, key, seconds=t["sec"], seed=t["seed"], w=t["w"], h=t["h"], fps=24,
                       img_compression=t["comp"])
            ltx.stage2(t["still"], p, key, out, seconds=t["sec"], seed=t["seed"], w=t["w"], h=t["h"], fps=24,
                       img_compression=t["comp"])
            print(t["name"], v, "done", flush=True)
    comfyctl.stop()
    json.dump([dict(t, **{v: variant(t, v) for v in "ABC"}) for t in ts],
              open(os.path.join(RAW, "tests.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def measure():
    import numpy as np
    import speechqc
    ts = json.load(open(os.path.join(RAW, "tests.json"), encoding="utf-8"))
    res = {}
    for t in ts:
        want = " ".join(t["lines"])
        for v in "ABC":
            p = os.path.join(RAW, f"{t['name']}_{v}.mp4")
            r = speechqc.analyse(p, want)
            res[f"{t['name']}_{v}"] = r
            print(t["name"], v, r["score_raw"], "spikes", r["spikes"], "breaks", r["breaks"], "extra", r["extra"],
                  "rate", r["rate"], flush=True)
    summ = {}
    for v in "ABC":
        rs = [res[f"{t['name']}_{v}"] for t in ts]
        summ[v] = dict(score_raw=round(float(np.mean([r["score_raw"] for r in rs])), 2),
                       spikes=sum(len(r["spikes"]) for r in rs), breaks=sum(r["breaks"] for r in rs),
                       extra=sum(len(r["extra"]) for r in rs),
                       rate=round(float(np.median([r["rate"] for r in rs if r["rate"]])), 1))
    print(json.dumps(summ, indent=1))
    json.dump(dict(summary=summ, clips=res), open(os.path.join(ROOT, "MPT2", "runs", "voiceab.json"), "w",
                                                   encoding="utf-8"), ensure_ascii=False, indent=1)
    reel(ts)


def reel(ts):
    """One vertical file to listen to: each shot as A, B, C back to back with the letter burned in."""
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    parts = []
    for t in ts:
        for v in "ABC":
            src = os.path.join(RAW, f"{t['name']}_{v}.mp4")
            dst = os.path.join(RAW, f"lab_{t['name']}_{v}.mp4")
            label = {"A": "A  as delivered", "B": "B  native Hindi voice", "C": "C  native + no ...  pauses"}[v]
            vf = (f"scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,"
                  f"drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='{t['name']}   {label}':"
                  f"x=24:y=40:fontsize=30:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=10,fps=24")
            subprocess.run([ff, "-v", "error", "-y", "-i", src, "-vf", vf, "-af", "aresample=48000,apad=pad_dur=0.6",
                            "-shortest", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac",
                            "-ac", "2", dst], check=False)
            if os.path.exists(dst):
                parts.append(dst)
    lst = os.path.join(RAW, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    out = os.path.join(ROOT, "MPT2", "out", "voiceab_listen.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run([ff, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    print("reel:", out)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "run":
        run()
    measure()
