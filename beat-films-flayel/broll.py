"""Faceless photoreal b-roll for the Flayel beat-films, made on MPT2 (Z-Image still -> LTX-2.5 split, cu130).

    .venv\\Scripts\\python.exe beat-films-flayel\\broll.py stills [ids]     2 candidates each -> broll/contact.jpg
    .venv\\Scripts\\python.exe beat-films-flayel\\broll.py pick a01-desk=b
    .venv\\Scripts\\python.exe beat-films-flayel\\broll.py previews [ids]   LTX stage 1 + half-size preview
    .venv\\Scripts\\python.exe beat-films-flayel\\broll.py finals [ids]     LTX stage 2 -> motion/public/flayel/broll/<id>.mp4
    .venv\\Scripts\\python.exe beat-films-flayel\\broll.py all [ids]        stills (pick a) -> previews -> finals
    .venv\\Scripts\\python.exe beat-films-flayel\\broll.py redo a01-desk    new motion seed

Rules (MPT2/realdrama lessons): no faces (hands, objects, rooms only), screens turned away or wordless (text is set in
Remotion, never generated), describe what IS in frame, one motion per clip, the song replaces the LTX audio.
"""
import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "MPT2", "engine"))
import comfyctl  # noqa: E402
import ltx  # noqa: E402
from comfyctl import ROOT, rc  # noqa: E402
from tracelog import Tracer  # noqa: E402

RAW = r"C:\AI\mpt2-raw\flayel-beat"
PUB = os.path.join(HERE, "motion", "public", "flayel", "broll")
# Frame rate, measured 2026-12-02:
#   24 fps clip in the 30 fps films -> a repeated frame every 5th frame (vqc PERIODIC 5.0 on every b-roll scene)
#   LTX asked for 30 fps directly -> its own ~6-frame motion cadence (vqc PERIODIC 6.0 on the raw clip)
#   LTX at 24 fps (clean, vqc ok) -> RIFE x5 = 120 fps -> every 4th frame = exactly 30 fps, no repeats  <- used
# 5.6 s covers the longest b-roll scene (8 beats at 89 BPM = 5.4 s).
W, H, FPS = 704, 1280, 24
SEC = 5.8
FF = os.path.join(REPO, ".venv", "Lib", "site-packages", "imageio_ffmpeg", "binaries", "ffmpeg-win-x86_64-v7.1.exe")


def to30(sid):
    """RIFE x5 (ComfyUI Frame-Interpolation) -> 120 fps -> a 3-frame motion blur (1:2:1) -> every 4th frame = 30 fps.
    Without the blur every 5th output frame is an original (sharper) LTX frame among interpolated ones: vqc PERIODIC 5."""
    import subprocess
    import uuid
    src = p("final", f"{sid}.mp4")
    name = "mpt2_" + uuid.uuid4().hex[:8] + ".mp4"
    shutil.copyfile(src, os.path.join(rc.INP, name))
    g = {
        "1": {"class_type": "VHS_LoadVideo", "inputs": {"video": name, "force_rate": 0, "custom_width": 0, "custom_height": 0,
                                                       "frame_load_cap": 0, "skip_first_frames": 0, "select_every_nth": 1}},
        "2": {"class_type": "RIFE VFI", "inputs": {"frames": ["1", 0], "ckpt_name": "rife49.pth", "clear_cache_after_n_frames": 10,
                                                  "multiplier": 5, "fast_mode": False, "ensemble": True, "scale_factor": 1.0,
                                                  "dtype": "float16", "torch_compile": False, "batch_size": 2}},
        "3": {"class_type": "VHS_VideoCombine", "inputs": {"images": ["2", 0], "frame_rate": 120, "loop_count": 0,
                                                          "filename_prefix": "mpt2_rife/" + uuid.uuid4().hex[:8], "format": "video/h264-mp4",
                                                          "pix_fmt": "yuv420p", "crf": 12, "save_metadata": False, "trim_to_audio": False,
                                                          "pingpong": False, "save_output": True}},
    }
    hist = rc.run(g)
    f120 = rc._outputs(hist, "gifs")[0]
    shutil.copyfile(f120, p("final120", f"{sid}.mp4"))   # kept: re-decimate without re-running RIFE
    decimate(sid)


