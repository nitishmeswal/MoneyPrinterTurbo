"""Build the Nice Mind map "How a video is made on this PC" (.vmind = zip of content.json + preview.jpg + media/).

Writes the .vmind to the Desktop; --lib also installs it into Nice Mind's own library folder.
Numbers come from realdrama/series/intime/run.log, the Claude Code transcripts and the files on disk (2026-12-01).
"""
import json, os, uuid, zipfile, shutil, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PICS = os.path.join(HERE, "pics")
THEME_ID = 194  # the colourful theme the user picked for their own "ai video" map
THEME = json.load(open(rf"C:\Program Files\Nice Mind\data\flutter_assets\packages\nice_mind_common\assets\theme\{THEME_ID}", encoding="utf-8"))
LAYOUT = 8      # 8 = balanced mind map (branches on both sides); 0 = everything on the right
TITLE = "How a video is made on this PC"
VMIND = os.path.join(os.path.expanduser("~"), "Desktop", TITLE + ".vmind")
if "--out" in sys.argv:
    VMIND = sys.argv[sys.argv.index("--out") + 1]
LIB = os.path.join(os.environ["APPDATA"], "ZHANGAN LTD", "Nice Mind", "Document")
FIXED_ID = "5e1f0c3a-7d2b-4c11-9a6e-7a1d0e9c2b44"  # stable so re-runs replace the same library entry

media = {}  # media name -> source jpg


def pic(name, w):
    src = os.path.join(PICS, name + ".jpg")
    im = Image.open(src)
    key = str(1796200000000000 + len(media) + 1)
    media[key] = src
    return {"src": key, "width": w, "height": round(im.height * w / im.width)}


def n(text, *kids, note=None, img=None):
    d = {"id": str(uuid.uuid4()), "text": text, "x": 0.0, "y": 0.0}
    if note: d["note"] = note
    if img: d["images"] = [img]
    node = {"data": d}
    if kids: node["children"] = list(kids)
    return node


def bar(pct, width=16):
    k = round(pct * width / 100)
    return "█" * k + "░" * (width - k)


YOU, CLAUDE, PC = "🧑 <b>YOU</b>", "🤖 <b>CLAUDE</b>", "💻 <b>PC</b>"

# measured shares (see the notes on each node)
H_PC, H_CL, H_YOU = 15.2, 2.6, 1.0
T = H_PC + H_CL + H_YOU
P_PC, P_CL, P_YOU = (round(100 * h / T) for h in (H_PC, H_CL, H_YOU))

