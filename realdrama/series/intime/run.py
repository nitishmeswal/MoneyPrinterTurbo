"""TIME HI PAISA HAI batch driver. Each build stage runs in its own process (RAM is released between stages).

.venv\\Scripts\\python.exe realdrama\\series\\intime\\run.py all            wait for DEXTER: WHAT IF? -> probe -> e01..e10
.venv\\Scripts\\python.exe realdrama\\series\\intime\\run.py wait           only wait (returns when Dexter is finished)
.venv\\Scripts\\python.exe realdrama\\series\\intime\\run.py probe          Hindi probe -> D:\\intime-raw\\spoken.json
.venv\\Scripts\\python.exe realdrama\\series\\intime\\run.py make e01 e02   stills -> clips -> check -> reclip -> heads -> cut
.venv\\Scripts\\python.exe realdrama\\series\\intime\\run.py status

Waiting: the GPU belongs to the Dexter batch until every one of its 30 episodes has a DONE or FAILED line in
whatif/run.log (latest line per id; or 30 finals exist in out/whatif) AND no whatif process has run for 10 minutes
(2 hours if any episode's latest line is FAILED: that session may retry after reviewing). The Dexter batch runs in
phases with review pauses, so idle processes alone never count as finished. Never run RAM-heavy jobs (BiRefNet,
Whisper, encodes) while its LTX clips render: the 18 GB DiT streams from RAM and dies when free RAM drops.
Touch realdrama/series/intime/GO to start without waiting.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
CPY = r"C:\AI\comfy-env\Scripts\python.exe"
BUILD = os.path.join(ROOT, "realdrama", "engine", "build.py")
RAW = r"D:\intime-raw\rd"                    # = common.RAW_ROOT
SPOKEN = r"D:\intime-raw\spoken.json"        # = common.SPOKEN_FILE
POST = os.path.join(ROOT, "realdrama", "out", "intime")
LOG = os.path.join(HERE, "run.log")
STUDIO = os.path.join(HERE, "studio.json")
WHATIF_LOG = os.path.join(ROOT, "realdrama", "series", "whatif", "run.log")
WHATIF_OUT = os.path.join(ROOT, "realdrama", "out", "whatif")
WHATIF_IDS = [f"{w}{n:02d}" for w in "oba" for n in range(1, 11)]
SLUG = ["18-ki-raat", "purani-ghadi-ka-raaz", "sone-ki-gaadi", "jungle", "dosti-ki-chaabi", "anant",
        "sone-ka-pinjra", "maa", "vicky-ka-faisla", "samay-sabka"]
sys.path.insert(0, os.path.join(ROOT, "realdrama", "engine"))
sys.path.insert(0, os.path.join(ROOT, "realdrama", "series"))


def log(msg):
    line = f"{time.strftime('%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    open(LOG, "a", encoding="utf-8").write(line + "\n")


def studio(*args):
    """Mirror progress into the studio viewer run (studio\\view.cmd). Never fatal."""
    try:
        rid = json.load(open(STUDIO))["id"]
        subprocess.run([PY, os.path.join(ROOT, "studio", "run.py"), args[0], rid, *args[1:]], capture_output=True,
                       timeout=60, cwd=ROOT)
    except Exception:  # noqa: BLE001
        pass


def b(ep, *args):
    t0 = time.time()
    r = subprocess.run([PY, BUILD, f"intime.{ep}", *args], capture_output=True, text=True, cwd=ROOT,
                       encoding="utf-8", errors="replace")
    open(os.path.join(HERE, "build.log"), "a", encoding="utf-8").write(f"\n==== {ep} {' '.join(args)}\n{r.stdout}{r.stderr}")
    if r.returncode:
        raise RuntimeError(f"{ep} {args[0]} failed:\n{(r.stdout + r.stderr)[-1500:]}")
    return time.time() - t0, r.stdout


# ------------------------------------------------------------------ wait for the Dexter batch
def whatif_running():
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | ForEach-Object { $_.CommandLine }"],
                       capture_output=True, text=True)
    return any(("whatif" in (l or "")) for l in r.stdout.splitlines())


def whatif_finished():
    status = {}
    if os.path.exists(WHATIF_LOG):
        for line in open(WHATIF_LOG, encoding="utf-8", errors="replace"):
            m = re.match(r"\S+ ([oba]\d\d) (DONE|FAILED)", line)
            if m:
                status[m.group(1)] = m.group(2)
    finals = len(glob.glob(os.path.join(WHATIF_OUT, "whatif-*.mp4")))
    return (all(i in status for i in WHATIF_IDS) or finals >= 30), status, finals


def wait():
    idle_since = None
    told = 0
    while True:
        if os.path.exists(os.path.join(HERE, "GO")):
            log("GO file found: starting without waiting for Dexter")
            return
        done, status, finals = whatif_finished()
        running = whatif_running()
        if done and not running:
            idle_since = idle_since or time.time()
            # all DONE: 10 quiet minutes. Some FAILED: the Dexter session may still retry them after a review pause,
            # so wait 2 quiet hours before taking the GPU (agreed with that session 2026-11-30).
            clean = all(status.get(i) == "DONE" for i in WHATIF_IDS) or finals >= 30
            if time.time() - idle_since > (600 if clean else 7200):
                log(f"Dexter batch finished ({finals} finals, {sum(v == 'FAILED' for v in status.values())} failed): GPU is ours")
                return
        else:
            idle_since = None
        if time.time() - told > 3600:
            n = sum(v == "DONE" for v in status.values())
            log(f"waiting for DEXTER: WHAT IF? ({n}/30 done, {finals} finals, whatif process running: {running})")
            studio("event", f"Queued behind DEXTER: WHAT IF? ({n}/30 done)")
            told = time.time()
        time.sleep(300)


# ------------------------------------------------------------------ reference transcript
def ref():
    """Whisper the founder's reference reel (instafetch-media-1.mp4) once the RAM is ours: words + timings ->
    ref_transcript.txt, so the dialogue density/wording of our scripts can be compared with it."""
    out = os.path.join(HERE, "ref_transcript.txt")
    src = os.path.join(ROOT, "instafetch-media-1.mp4")
    if os.path.exists(out) or not os.path.exists(src):
        return
    code = ("import sys; sys.path[:0]=[r'%s', r'%s']; import avcut; "
            "w = avcut.listen(r'%s', 'hi'); "
            "open(r'%s','w',encoding='utf-8').write('\\n'.join(f'{a:6.2f} {b:6.2f} {t}' for a,b,t in w))"
            % (os.path.join(ROOT, "realdrama", "engine"), os.path.join(ROOT, "realdrama", "series"), src, out))
    r = subprocess.run([PY, "-c", code], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
    log(f"reference transcript -> {out}" if os.path.exists(out) else f"reference transcript failed: {r.stderr[-300:]}")


# ------------------------------------------------------------------ Hindi probe
def probe():
    if os.path.exists(SPOKEN):
        sp = json.load(open(SPOKEN, encoding="utf-8"))
        log(f"probe already decided: {sp}")
        return sp
    studio("stage", "stills", "running", "--note", "Hindi probe (4 test clips)")
    b("probe", "stills")
    dt, _ = b("probe", "clips")
    b("probe", "check")
    chk = json.load(open(os.path.join(RAW, "intime-probe", "check.json"), encoding="utf-8"))
    deva = [chk[k]["score"] for k in ("s001", "s003") if k in chk]
    roman = [chk[k]["score"] for k in ("s002", "s004") if k in chk]
    md, mr = sum(deva) / max(1, len(deva)), sum(roman) / max(1, len(roman))
    for k in sorted(chk):
        log(f"probe {k} {chk[k]['score']:.2f} heard: {chk[k]['heard'][:80]}")
    best = max(md, mr)
    mode = "roman" if mr > md + 0.05 else "deva"                      # ties go to the Devanagari script
    sp = dict(mode=mode, deva=round(md, 2), roman=round(mr, 2),
              check_min=round(min(0.55, max(0.3, best * 0.8)), 2), ok=best >= 0.35)
    os.makedirs(os.path.dirname(SPOKEN), exist_ok=True)
    json.dump(sp, open(SPOKEN, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    log(f"probe done in {dt / 60:.0f} min: {sp}")
    studio("event", f"Hindi probe: Devanagari {md:.2f}, Hinglish {mr:.2f} -> {mode}")
    return sp


# ------------------------------------------------------------------ episodes
def heads(ep):
    """BiRefNet head tracks for every clip that shows a clock (GPU, after ComfyUI has let go of it)."""
    import importlib
    import imageio_ffmpeg
    try:
        import comfy
        comfy.free()
    except Exception:  # noqa: BLE001
        pass
    m = importlib.import_module(f"intime.{ep}")
    raw = os.path.join(RAW, f"intime-{ep}")
    jobs = [dict(clip=os.path.join(raw, "clips", f"{s['id']}.mp4"), out=os.path.join(raw, "heads", f"{s['id']}.json"),
                 n="crowd" if s.get("crowd") else len(s["clocks"]), ffmpeg=imageio_ffmpeg.get_ffmpeg_exe())
            for s in m.SHOTS if (s.get("clocks") or s.get("crowd"))
            and os.path.exists(os.path.join(raw, "clips", f"{s['id']}.mp4"))]
    path = os.path.join(raw, "heads_jobs.json")
    json.dump(jobs, open(path, "w"))
    r = subprocess.run([CPY, os.path.join(HERE, "heads.py"), path], capture_output=True, text=True, cwd=ROOT,
                       encoding="utf-8", errors="replace")
    open(os.path.join(HERE, "build.log"), "a", encoding="utf-8").write(f"\n==== {ep} heads\n{r.stdout}{r.stderr}")
    if r.returncode:                                   # the clocks fall back to fixed positions; not worth a failed episode
        log(f"{ep} heads FAILED (clocks use default positions): {(r.stdout + r.stderr)[-400:]}")


def quality(path):
    """Coarse motion gate (founder rejected e01 s004 2026-11-30 for blur/jitter, approved probe s001).
    Calibration on those clips: probe 6.0-7.5 mean motion / 0.6-1.0 jerk; the busy party shots 11.7-12.4 / 1.1-1.8.
    Sharpness ratios did NOT separate good from bad (a push-in onto a smooth face also 'loses' detail), and s004's
    real faults (rushed zoom, two motion-blurred moments, a morphing face) need eyes: every episode also gets a
    frame-sheet review (video-qc) before it is shown. Returns (motion, jerk)."""
    import imageio_ffmpeg
    import numpy as np
    raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", path, "-vf", "scale=352:640",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 640, 352).astype(np.float32)
    d = np.abs(np.diff(fr[:, ::2, ::2], axis=0)).mean(axis=(1, 2))
    return round(float(d.mean()), 2), round(float(np.abs(np.diff(d)).mean()), 2)


QC_MOTION, QC_JERK = 10.0, 1.6


def make(eps):
    sp = json.load(open(SPOKEN, encoding="utf-8")) if os.path.exists(SPOKEN) else {"check_min": 0.5}
    floor = sp.get("check_min", 0.5)
    for ep in eps:
        try:
            raw = os.path.join(RAW, f"intime-{ep}")
            studio("event", f"{ep}: started")
            if not glob.glob(os.path.join(raw, "stills", "*_a.png")):
                dt, _ = b(ep, "stills")
                log(f"{ep} stills {dt:.0f}s")
            dt, _ = b(ep, "clips")
            log(f"{ep} clips {dt / 60:.1f} min")
            b(ep, "check")
            chk = json.load(open(os.path.join(raw, "check.json"), encoding="utf-8"))
            bad = {k for k, v in chk.items() if v["score"] < floor}
            if bad:
                log(f"{ep} words bad: " + " | ".join(f"{k}: {chk[k]['score']:.2f} heard {chk[k]['heard'][:40]!r}" for k in sorted(bad)))
            qc = {os.path.basename(c)[:-4]: quality(c) for c in glob.glob(os.path.join(raw, "clips", "s*.mp4"))}
            blur = {k for k, (mot, jerk) in qc.items() if mot > QC_MOTION or jerk > QC_JERK}
            if blur:
                log(f"{ep} too much motion/jitter: " + " ".join(f"{k}(motion {qc[k][0]}, jerk {qc[k][1]})" for k in sorted(blur)))
            redo = sorted(bad | blur)
            if redo:
                b(ep, "reclip", *redo)
                b(ep, "check")
                qc2 = {k: quality(os.path.join(raw, "clips", f"{k}.mp4")) for k in redo}
                log(f"{ep} after reclip: " + " ".join(f"{k}(motion {v[0]}, jerk {v[1]})" for k, v in qc2.items()))
            json.dump({k: quality(c) for k, c in ((os.path.basename(c)[:-4], c) for c in
                                                   glob.glob(os.path.join(raw, "clips", "s*.mp4")))},
                      open(os.path.join(raw, "qc.json"), "w"), indent=1)
            heads(ep)
            dt, out = b(ep, "cut")
            src = os.path.join(ROOT, "realdrama", "out", f"intime-{ep}.mp4")
            os.makedirs(POST, exist_ok=True)
            dst = os.path.join(POST, f"intime-{ep}-{SLUG[int(ep[1:]) - 1]}.mp4")
            shutil.copy(src, dst)
            log(f"{ep} DONE -> {dst}")
            studio("output", dst, "--label", f"Part {int(ep[1:])}: {SLUG[int(ep[1:]) - 1]}")
        except Exception as e:  # noqa: BLE001
            log(f"{ep} FAILED {e}")
            studio("event", f"{ep} FAILED: {str(e)[:200]}")


def script():
    """SCRIPT.md: the readable shot list generated from scripts.py (who is in frame, lines, clock events, est. length)."""
    import importlib
    C = importlib.import_module("intime.common")
    out = ["# TIME HI PAISA HAI — \"Purani Ghadi\": full script (generated from scripts.py by `run.py script`)", "",
           "Every shot is one slow push-in (the reference's style). Clock changes are shown in [brackets].", ""]
    for n in range(1, 11):
        m = importlib.import_module(f"intime.e{n:02d}")
        est = sum(min(s["sec"], 1.2 + 0.42 * sum(len(t.split()) for _, t, _ in s.get("lines", []))) if s.get("lines")
                  else s["sec"] for s in m.SHOTS) + C.END_CARD
        out += [f"## Part {n} — {C.TITLES[n - 1]}  (~{est:.0f} s, {len(m.SHOTS)} shots)", ""]
        for i, s in enumerate(m.SHOTS, 1):
            who = ", ".join(m.PROMPT_NAME.get(t, t.title()) for t in s.get("clocks", [])) or "no one"
            dip = "*Dip to black.* " if s.get("dip_in") else ""
            out.append(f"{i}. {dip}**{s['place'].title()}** — in frame: {who}. _{s['act'].split('. The camera')[0]}_")
            for (tok, _, how), sub in zip(s.get("lines", []), s.get("subs", [])):
                name = tok[:-2] if tok.endswith("OS") else tok
                name = "Narrator" if name == "NARR" else m.PROMPT_NAME.get(name, name.title())
                off = " (off-screen)" if tok.endswith("OS") else ""
                out.append(f"   - **{name}**{off} ({how}): \"{sub}\"")
            for ev in s.get("events", []):
                amt = f" {C.amount_words(ev['amt'])}" if "amt" in ev else ""
                tgt = f" → {ev['b'].title()}" if "b" in ev else ""
                out.append(f"   - [{ev['kind']} {ev['a'].title()}{tgt}{amt}]")
        out += ["", f"_End card: {m.NEXT} {m.NEXT_SUB}_", ""]
    path = os.path.join(HERE, "SCRIPT.md")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    print(path)


def status():
    done, st, finals = whatif_finished()
    print(f"Dexter: {sum(v == 'DONE' for v in st.values())}/30 done, {finals} finals, finished={done}, running={whatif_running()}")
    print("spoken:", open(SPOKEN, encoding="utf-8").read() if os.path.exists(SPOKEN) else "(probe not run)")
    for f in sorted(glob.glob(os.path.join(POST, "*.mp4"))):
        print("  ", f)
    if os.path.exists(LOG):
        print("".join(open(LOG, encoding="utf-8").readlines()[-12:]))


def ids(args):
    out = []
    for a in args:
        out += [f"e{n:02d}" for n in range(1, 11)] if a == "all" else [a]
    return out


def stills_all(eps):
    """Phase 1: first frames for every episode, so every contact sheet is reviewed (human heads, swapped watches,
    wrong roles -> pick / reroll) before any GPU-hour goes into clips."""
    for ep in eps:
        try:
            dt, _ = b(ep, "stills")
            log(f"{ep} stills {dt:.0f}s -> {os.path.join(RAW, f'intime-{ep}', 'contact.jpg')}")
        except Exception as e:  # noqa: BLE001
            log(f"{ep} stills FAILED {e}")
    log("STILLS DONE: review the contact sheets, then run.py make")


def samples():
    """The founder's samples, started by hand while the Dexter batch is paused: reference transcript -> 4 probe
    clips (voice + character look) -> the full Part 1. No waiting; the caller makes sure the GPU is free."""
    log("SAMPLES: reference transcript -> probe -> Part 1")
    ref()
    sp = probe()
    if not sp.get("ok"):
        log("SAMPLES stopped: the Hinglish probe was not intelligible; probe clips are in "
            + os.path.join(RAW, "intime-probe", "clips"))
        return
    make(["e01"])
    log("SAMPLES DONE")


def all_():
    log("TIME HI PAISA HAI queued: waiting for DEXTER: WHAT IF? to finish")
    wait()
    studio("stage", "script", "done", "--note", "STORY.md + 10 Hinglish scripts in realdrama/series/intime/scripts.py")
    ref()
    sp = probe()
    if not sp.get("ok"):
        log("ABORT: LTX-2.5 did not produce intelligible Hindi in the probe (see probe lines above). Nothing else rendered.")
        studio("stage", "clips", "failed", "--note", "Hindi probe failed: LTX Hindi not intelligible")
        return
    studio("stage", "stills", "running")
    studio("stage", "review_stills", "skipped", "--note", "unattended overnight run")
    studio("stage", "faces", "skipped", "--note", "animal cast: no face pass")
    studio("stage", "clips", "running")
    make(ids(["all"]))
    for k in ("stills", "clips", "qc", "cut"):
        studio("stage", k, "done")
    studio("stage", "review_cut", "pending", "--note", "watch realdrama/out/intime/")
    log("ALL DONE")


if __name__ == "__main__":
    mode, rest = sys.argv[1], sys.argv[2:]
    {"all": lambda _: all_(), "wait": lambda _: wait(), "probe": lambda _: probe(), "ref": lambda _: ref(),
     "script": lambda _: script(), "samples": lambda _: samples(), "stills": lambda r: stills_all(ids(r)),
     "make": lambda r: make(ids(r)),
     "status": lambda _: status()}[mode](rest)