def decimate(sid):
    """final120 -> 30 fps (+ the shot's optional 'reframe' = (x0, y0, scale) in fractions: a same-aspect crop that cuts an
    edge defect out, e.g. b01-walk's out-of-focus cheek in the top-right corner, QC 2026-12-02)"""
    import subprocess
    f120 = p("final120", f"{sid}.mp4")
    out = p("final30", f"{sid}.mp4")
    vf = r"tmix=frames=3:weights=1 2 1,select=not(mod(n\,4)),setpts=N/30/TB"
    rf = SHOTS.get(sid, {}).get("reframe")
    if rf:
        x0, y0, s = rf
        vf += (f",crop=trunc(iw*{s}/2)*2:trunc(ih*{s}/2)*2:trunc(iw*{x0}):trunc(ih*{y0}),"
               f"scale=trunc(iw/{s}/2)*2:trunc(ih/{s}/2)*2:flags=lanczos")
    subprocess.run([FF, "-v", "error", "-y", "-i", f120, "-vf", vf, "-r", "30",
                    "-an", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out], check=True)
    os.makedirs(PUB, exist_ok=True)
    shutil.copyfile(out, os.path.join(PUB, f"{sid}.mp4"))
    print("30fps ->", os.path.join(PUB, f"{sid}.mp4"), flush=True)
SW, SH = 1056, 1920
ENV = "cu130"

NOIR = ("Film noir photograph, vertical 9:16 frame, high contrast black-and-white-leaning grade with a cold blue cast, "
        "deep black shadows, hard light, 35mm film grain, photoreal, shot on a cinema camera.")
REAL = ("Real-world physics. The hands keep the same shape, skin and sleeves from the first frame to the last; only what "
        "is already in the frame appears. Quiet room tone, soft keyboard clicks. No music.")

SHOTS = {
    # A01 YOUR AI FORGETS: "projects don't die loudly. they go quiet." (beats 32-40, 3.3 s)
    "a01-desk": dict(
        still=("Close-up, slightly high angle, of a man's two hands on the keyboard of an open laptop on a dark wooden desk "
               "late at night; we see the back of the laptop lid, its screen faces away from us and throws cold blue light "
               "onto the hands and the desk; beside the laptop a half-empty coffee mug and a scatter of crumpled yellow "
               "sticky notes; hard venetian-blind shadow stripes fall across the desk; the rest of the room is black. "
               "No people other than the hands, no face, no visible text. " + NOIR),
        act=("A single continuous shot starting from the given first frame. The hands type quickly on the keyboard, then "
             "stop; the right hand slowly pushes a crumpled sticky note off the edge of the desk, then both hands rest "
             "still on the keyboard. The blue screen light flickers softly. The view slowly pushes in toward the hands. "
             + REAL),
        sec=4.2),
}

WARM = ("Cinematic photograph, vertical 9:16 frame, shallow depth of field, soft natural window light, warm grade, "
        "35mm film grain, photoreal, shot on a cinema camera.")
ONE = ("A single continuous shot starting from the given first frame. {} The view slowly pushes in. " + REAL)


def shot(still, act, sec=4.2, look=WARM):
    return dict(still=still + " No people other than the hands, no face, no visible text. " + look, act=ONE.format(act), sec=sec)


SHOTS.update({
    "a02-tools": shot("Top-down view of a wooden desk with a closed laptop, a smartphone and a tablet lying side by side, all "
                      "screens dark and switched off, a man's hand reaching in from the right toward the phone",
                      "The hand slides the phone next to the laptop, then rests flat on the desk."),
    "a03-notebook": shot("Close-up of a man's hand holding a black pen and sketching simple boxes and arrows in a blank paper "
                         "notebook on a desk by a window, the sketch is only lines and shapes",
                         "The hand draws one more arrow between two boxes, then lifts the pen and stops."),
    "a04-key": shot("Extreme close-up of a single finger above one key of a dark mechanical keyboard, warm desk lamp light, "
                    "the key caps are blank", "The finger presses the key down once and lifts off.", sec=3.8),
    "a05-hourglass": shot("A wooden hourglass with pale sand running, standing on a desk next to the edge of an open laptop seen "
                          "from the back of its lid, a man's hand resting beside it",
                          "Sand keeps falling through the hourglass; the fingers tap the desk impatiently twice."),
    # v1 (a hand wiping the lid) came out as an open laptop with typing hands that double-exposed from 3 s (QC 2026-12-02)
    # -> v2: nobody in the shot, the laptop shut, only the dust moves (one motion, nothing to morph)
    "a06-dust": dict(
        still=("A closed silver laptop lying shut on an empty wooden desk, its lid covered in a thin grey layer of dust, a wilted "
               "brown potted plant beside it, soft morning light through window blinds, dust motes floating in the light, no "
               "people, no hands, no visible text. " + WARM),
        act=("A single continuous shot starting from the given first frame. Nothing in the room moves except dust motes that "
             "drift slowly through the beams of light. The view very slowly pushes in toward the closed laptop. Real-world "
             "physics; only what is already in the frame appears. Quiet room tone. No music."),
        sec=4.2),
    "a07-plug": shot("Close-up of a man's hand plugging a short white USB cable into the side port of a silver laptop on a "
                     "desk, the laptop screen out of frame",
                     "The hand pushes the cable plug fully into the port, then lets go."),
    "a08-checklist": shot("Close-up from above of a man's hand holding a pen over a paper checklist of empty square boxes with "
                          "short grey lines next to them, no readable words",
                          "The hand draws a tick mark in the next empty box, then moves the pen down to the box below."),
    "a09-chess": shot("Close-up of a wooden chessboard mid-game in warm lamp light, a man's hand holding the black king piece",
                      "The hand moves the black king forward one square and sets it down, then withdraws."),
    "a10-trackpad": shot("Close-up of a man's fingertip resting on a silver laptop trackpad, the keyboard edge visible, the "
                         "screen out of frame, cool evening light",
                         "The finger taps the trackpad once, then glides across it slowly."),
})