root = n(
    f"<b>{TITLE}</b><br>TIME HI PAISA HAI · 10 episodes · measured<br>🧑 you · 🤖 Claude · 💻 PC",
    # ---------------------------------------------------------------- 1
    n(f"1 · Idea + style  —  {YOU}",
      n("Brief: the movie idea 'time is money' as a viral Hindi drama, 10 reels × 60 s",
        note="Your first message (30 Nov): 10 reels, 60 s each, Hindi brainrot style, talking characters, dramatic and hooky."),
      n("Style reference: instafetch-media-1.mp4 → people with object heads, slow push-ins, dense dialogue"),
      n("Your corrections along the way: not Dexter-based · this exact style · fix blur + jitter · explain the story, celebrate the unlock · 'faster but not better'"),
      n(f"{CLAUDE} reads the reference (transcript + frames) → STORY.md bible")),
    # ---------------------------------------------------------------- 2
    n(f"2 · Story + script  —  {CLAUDE}",
      n("Original plot 'Purani Ghadi': everyone's watch unlocks at 18, Mohan's never does"),
      n("scripts.py: 10 episodes, 101 shots, written as plain text"),
      n("One line per shot: SHOT WHO/mood: Devanagari || Hinglish {how it's said}",
        note="Real line from e06:\nCLOSE TINA/shock: सौ साल?! मोहन... तू पागल है? || Sau saal?! Mohan... tu pagal hai? {gasping}\n\nDevanagari = what Whisper checks the audio against. Hinglish = the subtitle."),
      n("Clock cues move the counters: [xfer MOHAN>TINA 100y]"),
      n("run.py script → SCRIPT.md (generated, never hand-edited)")),
    # ---------------------------------------------------------------- 3
    n(f"3 · Cast + look  —  {CLAUDE} writes, {PC} draws",
      n("Watch-head cast: Mohan brass wind-up · Maa pocket watch · Tina pink digital · Seth + Vicky gold · Inspector stopwatch · Ret Baba hourglass"),
      n("common.py: CAST / LOOK / VOICE — the same words go into every prompt, so faces and voices stay the same"),
      n("A name in CAPS inside a prompt is swapped for that character's full description")),
    # ---------------------------------------------------------------- 4
    n(f"4 · Speech probe  —  {PC}",
      n("4 test clips: Hindi written in Devanagari vs Roman letters"),
      n("Whisper scored both 0.97 → Devanagari chosen (13 min)"),
      n("If the Hindi had come out garbled, the batch stops here instead of wasting 100+ renders")),
    # ---------------------------------------------------------------- 5
    n(f"5 · Still pictures  —  {PC} · Z-Image-Turbo",
      n("2 candidate pictures per shot, ~12 s each (~4 min per episode)", img=pic("still", 130)),
      n("Contact sheet per episode → pick a or b", img=pic("contact_top", 220)),
      n("Bad picture → reroll (new seed) or repair it with Qwen-Image-Edit")),
    # ---------------------------------------------------------------- 6
    n(f"6 · Video + voice in one pass  —  {PC} · LTX-2.5",
      n("Picture AND sound come out together: lip-synced Hindi, sound effects, room tone. No text-to-speech."),
      n("8 draft steps at 352×640 → ×2 upscale → 3 refine steps at 704×1280, 24 fps, up to 7 s per clip"),
      n("22-billion-parameter model (~17.8 GB) streamed from RAM into the 12 GB GPU"),
      n("Old setup (cu128): 28–49 min of clips per episode",
        n("New MPT2 setup (cu130): 12–13 min per episode (measured 2.4× faster)"))),
    # ---------------------------------------------------------------- 7
    n(f"7 · Automatic checks  —  {PC}",
      n("Whisper listens to every clip and scores it against the script"),
      n("Motion + jerk meter catches shaky clips"),
      n("Fail → re-render with a new seed automatically (14 times in this series)")),
    # ---------------------------------------------------------------- 8
    n(f"8 · Post + cut  —  {PC}",
      n("heads.py (BiRefNet) finds every watch head, frame by frame"),
      n("Time counters drawn on top: green / amber / red, LOCKED, FROZEN, ± transfers", img=pic("final6", 130)),
      n("Hook text, dips to black, subtitles, end card 'DROP A 🧡 FOR PART N'"),
      n("Cut → 1080×1920 mp4 in realdrama/out/intime/")),
    # ---------------------------------------------------------------- 9
    n(f"9 · Quality check  —  {CLAUDE} + {YOU}",
      n(f"{CLAUDE}: frame sheets of every shot (90 picture sheets looked at)"),
      n(f"{CLAUDE}: speechqc.py — strict Whisper score, odd stress, broken pauses"),
      n(f"{YOU}: watched it and said 'faster but not better' → clones + morphing heads found", img=pic("final34", 130)),
      n(f"{YOU}: picked the voices by ear ('cbaaaa' → keep A). Ears beat the metric.")),
    # ---------------------------------------------------------------- 10
    n(f"10 · Fix the cause, not the clip  —  {CLAUDE} → {PC}",
      n("Re-rolling seeds fixed only 8 of 18 shots → the cause was the prompt wording"),
      n("Background crowd copied the cast → no people in the background"),
      n("'the others listen' added a 3rd person → name the one listener"),
      n("'look at each other' invented partners → only the painted eyes move"),
      n("A voice from off-screen got a clone → 'the other voice comes from outside the frame'"),
      n("4 fix passes + a final touch, ~5 h of rendering; lessons saved in CLAUDE.md for the next show")),
    # ---------------------------------------------------------------- 11
    n(f"11 · Deliver  —  {PC} + {YOU}",
      n("10 finals, 44–62 s each, 1080×1920, speech score 0.93–0.99"),
      n("Ready in realdrama/out/intime/"),
      n(f"{YOU} decide: post it, or send it back")),
    # ---------------------------------------------------------------- who did what
    n("📊 <b>WHO DID HOW MUCH</b> (this series)",
      n("By time",
        n(f"{PC}  <b>{P_PC} %</b>  (≈ {H_PC:.0f} h)<br>{bar(P_PC)}",
          note="From realdrama/series/intime/run.log: probe + first sample 2.0 h, stills 0.7 h, e01-e06 4.9 h, e07-e10 + 18 reclips on MPT2 2.6 h, 4 fix passes + final touch 4.5 h, plus voice A/B and repair renders (~0.6 h)."),
        n(f"{CLAUDE}  <b>{P_CL} %</b>  (≈ {H_CL} h)<br>{bar(P_CL)}",
          note="From the Claude Code transcripts of the intime sessions: time between steps (when under 5 minutes) added up. 1,137 turns, 628 tool actions (214 commands, 203 edits, 123 reads, 35 new files)."),
        n(f"{YOU}  <b>{P_YOU} %</b>  (≈ {H_YOU:.0f} h, estimate)<br>{bar(P_YOU)}",
          note="9 messages (~620 words) plus watching the samples, a raw clip, the 10 finals and the voice A/B reel. This part is not logged, so it is an estimate.")),
      n("By role",
        n(f"{YOU} = direction + taste: the idea, the style, 5 course-corrections, the final say"),
        n(f"{CLAUDE} = writer + engineer + reviewer: story, 101 shots, 2,059 lines of code, 90 picture sheets, root-cause fixes"),
        n(f"{PC} = every pixel and every sound: 225 stills, ~230 clip renders (101 kept), Whisper checks, head tracking, 10 cuts")),
      n("The PC does most of the hours, but every big fix started from your note")),
    # ---------------------------------------------------------------- the machine
    n("🖥️ <b>THE MACHINE</b>",
      n("RTX 5070 laptop GPU, 12 GB VRAM (runs hot: 82 °C at 100 % fan)"),
      n("ComfyUI (headless) + models on C:\\AI — the fast NVMe drive"),
      n("Raw stills, clips and checks on D:\\intime-raw (slow HDD, fine for storage)"),
      n("Python engine: realdrama/engine (build.py, comfy.py, avcut.py)"),
      n("Claude Code in VS Code: writes the code, runs every command, looks at the frames")),
)

