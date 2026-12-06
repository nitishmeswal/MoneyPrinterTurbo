"""MPT2 stage-ordered renderer for a season module (shows/<show>/season.py).

Old order (realdrama): per shot -> load models -> stage1 -> stage2 -> decode -> next shot (models fight for 31 GB RAM).
New order: every stage runs across ALL shots before the next stage starts, so only one model family is ever resident:

    stills    Z-Image, N candidates per shot (stock sequences once)          -> contact sheets for review
    pick      choose candidates (default a)
    encode    Gemma once for every prompt, then ComfyUI restarts without it   (realdrama condcache)
    previews  LTX stage 1 (8 steps, half size) for every shot + cheap preview  -> latents on NVMe
    check     ComfyUI stopped, Whisper (CPU) scores every preview against its Devanagari lines
    finals    LTX stage 2 + decode only for shots that passed (or were forced)
Every step is content-addressed (skip if done) and traced (MPT2/runs/<show>/trace.jsonl).

    .venv\\Scripts\\python.exe MPT2\\engine\\render.py turbotoli stills 1        # parts: 1 / 1,2 / all
    .venv\\Scripts\\python.exe MPT2\\engine\\render.py turbotoli pick p01s03=b
    .venv\\Scripts\\python.exe MPT2\\engine\\render.py turbotoli previews 1 --env cu130
    .venv\\Scripts\\python.exe MPT2\\engine\\render.py turbotoli check 1
    .venv\\Scripts\\python.exe MPT2\\engine\\render.py turbotoli finals 1 --env cu130
    .venv\\Scripts\\python.exe MPT2\\engine\\render.py turbotoli status
"""
import hashlib
import importlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comfyctl  # noqa: E402
import ltx  # noqa: E402
from comfyctl import ROOT, rc  # noqa: E402
from tracelog import Tracer, report  # noqa: E402

RAW = r"C:\AI\mpt2-raw"           # NVMe (D: is a slow HDD)
CHECK_MIN = 0.55                  # intime's measured threshold for LTX Hindi


def load_show(show):
    sys.path.insert(0, os.path.join(ROOT, "shows", show))
    return importlib.import_module("season")


def shots(m, parts):
    """[(sid, S)] in order; stock sequences appear once under their stock id."""
    res, seen = [], set()
    for p in parts:
        n = 0
        for key, i, s in m.expand(p):
            if key:
                sid = f"stock_{key}_{i}"
                if sid in seen:
                    continue
                seen.add(sid)
            else:
                n += 1
                sid = f"p{p:02d}s{n:02d}"
            res.append((sid, s))
    return res


def name(k):
    return k.split(":")[0]


def tag(m, text, frame=()):
    """Swap character names for visual tags: names in CAPS inside a prompt get painted onto signs."""
    import re
    short, short_r = getattr(m, "SHORT", {}), getattr(m, "SHORT_R", {})
    armour = {name(k) for k in frame if k.endswith(":r")}
    for nm in sorted(short, key=len, reverse=True):
        if nm in armour and nm in short_r:
            text = re.sub(rf"\b{re.escape(nm)} in (full )?(\w+ )?armour", short_r[nm], text)
            text = re.sub(rf"\b{re.escape(nm)}\b", short_r[nm], text)
        else:
            text = re.sub(rf"\b{re.escape(nm)}\b", short[nm], text)
    return text


def speaker_tag(m, who, frame):
    if f"{who}:r" in frame and who in getattr(m, "SHORT_R", {}):
        return m.SHORT_R[who]
    return getattr(m, "SHORT", {}).get(who, who)


def still_prompt(m, s):
    who = "; ".join(m.CAST[k] for k in s.frame)
    car_mode = any(":" not in k and k not in ("KATKAT", "GOBBLER", "PONKASUR", "JAMBOO", "KAAL", "MAHA") for k in s.frame)
    world = getattr(m, "WORLD", "")
    if hasattr(m, "WORLD_CARS") and not any(name(k) == "RANI" for k in s.frame):
        world = m.WORLD_CARS                  # naming autos in every prompt turned other heroes into autos
    parts = [m.LOOK, f"Setting: {m.PLACES[s.place]}.", world]
    if who:
        parts.append(f"In frame: {who}.")
    if car_mode:
        parts.append("Every vehicle character: " + m.FACE)
    parts.append(f"Moment: {tag(m, s.act, s.frame)}")
    return " ".join(p for p in parts if p)