# Series B (beginners + who else it's for), 2026-12-02. One simple motion each; screens dark or facing away; no words.
SHOTS.update({
    "b01-walk": shot("Close-up at waist height of a man's hand holding a smartphone, its screen dark and turned away from us, "
                     "while he walks along a sunny tree-lined sidewalk, the background softly blurred, only the hand and the "
                     "sleeve in frame",
                     "The hand lifts the phone a little closer as he walks; the blurred trees drift past in the background."),
    "b02-steps": shot("Top-down view of five plain blank white paper cards laid in a neat row on a light oak desk, a man's hand "
                      "holding the fifth card just above the end of the row",
                      "The hand sets the fifth card down at the end of the row, squares it with one finger, then withdraws."),
    "b03-buckets": shot("Six small empty glass jars standing in a row on a wooden shelf in warm light, a man's hand holding a "
                        "folded plain paper note above the third jar",
                        # v1: a second pair of hands swept over the lens at 3.2 s (QC 2026-12-02) -> one hand, it leaves right
                        "The one hand lets go of the folded note; the note drops into the jar below and lands on the "
                        "bottom; the hand then moves slowly up and out of the frame to the right. The view and the jars "
                        "stay completely still; no other hands."),
    "b04-lens": shot("Close-up of a man's hand holding a round brass magnifying glass over a sheet of paper with a simple pencil "
                     "sketch of boxes and arrows on a wooden desk",
                     "The hand slowly moves the magnifying glass across the sketch, the lines growing large inside the lens."),
    "b05-thought": shot("Close-up of a man's hands folding a small paper boat from a plain sheet of white paper on a desk by a "
                        "sunny window",
                        "The hands make the last fold, open the boat and set it down on the desk, then withdraw."),
    "b06-builder": shot("Close-up of a man's hands on a wooden workbench fitting the roof onto a small unpainted wooden model "
                        "house, wood shavings and a pencil beside it",
                        "The hands lower the roof piece onto the model house and press it gently into place."),
    "b07-switch": shot("A wooden desk with two closed laptops side by side, one dark grey and one silver, both lids plain and "
                       "unmarked, a man's hand carrying a small brown leather notebook from the grey laptop to the silver one",
                       "The hand carries the notebook across and sets it down on top of the silver laptop, then withdraws."),
    "b08-week": shot("Top-down view of a paper weekly planner with plain empty columns and ruled lines, no printed words, on a "
                     "wooden desk, a man's hand holding a blank yellow sticky note above one column",
                     "The hand presses the blank sticky note onto the column and smooths it down with a finger."),
    "b09-lock": shot("Close-up of a man's hand holding a small brass key in the lock of a wooden desk drawer, warm lamp light",
                     "The hand turns the key a quarter turn until it clicks, then lets go; the key stays in the lock."),
    "b10-week": shot("A small green seedling in a terracotta pot on a sunny windowsill, a man's hand tilting a small clear glass "
                     "of water over the soil",
                     "Water pours gently from the glass onto the soil around the seedling; the leaves tremble slightly."),
})


for _s in SHOTS.values():
    _s["sec"] = SEC
SHOTS["b01-walk"]["reframe"] = (0.0, 0.14, 0.86)     # an out-of-focus cheek at the top-right edge (faceless rule)


def refps(sids):
    """archive the 24 fps clips and re-render the same still + seed at 30 fps (no new motion seed)"""
    st = state()
    for sid in sids:
        st["s1"].pop(sid, None)
        for kind in ("preview", "final"):
            f = p(kind, f"{sid}.mp4")
            if os.path.exists(f):
                os.replace(f, f[:-4] + "_24fps.mp4")
    save(st)


def p(*a):
    path = os.path.join(RAW, *a)
    os.makedirs(os.path.dirname(path) if os.path.splitext(path)[1] else path, exist_ok=True)
    return path


def seed(*a):
    return int(hashlib.sha1(":".join(map(str, a)).encode()).hexdigest()[:8], 16) % 2**31


def state():
    f = p("state.json")
    return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {"pick": {}, "salt": {}, "s1": {}}


def save(st):
    json.dump(st, open(p("state.json"), "w", encoding="utf-8"), indent=1)