sheet = {"theme": THEME, "root": root, "title": "Video pipeline", "android_style": THEME_ID,
         "android_layout": LAYOUT, "background": "#FF333333", "isFreeLayout": False, "isTierSameWidth": False}
doc = {"current": 0, "fileType": "MindMap", "sheets": [sheet], "docVersion": 3}


def make_preview(dst):
    if os.path.exists(os.path.join(HERE, "preview.jpg")):
        shutil.copy(os.path.join(HERE, "preview.jpg"), dst)
    else:
        Image.new("RGB", (400, 300), (51, 51, 51)).save(dst, quality=85)


def write_folder(folder):
    if os.path.isdir(folder):
        shutil.rmtree(folder)
    os.makedirs(os.path.join(folder, "media"))
    json.dump(doc, open(os.path.join(folder, "content.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump({"fileType": "MindMap"}, open(os.path.join(folder, "v_metadata.json"), "w"))
    make_preview(os.path.join(folder, "preview.jpg"))
    for k, src in media.items():
        shutil.copy(src, os.path.join(folder, "media", k))


stage = os.path.join(HERE, "build")
write_folder(stage)
with zipfile.ZipFile(VMIND, "w", zipfile.ZIP_DEFLATED) as z:
    z.write(os.path.join(stage, "content.json"), "content.json")
    z.write(os.path.join(stage, "preview.jpg"), "preview.jpg")
    for k in media:
        z.write(os.path.join(stage, "media", k), "media/" + k)
print("vmind ->", VMIND, "| shares", P_PC, P_CL, P_YOU)
if "--lib" in sys.argv:
    dst = os.path.join(LIB, f"{TITLE}_{FIXED_ID}")
    write_folder(dst)
    print("library ->", dst)
