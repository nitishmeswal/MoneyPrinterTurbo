"""The viral-shorts slate: 30 series x 5 days = 150 specs, written to specs/<play|mech>/<id>.json.

    python viral-shorts/catalog.py

Ids are <code>-<slug>-d<day> (i = interactive, p = physics). Each day has its own title and seed,
so a series keeps its template (DAY n badge, question title, same look) but never plays the same twice.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SPECS = ROOT / "specs"

PLAY_TAGS = "#dailysensory #braintest #reflex #challenge #focus"
MECH_TAGS = "#dailysensory #physics #satisfying #simulation #oddlysatisfying"
PLAY_MUSIC = {"bpm": 124, "root": 45, "mode": "minor", "style": "drive", "gain": 0.26}
MECH_MUSIC = {"bpm": 112, "root": 47, "mode": "minor", "style": "drive", "gain": 0.3}

# code, slug, format, series heading, 5 titles (one per day), caption
PLAY = [
    ("i01", "levels", "levels", "Stop On Green: 10 Levels",
     ["Can You Reach Level 10?", "Only 1% Reach Level 10", "How Far Can You Get?", "Level 10 Is 2 Frames", "Beat All 10 Levels?"],
     "Pause on green ⏸️ Every level is faster and the zone gets smaller. What level did you reach? 👇"),
    ("i02", "fakeout", "fakeout", "Stop On Green: Fake-Out",
     ["Don't Get Tricked", "It Will Trick You", "Can You Beat The Trick?", "Trust The Green?", "It Lies. Stop On Green."],
     "Pause on green… if you can 😈 Every round has a trick. Which one got you? 👇"),
    ("i03", "double", "double", "Double Stop",
     ["Stop BOTH On Green?", "Two Bars. One Pause.", "Only 3 Frames Work", "Can You Do Both?", "Both Green. One Chance."],
     "Two bars, one pause ⏸️ Both have to be green on the same frame. Did you get one? 👇"),
    ("i04", "reaction", "reaction", "Reaction Test",
     ["How Fast Are You?", "Test Your Reaction Time", "Beat 200 Milliseconds?", "Faster Than 250 ms?", "Don't Fall For It"],
     "Pause the second it turns GREEN ⚡ Your paused frame shows your time. Comment your ms 👇"),
    ("i05", "gauge", "gauge", "Pressure Test",
     ["Don't Blow It Up", "Stop It At MAX", "Can You Save The Boiler?", "One Frame From Boom", "Hit MAX. Not Boom."],
     "Pause in the MAX band or the boiler blows 💥 Which round did you save? 👇"),
    ("i06", "rules", "stroop-rules", "Rule Switch Test",
     ["Your Brain Will Glitch", "Can You Follow The Rules?", "The Rules Keep Changing", "Beat This Brain Test?", "Only Geniuses Finish This"],
     "Say it out loud 🧠 The rule changes twice. How far did you get? 👇"),
    ("i07", "arrows", "arrow-stroop", "Arrow Test",
     ["Which Way Is It?", "Your Brain Will Lie", "Follow The Arrow", "Don't Read The Word", "Can You Beat It?"],
     "Say where the ARROW points, not what it says ➡️ Then the rule flips. Comment your score 👇"),
    ("i08", "vision", "vision", "Colour Vision Test",
     ["How Good Are Your Eyes?", "Find The Different Colour", "Only Eagles Pass Level 12", "Spot The Odd Square", "Test Your Colour Vision"],
     "Find the one square that's different 👁️ 2 seconds per level. What level did you reach? 👇"),
    ("i09", "changed", "changed", "What Changed?",
     ["Something Will Change", "Did You Notice It?", "Watch Closely", "Can You Spot The Change?", "Most People Miss This"],
     "Watch closely 👀 Something changes right in front of you. Did you see it? Be honest 👇"),
    ("i10", "gold", "gold", "Count The Gold",
     ["Count The Gold Flashes", "How Many Gold Flashes?", "Don't Count The Orange", "Can You Keep Count?", "Count Only The Gold"],
     "Count only the GOLD flashes ✨ not the orange ones. Comment your 3 numbers 👇"),
    ("i11", "path", "memory-path", "Memory Path",
     ["Remember The Path?", "A, B, C Or D?", "How Good Is Your Memory?", "Follow The Path", "Can You Remember It?"],
     "Remember the path 🧠 then pick A, B, C or D. Comment your score 👇"),
    ("i12", "hoop", "hoop", "Pause In The Hoop",
     ["Pause It In The Hoop", "Only A Few Frames", "Can You Catch It?", "Pause At The Perfect Moment", "Get All 5 In?"],
     "Pause when the ball is INSIDE the hoop ⏸️ It's only in there for a few frames. How many did you get? 👇"),
    ("i13", "read", "speed-read", "Speed Read",
     ["Can You Read This Fast?", "Read At 900 Words/Min?", "Speed Reading Test", "Can You Read 1200 WPM?", "Faster Than Your Brain?"],
     "Read every word 📖 then answer. It gets faster every round. Comment your score 👇"),
    ("i14", "stare", "stare", "Stare At The Dot",
     ["Stare At The Dot", "Your Eyes Will Trick You", "This Is Black And White", "Watch It Turn Colour", "Don't Look Away"],
     "Stare at the dot for 18 seconds 👁️ Don't move your eyes. What did you see? 👇"),
]

MECH = [
    ("p01", "multiplier", "multiplier", "Ball Multiplier",
     ["Guess The Final Number", "1 Ball. How Many Now?", "How Many Balls At The End?", "Will It Reach 1000?", "Guess Before It Ends"],
     "1 ball goes in 🔵 Every gate multiplies it… or not. Guess the final number before it ends 👇"),
    ("p02", "traps", "mult-traps", "Multiplier vs Traps",
     ["How Many Survive?", "Hundreds Of Balls vs Traps", "Will Any Survive?", "Guess The Survivors", "Who Makes It Out?"],
     "Multiply first, then the traps 🪚 How many make it to the end? Guess 👇"),
    ("p03", "press", "press", "Hydraulic Press",
     ["Press vs 55 Marbles", "Press vs Rubber Ball", "Press vs Glass Block", "Press vs Wooden Tower", "Press vs Jelly Cube"],
     "The press goes down to 50 tons 🗜️ Will it survive? YES or NO 👇"),
    ("p04", "room", "crusher-room", "Crusher Room",
     ["Will It Escape The Room?", "Escape Before It Crushes?", "The Walls Are Closing In", "Find The Exit In Time?", "Escape Or Get Crushed?"],
     "The walls close in every second 😬 One way out. Will it escape? YES or NO 👇"),
    ("p05", "corridor", "trap-corridor", "Booby Trap Run",
     ["Which Ball Survives?", "Pick Your Ball", "10 Balls. 6 Traps.", "Who Makes It To The End?", "Last One Standing?"],
     "Blades, crushers, trapdoors 🪓 Pick your ball before they start 👇"),
    ("p06", "bridge", "bridge", "Bridge Load Test",
     ["How Many Balls To Break It?", "When Will It Snap?", "Guess The Breaking Point", "Steel Bridge vs Balls", "Will It Hold?"],
     "Balls keep pouring onto the bridge 🌉 Guess how many it takes to break it 👇"),
    ("p07", "galton", "galton", "1000 Ball Drop",
     ["Which Bin Gets The Most?", "Guess The Winning Bin", "Watch The Curve Appear", "Pick A Bin", "Where Do They Land?"],
     "Hundreds of balls, one board of pegs 📊 Which bin gets the most? Pick a number 👇"),
    ("p08", "pegs", "plinko", "Peg Drop",
     ["Where Will It Land?", "Can It Hit 1000?", "Beat 1000 Points?", "Middle Or Edge?", "Jackpot Or Zero?"],
     "5 balls, real bounces 🎯 Can they beat 1000 points? Guess the total 👇"),
    ("p09", "chain", "chain", "Chain Reaction",
     ["Will It Ring The Bell?", "Will The Chain Finish?", "Does It Make It?", "One Push. Will It Work?", "Watch It Till The End"],
     "One push starts it all 🔔 Will it ring the bell at the end? YES or NO 👇"),
    ("p10", "pendulum", "pendulum", "Pendulum Wave",
     ["Wait For It…", "Watch The Pattern Appear", "15 Pendulums. One Pattern.", "This Is Real Physics", "So Satisfying"],
     "Every pendulum is a little longer than the last 🎵 Wait for the pattern… 👇"),
    ("p11", "tower", "jenga", "Block Tower",
     ["Which Block Drops It?", "When Will It Fall?", "Guess The Fatal Block", "How Many Pulls?", "Will It Stand?"],
     "One block at a time 🧱 Which pull brings it down? Comment the number 👇"),
    ("p12", "standing", "last-standing", "Last Ball Standing",
     ["Which Colour Survives?", "Pick Your Colour", "Who Gets Knocked Off?", "Last One Wins", "Survive The Hammer?"],
     "The hammer keeps spinning 🔨 Which colour is the last one standing? Pick yours 👇"),
    ("p13", "shredder", "shredder", "Shredder Drop",
     ["Will Any Survive?", "How Many Escape?", "Shredder vs 40 Balls", "Guess The Survivors", "Can Any Bounce Out?"],
     "Two rollers, no mercy ⚙️ How many bounce out alive? Guess 👇"),
    ("p14", "scale", "scale", "Balance Scale War",
     ["Which Side Wins?", "Red Or Blue?", "Heavier Or Bigger?", "Who Tips It?", "Pick A Side"],
     "Two colours rain into two pans ⚖️ Which side hits the floor? Pick one 👇"),
    ("p15", "hourglass", "hourglass", "Hourglass Race",
     ["Which Empties First?", "Pick An Hourglass", "Wide Or Narrow?", "Which One Wins?", "Guess The Winner"],
     "Three hourglasses, different necks ⏳ Which one empties first? Pick 1, 2 or 3 👇"),
    ("p16", "trapdoor", "trapdoor", "Trapdoor Lottery",
     ["How Many Are Left?", "100 Balls. 10 Trapdoors.", "Who Survives The Floor?", "Guess The Survivors", "Will Any Be Left?"],
     "Every few seconds a trapdoor opens 🕳️ How many are left at the end? Guess 👇"),
]


# later days of series that keep going (day 6+); earlier days keep their ids and seeds
EXTRA_TITLES = {
    "i01": ["Can You Clear Level 10?", "Only Legends Reach 10", "How Far Can You Get?", "Beat All 10 Levels?"],
    "i03": ["Both Green? Prove It.", "Two Bars. One Frame.", "Can You Do Both?", "Stop BOTH On Green?"],
    "p05": ["12 New Traps. Who Survives?", "12 Traps. Pick Your Ball", "Last Ball Standing?", "Which Ball Survives?"],
}

# one-off upgrades of a single day (a new track, a new title) without touching the rest of its series
OVERRIDES = {
    "p05-corridor-d4": {"format": "trap-gauntlet", "title": "12 Traps. Who Survives?",
                        "caption": "10 balls, 12 traps 🪚 Sweeping saws, swinging maces, crushers and trapdoors. Pick your ball before they start 👇"},
    "p05-corridor-d5": {"format": "trap-gauntlet", "title": "12 Traps. Last One Standing?", "avoid": ["LIME"],
                        "caption": "10 balls, 12 traps 🪚 Every ramp tries to kill them. Pick your ball before they start, who makes it to the end? 👇"},
    # day 6: people were beating it -> much faster, new colours (zone stays green: it's the rule)
    "i01-levels-d6": {"speedMul": 1.65, "look": {"bg": "#050506", "bg2": "#1A0B26", "glow": "rgba(255,138,28,0.10)",
                      "accent": "#FF8A1C", "needle": "#FF8A1C", "trackBar": ["#3D1660", "#1C0930", "rgba(155,80,230,0.85)"]}},
    "i03-double-d6": {"speedMul": 1.6, "look": {"bg": "#050506", "bg2": "#1A0B26", "glow": "rgba(255,138,28,0.10)",
                      "accent": "#FF8A1C", "needle": "#FF8A1C", "trackBar": ["#3D1660", "#1C0930", "rgba(155,80,230,0.85)"]}},
    "i01-levels-d7": {"speedMul": 1.75, "look": {"bg": "#050506", "bg2": "#1A0B26", "glow": "rgba(255,138,28,0.10)",
                      "accent": "#FF8A1C", "needle": "#FF8A1C", "trackBar": ["#3D1660", "#1C0930", "rgba(155,80,230,0.85)"]}},
    "i03-double-d7": {"speedMul": 1.7, "look": {"bg": "#050506", "bg2": "#1A0B26", "glow": "rgba(255,138,28,0.10)",
                      "accent": "#FF8A1C", "needle": "#FF8A1C", "trackBar": ["#3D1660", "#1C0930", "rgba(155,80,230,0.85)"]}},
    "i01-levels-d8": {"speedMul": 1.8, "look": {"bg": "#050506", "bg2": "#1A0B26", "glow": "rgba(255,138,28,0.10)",
                      "accent": "#FF8A1C", "needle": "#FF8A1C", "trackBar": ["#3D1660", "#1C0930", "rgba(155,80,230,0.85)"]}},
    "i03-double-d8": {"speedMul": 1.75, "look": {"bg": "#050506", "bg2": "#1A0B26", "glow": "rgba(255,138,28,0.10)",
                      "accent": "#FF8A1C", "needle": "#FF8A1C", "trackBar": ["#3D1660", "#1C0930", "rgba(155,80,230,0.85)"]}},
    "i01-levels-d9": {"speedMul": 1.85, "look": {"bg": "#050506", "bg2": "#1A0B26", "glow": "rgba(255,138,28,0.10)",
                      "accent": "#FF8A1C", "needle": "#FF8A1C", "trackBar": ["#3D1660", "#1C0930", "rgba(155,80,230,0.85)"]}},
    "i03-double-d9": {"speedMul": 1.8, "look": {"bg": "#050506", "bg2": "#1A0B26", "glow": "rgba(255,138,28,0.10)",
                      "accent": "#FF8A1C", "needle": "#FF8A1C", "trackBar": ["#3D1660", "#1C0930", "rgba(155,80,230,0.85)"]}},
    "p05-corridor-d9": {"format": "trap-gauntlet", "asmr": True, "avoid": ["LIME", "BLUE", "ORANGE", "CYAN", "GREEN"],
                        "caption": "10 balls, 12 traps 🪚 Sound ON for every saw and crusher 🎧 Pick your ball before they start, who survives? 👇"},
    "p05-corridor-d8": {"format": "trap-gauntlet", "layout": 2, "asmr": True, "avoid": ["LIME", "BLUE", "ORANGE", "CYAN"],
                        "caption": "10 balls, 12 traps 🪚 Sound ON for every saw and crusher 🎧 Pick your ball before they start, who survives? 👇"},
    "p05-corridor-d7": {"format": "trap-gauntlet", "asmr": True, "avoid": ["LIME", "BLUE", "ORANGE"],
                        "caption": "10 balls, 12 traps 🪚 Sound ON for every saw and crusher 🎧 Pick your ball before they start, who survives? 👇"},
    "p05-corridor-d6": {"format": "trap-gauntlet", "layout": 2, "asmr": True, "avoid": ["LIME", "BLUE"],
                        "caption": "10 balls, 12 brand new traps 🪚 Listen to every saw and crusher 🎧 Pick your ball before they start, who survives? 👇"},
}

BREAK_TAGS ="#dailysensory #brickbreaker #satisfying #gaming #oddlysatisfying"
BREAK_MUSIC = {"bpm": 128, "root": 45, "mode": "minor", "style": "drive", "gain": 0.26}
# Break The Vault: one layout per day, with the ending it should aim for (the seed search finds a close one)
BREAKER = [
    ("vault", "Can It Break In?", "yes", 12),
    ("funnel", "Through The Funnel?", "no", 9),
    ("pipe", "Up The Pipe. Then Chaos.", "yes", 8),
    ("twin", "Two Vaults. One Clock.", "no", 7),
    ("core", "Break The Core?", "yes", 7),
    ("vault", "Can It Break In Again?", "no", 10),
]
BREAK_CAPTION = "One way in 🔒 Once the ball is inside it can't get out… and the power-ups do the rest. Will it clear the vault in time? YES or NO 👇"


def write_breaker() -> int:
    out = SPECS / "breaker"
    out.mkdir(parents=True, exist_ok=True)
    for day, (layout, title, prefer, entry) in enumerate(BREAKER, 1):
        vid = f"b01-vault-d{day}"
        spec = {"id": vid, "idea": "vault", "series": "Break The Vault", "format": "breaker", "engine": "breaker", "account": "play", "day": day,
                "title": title, "caption": BREAK_CAPTION, "hashtags": BREAK_TAGS, "music": BREAK_MUSIC,
                "layout": layout, "prefer": prefer, "entry": entry, "seed0": 910000 + day * 97}
        (out / f"{vid}.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
    return len(BREAKER)


CUPS_TITLES = ["Find The Magic Ball", "Only 1% Pass Level 4", "Don't Blink"]
CUPS_CAPTION = "Find the magic ball 🔮 ❤️ LIKE = Cup 1 · 🔁 REPOST = Cup 2 · 💬 COMMENT = Cup 3. 4 levels, how many did you get? 👇"
CUPS_TAGS = "#dailysensory #cupgame #findtheball #braintest #challenge"
SPIN = [  # image, character, title
    ("tungtung", "Tung Tung Tung Sahur", "Fix Tung Tung Tung Sahur"),
    ("tralalero", "Tralalero Tralala", "Catch The Perfect Tralalero"),
    ("bombardiro", "Bombardiro Crocodilo", "Pause On The Perfect Frame"),
    ("ballerina", "Ballerina Cappuccina", "Can You Fix Ballerina?"),
]
SPIN_CAPTION = "Pause when all 4 rings line up 🌀 It gets faster every 5 seconds and only ONE frame per speed is perfect. What speed did you catch {name} on? 👇"
SPIN_TAGS = "#dailysensory #italianbrainrot #brainrot #pausechallenge #challenge"


def write_games() -> int:
    n = 0
    for group, rows in (("cups", CUPS_TITLES), ("spin", SPIN)):
        out = SPECS / group
        out.mkdir(parents=True, exist_ok=True)
        for day, row in enumerate(rows, 1):
            if group == "cups":
                vid = f"c01-cups-d{day}"
                spec = {"id": vid, "idea": "cups", "series": "Magic Ball", "format": "cups", "engine": "cups", "account": "play", "day": day,
                        "title": row, "caption": CUPS_CAPTION, "hashtags": CUPS_TAGS, "seed0": 930000 + day * 97}
            else:
                img, name, title = row
                vid = f"s01-spin-d{day}"
                spec = {"id": vid, "idea": "spin", "series": "Perfect Frame", "format": "spin", "engine": "spin", "account": "play", "day": day,
                        "title": title, "caption": SPIN_CAPTION.format(name=name), "hashtags": SPIN_TAGS, "music": PLAY_MUSIC,
                        "image": img, "character": name, "seed0": 950000 + day * 97}
            (out / f"{vid}.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
            n += 1
    return n


PIXEL = [  # picture, title
    ("sunset", "Pause When It's Pixel Perfect"),
]
PIXEL_CAPTION = "Pause when every pixel snaps into place 🎨 It speeds up every 5 seconds and only ONE frame per speed is pixel perfect. What speed did you catch it on? 👇"
PIXEL_TAGS = "#dailysensory #pixelart #pausechallenge #satisfying #challenge"


def write_pixel() -> int:
    out = SPECS / "pixel"
    out.mkdir(parents=True, exist_ok=True)
    for day, (pic, title) in enumerate(PIXEL, 1):
        vid = f"x01-pixel-d{day}"
        spec = {"id": vid, "idea": "pixel", "series": "Pixel Perfect", "format": "pixel", "engine": "pixel", "account": "play", "day": day,
                "title": title, "caption": PIXEL_CAPTION, "hashtags": PIXEL_TAGS, "picture": pic, "seed0": 970000 + day * 97}
        (out / f"{vid}.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
    return len(PIXEL)


RINGS = [  # title
    "1000 Rings. 1000 Meme Sounds",
    "Every Ring = A Meme Sound",
    "1000 Rings. Sound ON",
    "Which Meme Got You?",
]
RINGS_CAPTION = "Every ring it escapes plays a meme sound 🔊 Sound ON. Which one got you? 👇"
RINGS_TAGS = "#dailysensory #memesounds #satisfying #funny #oddlysatisfying"


def write_rings() -> int:
    out = SPECS / "rings"
    out.mkdir(parents=True, exist_ok=True)
    for day, title in enumerate(RINGS, 1):
        vid = f"r01-meme-rings-d{day}"
        spec = {"id": vid, "idea": "meme-rings", "series": "1000 Rings", "format": "rings", "engine": "rings", "account": "play", "day": day,
                "title": title, "caption": RINGS_CAPTION, "hashtags": RINGS_TAGS, "seed0": 990000 + day * 97}
        (out / f"{vid}.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
    return len(RINGS)


def write():
    n = write_breaker() + write_games() + write_pixel() + write_rings()
    for group, rows, tags, music, account in (("play", PLAY, PLAY_TAGS, PLAY_MUSIC, "play"), ("mech", MECH, MECH_TAGS, MECH_MUSIC, "mech")):
        out = SPECS / group
        out.mkdir(parents=True, exist_ok=True)
        for k, (code, slug, fmt, series, titles, caption) in enumerate(rows):
            titles = titles + EXTRA_TITLES.get(code, [])
            for day in range(1, len(titles) + 1):
                vid = f"{code}-{slug}-d{day}"
                spec = {"id": vid, "idea": slug, "series": series, "format": fmt, "engine": group, "account": account, "day": day,
                        "title": titles[day - 1], "caption": caption, "hashtags": tags, "music": music,
                        "seed0": (200 + int(code[1:]) * 10 + (0 if group == "play" else 500)) * 1000 + day * 97}
                spec.update(OVERRIDES.get(vid, {}))
                (out / f"{vid}.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
                n += 1
    print(f"wrote {n} specs")


if __name__ == "__main__":
    write()