def ids(args):
    return [a for a in args if a in SHOTS] or list(SHOTS)


def picked(sid, st):
    return p("stills", f"{sid}_{st['pick'].get(sid, 'a')}.png")


def stills(sids):
    comfyctl.start(ENV)
    for sid in sids:
        for c in "ab":
            out = p("stills", f"{sid}_{c}.png")
            if not os.path.exists(out):
                rc.still(SHOTS[sid]["still"], out, w=SW, h=SH, seed=seed(sid, c))
    from PIL import Image
    files = [p("stills", f) for f in sorted(os.listdir(p("stills"))) if f.endswith(".png")]
    sheet = Image.new("RGB", (264 * len(files), 480), "white")
    for i, f in enumerate(files):
        sheet.paste(Image.open(f).convert("RGB").resize((264, 480)), (264 * i, 0))
    sheet.save(os.path.join(HERE, "broll", "contact.jpg"), quality=88)
    print("contact ->", os.path.join(HERE, "broll", "contact.jpg"), [os.path.basename(f) for f in files])


def previews(sids):
    st = state()
    comfyctl.start(ENV)
    tr = Tracer(os.path.join(ROOT, "runs", "flayel-beat", "trace.jsonl"), run_id="flayel-beat-previews")
    todo = [s for s in sids if not os.path.exists(p("preview", f"{s}.mp4"))]
    for sid in todo:
        rc.encode(SHOTS[sid]["act"])
    rc.encode(rc.LTX_NEG)
    if todo:
        comfyctl.start(ENV, force_restart=True)          # Gemma out of RAM before the DiT streams
    for sid in todo:
        s, still = SHOTS[sid], picked(sid, st)
        sd = seed(sid, "clip", st["salt"].get(sid, 0))
        key = ltx.shot_key(still, s["act"], s["sec"], sd, W, H, FPS, 1.0, 10) + "_" + ENV
        with tr.stage("stage1", shot=sid, env=ENV, key=key):
            ltx.stage1(still, s["act"], key, seconds=s["sec"], seed=sd, w=W, h=H, fps=FPS, img_strength=1.0,
                       img_compression=10, preview_mp4=p("preview", f"{sid}.mp4"))
        st = state()
        st["s1"][sid] = key
        save(st)


def finals(sids):
    st = state()
    comfyctl.start(ENV)
    os.makedirs(PUB, exist_ok=True)
    for sid in sids:
        out = p("final", f"{sid}.mp4")
        if not os.path.exists(out) and sid in st["s1"]:
            s = SHOTS[sid]
            ltx.stage2(picked(sid, st), s["act"], st["s1"][sid], out, seconds=s["sec"],
                       seed=seed(sid, "clip", st["salt"].get(sid, 0)), w=W, h=H, fps=FPS, img_compression=10)
        if os.path.exists(out):
            to30(sid)


def fix(sid, instruction):
    """Plain-language repair of the picked still (Qwen-Image-Edit) -> next letter, auto-picked; then redo the clip."""
    comfyctl.start(ENV)
    st = state()
    src = picked(sid, st)
    nxt = "abcdefgh"["abcdefgh".index(st["pick"].get(sid, "a")) + 1]
    while os.path.exists(p("stills", f"{sid}_{nxt}.png")):
        nxt = "abcdefgh"["abcdefgh".index(nxt) + 1]
    rc.edit([src], instruction + " Keep everything else exactly the same.", p("stills", f"{sid}_{nxt}.png"),
            seed=seed(sid, "fix", nxt), size=(SW, SH))
    st["pick"][sid] = nxt
    save(st)
    print(sid, "->", nxt)


def redo(sids):
    st = state()
    for sid in sids:
        st["salt"][sid] = st["salt"].get(sid, 0) + 1
        st["s1"].pop(sid, None)
        for kind in ("preview", "final"):
            f = p(kind, f"{sid}.mp4")
            if os.path.exists(f):
                os.replace(f, f[:-4] + f"_fail{st['salt'][sid]}.mp4")
    save(st)


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "pick":
        st = state()
        for a in args:
            k, v = a.split("=")
            st["pick"][k] = v
        save(st)
    elif cmd == "stills":
        stills(ids(args))
    elif cmd == "previews":
        previews(ids(args))
    elif cmd == "finals":
        finals(ids(args))
    elif cmd == "redo":
        redo(ids(args))
    elif cmd == "fix":
        fix(args[0], args[1])
    elif cmd == "decimate":
        for sid in ids(args):
            decimate(sid)
    elif cmd == "to30":
        comfyctl.start(ENV)
        for sid in ids(args):
            to30(sid)
    elif cmd == "refps":
        refps(ids(args))
        previews(ids(args))
        finals(ids(args))
    elif cmd == "all":
        stills(ids(args))
        previews(ids(args))
        finals(ids(args))