def clip_prompt(m, s, v=1):
    """v1 = the wording the season was rendered with (keep byte-identical: cached conditioning + stage-1 latents
    depend on it). v2 (2026-12-01 QC: LTX drew cartoon eyes on background autos in p10s07/p08s12) drops every
    face word: no 'expressive cartoon acting', bystanders 'stay still' instead of 'listen with expressive faces'."""
    names = {name(k) for k in s.frame}
    armour = any(k.endswith(":r") for k in s.frame)
    acting = getattr(m, "ACTING_RAKSHAK", "") if armour else getattr(m, "ACTING", "")
    act = tag(m, s.act, s.frame)
    look = m.LOOK if v == 1 else m.LOOK.replace("expressive cartoon acting", "smooth cartoon motion")
    out = [getattr(m, "OPENING", ""), look, act[0].upper() + act[1:], acting]
    speakers = []
    for who, text, how in s.lines:
        deva = text.split("||")[0].strip()
        voice = m.SPEAKER.get(who, "a clear Indian voice")
        t = speaker_tag(m, who, s.frame)
        if who == "NARRATOR":
            out.append(f'A narrator, {voice}, says ({how}): "{deva}"')
        elif who in names:
            out.append(f'{t[0].upper() + t[1:]}, in {voice}, says ({how}): "{deva}"')
            speakers.append(t)
        else:
            out.append(f'From off-screen, a voice, {voice}, says ({how}): "{deva}"')
    if speakers:
        tail = "the others listen with expressive faces." if v == 1 else "every other vehicle stays still and listens."
        out.append(f"Only {', '.join(dict.fromkeys(speakers))} speaks; {tail}")
    if v >= 2:
        out.append("Every vehicle keeps plain mirror-tinted glass and smooth bodywork from the first frame to the last.")
    if v >= 3:   # 2026-12-01 final QC: a SPEAKING vehicle grew headlight eyes / a mouth / windshield eyes in ~20% of shots
        if armour:
            out.append("Each armoured hero's helmet visor stays one smooth glowing bar for the whole shot.")
        else:
            out.append("The speaking vehicle shows its voice only through its pulsing grille light; its headlights "
                       "stay plain round lamps and its bumper stays a plain bumper.")
        out.append("Everyone in the scene is a vehicle or a robot.")
    out.append("City ambience and engine sounds. No music.")
    return " ".join(x for x in out if x)


def seed(sid, salt=0):
    return int(hashlib.sha1(f"{sid}:{salt}".encode()).hexdigest()[:8], 16) % 2**31


def pdir(show, *a):
    p = os.path.join(RAW, show, *a)
    os.makedirs(os.path.dirname(p) if os.path.splitext(p)[1] else p, exist_ok=True)
    return p


