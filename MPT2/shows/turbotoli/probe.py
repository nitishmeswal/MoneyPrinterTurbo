"""TURBO TOLI probe, run before any season render (lesson from intime: test the speech + look on 4 clips, not 130).

1. design: two ORIGINAL face concepts x 3 heroes x 2 seeds -> probe/design.jpg
   A = headlight eyes + bumper mouth   B = LED face band across the grille (digital eyes + mouth)
   Reject any still whose eyes sit in the windshield (that is another franchise's signature look).
2. speech: 4 LTX clips on cu130 -> Whisper (ComfyUI stopped) -> probe/speech.json
   car A speaking, car B speaking, Rakshak helmet (no mouth) speaking, narrator voice-over.

    .venv\\Scripts\\python.exe MPT2\\shows\\turbotoli\\probe.py design
    .venv\\Scripts\\python.exe MPT2\\shows\\turbotoli\\probe.py speech
"""
import difflib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
sys.path.insert(0, HERE)
import comfyctl  # noqa: E402
import ltx  # noqa: E402
import season as m  # noqa: E402
from comfyctl import rc  # noqa: E402
from tracelog import Tracer  # noqa: E402

OUT = os.path.join(HERE, "probe")
FACE_B = ("Across its front grille runs a glowing LED face band, a dark glass strip where two simple bright digital eyes "
          "and a small digital mouth light up; its headlights are ordinary lamps; its windshield is clear tinted glass "
          "reflecting the sky.")
HEROES = {"KITTU": "college", "BHOLA": "chai", "RANI": "market"}
# v1 (A, B) failed 12/12: Z-Image draws cartoon eyes in the windshield whatever the prompt says (another franchise's
# signature look) -> v2 concept C: car mode is a real-looking vehicle with NO face (the team keeps a low profile);
# a glowing team-colour light strip in the grille pulses when it speaks. Faces only exist as Rakshak helmet visors.
FACE_C = ("It is a realistic-looking vehicle in a stylised 3D world: dark tinted windshield glass reflecting the sky and "
          "trees, clean bodywork, and one slim glowing light strip in its grille in its team colour.")
COLOR = {"KITTU": "red", "BHOLA": "yellow", "RANI": "green"}
WORLD = "The streets are filled only with vehicles of every kind; every shop sign shows simple pictures instead of words."
LINE = ("KITTU", "पहला दिन, पहला लेक्चर... और मैं फिर लेट! || Pehla din, pehla lecture... aur main phir late!", "panicked, fast")
TR = Tracer(os.path.join(HERE, "..", "..", "runs", "turbotoli", "trace.jsonl"), run_id="probe")


def still_prompt(key, place, face):
    return (f"{m.LOOK} Setting: {m.PLACES[place]}. Centre of the frame, a three-quarter front view of "
            f"{key.split(':')[0]}: {m.CAST[key]}. {face} It looks straight ahead with a lively expression.")


def still_prompt_c(key, place, sd):
    face = FACE_C.replace("its team colour", COLOR[key])
    return (f"{m.LOOK} Setting: {m.PLACES[place]}. {WORLD} Centre of the frame, a three-quarter front view of "
            f"{m.CAST[key].replace(', kind tired eyes', '').replace(', cheeky eyes', '')}. {face}")