def state(show):
    p = pdir(show, "state.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {"pick": {}, "check": {}, "force": []}


def save_state(show, st):
    json.dump(st, open(pdir(show, "state.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def tracer(show, step):
    return Tracer(os.path.join(ROOT, "runs", show, "trace.jsonl"), run_id=f"{show}-{step}")


def picked_still(show, sid, st):
    return pdir(show, "stills", f"{sid}_{st['pick'].get(sid, 'a')}.png")


# ------------------------------------------------------------------------------------------------- stages
def do_stills(show, m, sh, n=2, env="cu128"):
    comfyctl.start(env)
    tr = tracer(show, "stills")
    for sid, s in sh:
        for c in "abc"[:n]:
            out = pdir(show, "stills", f"{sid}_{c}.png")
            if os.path.exists(out):
                continue
            with tr.stage("still", shot=sid, cand=c, env=env):
                rc.still(still_prompt(m, s), out, w=m.W, h=m.H, seed=seed(sid, c))
    contact(show, sh, n)


def contact(show, sh, n=2):
    from PIL import Image, ImageDraw
    tw, th = 176, 320
    for start in range(0, len(sh), 12):
        page = sh[start:start + 12]
        sheet = Image.new("RGB", (tw * n * 4 + 30, (th + 26) * ((len(page) + 3) // 4)), "white")
        d = ImageDraw.Draw(sheet)
        for i, (sid, _) in enumerate(page):
            x0, y0 = (i % 4) * (tw * n + 10), (i // 4) * (th + 26)
            for j, c in enumerate("abc"[:n]):
                p = pdir(show, "stills", f"{sid}_{c}.png")
                if os.path.exists(p):
                    sheet.paste(Image.open(p).convert("RGB").resize((tw, th)), (x0 + j * tw, y0 + 22))
                d.text((x0 + j * tw + 4, y0 + 4), f"{sid} {c}", fill="black")
        sheet.save(pdir(show, f"contact_{start // 12 + 1:02d}.jpg"), quality=88)


def clip_seed(st, sid):
    salt = st.get("salt", {}).get(sid, 0)
    return seed(sid, "clip" if salt == 0 else f"clip{salt}")


def do_redo(show, m, sh, env):
    """Shots whose preview failed the Whisper check get a new motion seed and a new preview (then check again)."""
    st = state(show)
    bad = [sid for sid, s in sh if st["check"].get(sid) and not st["check"][sid]["ok"]]
    for sid in bad:
        st.setdefault("salt", {})[sid] = st.get("salt", {}).get(sid, 0) + 1
        st.get("s1", {}).pop(sid, None)
        st["check"].pop(sid, None)
        p = pdir(show, "preview", f"{sid}.mp4")
        if os.path.exists(p):
            os.replace(p, p[:-4] + f"_fail{st['salt'][sid]}.mp4")
    save_state(show, st)
    print("redo:", bad or "none")
    return bad


def do_previews(show, m, sh, env):
    st = state(show)
    comfyctl.start(env)
    tr = tracer(show, "previews")
    todo = [(sid, s) for sid, s in sh if not os.path.exists(pdir(show, "preview", f"{sid}.mp4"))]
    pv = lambda sid: st.get("pv", {}).get(sid, 1)                    # per-shot prompt version (v1 = as rendered)
    with tr.stage("encode_all", shots=len(todo), env=env):          # Gemma loads once for the whole batch
        for sid, s in todo:
            rc.encode(clip_prompt(m, s, pv(sid)))
        rc.encode(rc.LTX_NEG)
    comfyctl.start(env, force_restart=True)                          # fresh process: Gemma's 14 GB gone from RAM
    for sid, s in todo:
        still = picked_still(show, sid, st)
        sec = max(3, min(7, s.sec))
        sd = clip_seed(st, sid)
        key = ltx.shot_key(still, clip_prompt(m, s, pv(sid)), sec, sd, m.W, m.H, m.FPS, 1.0, 10) + "_" + env
        with tr.stage("stage1", shot=sid, env=env, key=key, pv=pv(sid)):
            ltx.stage1(still, clip_prompt(m, s, pv(sid)), key, seconds=sec, seed=sd, w=m.W, h=m.H, fps=m.FPS,
                       img_strength=1.0, img_compression=10, preview_mp4=pdir(show, "preview", f"{sid}.mp4"))
        st.setdefault("s1", {})[sid] = key
        save_state(show, st)


def do_check(show, m, sh):
    """Whisper every preview with ComfyUI stopped, so the CPU model never competes with the DiT for RAM."""
    from faster_whisper import WhisperModel
    import difflib
    comfyctl.stop()
    st = state(show)
    tr = tracer(show, "check")
    # ComfyUI is stopped, so the GPU is free: ~1 s per clip instead of ~20 s on the CPU. ctranslate2 needs the CUDA 12
    # cuBLAS/cuDNN DLLs, which this .venv lacks (2026-12-01: "cublas64_12.dll is not found" on the first transcribe,
    # AFTER a successful load) -> borrow them from comfy-env's torch and test-transcribe before trusting the GPU.
    dll = r"C:\AI\comfy-env\Lib\site-packages\torch\lib"
    if os.path.isdir(dll):
        os.add_dll_directory(dll)
        os.environ["PATH"] = dll + os.pathsep + os.environ.get("PATH", "")
    import numpy as np
    try:
        wm = WhisperModel("large-v3-turbo", device="cuda", compute_type="float16")
        list(wm.transcribe(np.zeros(16000, np.float32), language="hi")[0])
    except Exception as e:
        print("whisper on cuda failed, using cpu:", e)
        wm = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
    norm = lambda t: "".join(ch for ch in t if ch.isalnum())
    for sid, s in sh:
        if sid in st["check"]:                                     # already scored (redo pops the ones to re-check)
            continue
        p = pdir(show, "preview", f"{sid}.mp4")
        if not os.path.exists(p) or not s.lines:
            st["check"][sid] = {"score": None, "ok": True}
            continue
        want = " ".join(t.split("||")[0] for _, t, _ in s.lines)
        with tr.stage("whisper", shot=sid) as x:
            segs, _ = wm.transcribe(p, language="hi", beam_size=5)
            heard = " ".join(g.text.strip() for g in segs)
            sc = round(difflib.SequenceMatcher(None, norm(want), norm(heard)).ratio(), 2)
            x.update(score=sc)
        st["check"][sid] = {"score": sc, "heard": heard, "ok": sc >= CHECK_MIN}
    save_state(show, st)
    bad = [k for k, v in st["check"].items() if not v["ok"]]
    print("check failed:", bad or "none")


def do_finals(show, m, sh, env):
    st = state(show)
    comfyctl.start(env)
    tr = tracer(show, "finals")
    for sid, s in sh:
        out = pdir(show, "final", f"{sid}.mp4")
        ok = st["check"].get(sid, {}).get("ok") or sid in st.get("force", [])
        if os.path.exists(out) or not ok or sid not in st.get("s1", {}):
            continue
        still = picked_still(show, sid, st)
        sec = max(3, min(7, s.sec))
        with tr.stage("stage2", shot=sid, env=env):
            ltx.stage2(still, clip_prompt(m, s, st.get("pv", {}).get(sid, 1)), st["s1"][sid], out, seconds=sec, seed=clip_seed(st, sid),
                       w=m.W, h=m.H, fps=m.FPS, img_compression=10)


def status(show, m, sh):
    st = state(show)
    rows = []
    for sid, s in sh:
        f = lambda *a: os.path.exists(pdir(show, *a))
        rows.append(f"{sid:18s} still {'Y' if f('stills', sid + '_a.png') else '-'}  pick {st['pick'].get(sid, 'a')}  "
                    f"prev {'Y' if f('preview', sid + '.mp4') else '-'}  check {st['check'].get(sid, {}).get('score', '-')}  "
                    f"final {'Y' if f('final', sid + '.mp4') else '-'}")
    print("\n".join(rows))
    tp = os.path.join(ROOT, "runs", show, "trace.jsonl")
    if os.path.exists(tp):
        print(report(tp))


def main():
    show, cmd = sys.argv[1], sys.argv[2]
    rest, args = sys.argv[3:], []
    i = 0
    while i < len(rest):                     # drop "--flag value" pairs (--env cu130 / --n 1 are not shot ids)
        if rest[i].startswith("--"):
            i += 2
            continue
        args.append(rest[i])
        i += 1
    env = "cu130" if "--env" in sys.argv and sys.argv[sys.argv.index("--env") + 1] == "cu130" else "cu128"
    m = load_show(show)
    if cmd == "pick":
        st = state(show)
        for a in args:
            k, v = a.split("=")
            st["pick"][k] = v
        save_state(show, st)
        return
    if cmd == "reroll":                      # reroll p01s06 p03s11 ...: next candidate letter, new seed, auto-picked
        st = state(show)
        allsh = dict(shots(m, sorted(m.PARTS)))
        comfyctl.start(env)
        tr = tracer(show, "reroll")
        for sid in args:
            cur = st["pick"].get(sid, "a")
            nxt = "abcdefgh"["abcdefgh".index(cur) + 1]
            out = pdir(show, "stills", f"{sid}_{nxt}.png")
            with tr.stage("still", shot=sid, cand=nxt, env=env, reroll=True):
                rc.still(still_prompt(m, allsh[sid]), out, w=m.W, h=m.H, seed=seed(sid, nxt))
            st["pick"][sid] = nxt
            save_state(show, st)
        return
    spec = args[0] if args else "all"
    parts = sorted(m.PARTS) if spec == "all" else [int(x) for x in spec.split(",")]
    sh = shots(m, parts)
    n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 2
    {"stills": lambda: do_stills(show, m, sh, n=n, env=env), "contact": lambda: contact(show, sh, n),
     "previews": lambda: do_previews(show, m, sh, env), "check": lambda: do_check(show, m, sh),
     "finals": lambda: do_finals(show, m, sh, env), "status": lambda: status(show, m, sh),
     "redo": lambda: do_redo(show, m, sh, env)}[cmd]()


if __name__ == "__main__":
    main()