def design(version="v2"):
    os.makedirs(OUT, exist_ok=True)
    comfyctl.start("cu130")
    paths = []
    for key, place in HEROES.items():
        for sd in (11, 12, 13, 14):
            p = os.path.join(OUT, f"{key}_C_{sd}.png")
            if not os.path.exists(p):
                with TR.stage("design_still", shot=f"{key}_C_{sd}", env="cu130"):
                    rc.still(still_prompt_c(key, place, sd), p, w=m.W, h=m.H, seed=sd)
            paths.append(p)
    from PIL import Image, ImageDraw
    tw, th = 200, 364
    sheet = Image.new("RGB", (tw * 4, (th + 22) * 3), "white")
    d = ImageDraw.Draw(sheet)
    for i, p in enumerate(paths):
        x, y = (i % 4) * tw, (i // 4) * (th + 22)
        sheet.paste(Image.open(p).convert("RGB").resize((tw, th)), (x, y + 22))
        d.text((x + 4, y + 5), os.path.basename(p)[:-4], fill="black")
    sheet.save(os.path.join(OUT, f"design_{version}.jpg"), quality=90)


def clip_prompt(who_desc, line, speaker_key, offscreen=False, armour=False):
    deva = line[1].split("||")[0].strip()
    voice = m.SPEAKER[speaker_key]
    say = (f'A narrator, {voice}, says ({line[2]}): "{deva}"' if offscreen
           else f'{line[0]}, in {voice}, says ({line[2]}): "{deva}"')
    tail = "" if offscreen else f" Only {line[0]} speaks."
    acting = m.ACTING_RAKSHAK if armour else m.ACTING
    return (f"{m.OPENING} {m.LOOK} {who_desc} {acting} {say}{tail} City ambience and engine sounds. No music.")


def speech():
    comfyctl.start("cu130")
    plan = {
        "car_C": (os.path.join(OUT, "KITTU_C_13.png"),
                  clip_prompt("KITTU, the tiny red hatchback, idles in the college road, rocking slightly on his wheels.", LINE, "KITTU")),
        "narrator": (os.path.join(OUT, "BHOLA_C_12.png"),
                     clip_prompt("The old yellow-and-black taxi waits quietly at the chai tapri.",
                                 ("NARRATOR", "इस शहर की हर गाड़ी का एक राज़ है... || Is shehar ki har gaadi ka ek raaz hai...", "deep, dramatic"),
                                 "NARRATOR", offscreen=True)),
    }
    helmet = os.path.join(OUT, "KITTU_r_11.png")
    if not os.path.exists(helmet):
        rc.still(f"{m.LOOK} Setting: {m.PLACES['market']}. Centre of the frame, KITTU in armoured form: {m.CAST['KITTU:r']}. "
                 "He stands facing us, one sword lowered.", helmet, w=m.W, h=m.H, seed=11)
    plan["helmet"] = (helmet, clip_prompt("KITTU in red armour stands in the market, his visor glowing.",
                                          ("KITTU", "ये तो... मज़ेदार है! || Ye toh... mazedaar hai!", "amazed, breathless"), "KITTU",
                                          armour=True))
    for name, (still, prompt) in plan.items():
        rc.encode(prompt)
    rc.encode(rc.LTX_NEG)
    comfyctl.start("cu130", force_restart=True)
    for name, (still, prompt) in plan.items():
        out = os.path.join(OUT, f"speech_{name}.mp4")
        if os.path.exists(out):
            continue
        key = ltx.shot_key(still, prompt, 5, 21, m.W, m.H, m.FPS, 1.0, 10) + "_cu130"
        with TR.stage("probe_s1", shot=name, env="cu130"):
            ltx.stage1(still, prompt, key, seconds=5, seed=21, w=m.W, h=m.H, fps=m.FPS, img_strength=1.0, img_compression=10)
        with TR.stage("probe_s2", shot=name, env="cu130"):
            ltx.stage2(still, prompt, key, out, seconds=5, seed=21, w=m.W, h=m.H, fps=m.FPS, img_compression=10)
    comfyctl.stop()
    from faster_whisper import WhisperModel
    wm = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
    norm = lambda t: "".join(ch for ch in t if ch.isalnum())
    want = {"car_C": LINE[1], "helmet": "ये तो... मज़ेदार है!", "narrator": "इस शहर की हर गाड़ी का एक राज़ है..."}
    res = {}
    for name in plan:
        segs, _ = wm.transcribe(os.path.join(OUT, f"speech_{name}.mp4"), language="hi", beam_size=5)
        heard = " ".join(s.text.strip() for s in segs)
        target = want[name].split("||")[0]
        res[name] = {"heard": heard, "score": round(difflib.SequenceMatcher(None, norm(target), norm(heard)).ratio(), 2)}
    json.dump(res, open(os.path.join(OUT, "speech.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    {"design": design, "speech": speech}[sys.argv[1]]()
