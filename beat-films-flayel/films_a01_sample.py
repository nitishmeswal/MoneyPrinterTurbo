"""FLAYEL beat-films: the scripts. One film = one beat-films world + its song window + a story told in scenes.

A scene sits on the song's REAL beat grid (beats are song beat indices, from beat-films-v2 analysis):
    S(mode, beats, copy, rate=..., tin=..., tier=..., **x)
mode   a world mode (noir: headline, flashlight, ransom, meter, board) or a shared Flayel mode
       (screen, vox, broll, sting, fend; see motion/src/flayel.tsx)
copy   one entry per state (a state changes every `rate` beats); "*word" = the accent word (blue chip)
x      scene extras: real footage `src` + `crop`/`keys`, `events` (filled from the take's click log), Vox `prop`,
       `title`, `stamp`, b-roll `src`, newspaper `mast`...
Every claim must come from the product (flayel.com, the app, flayel-api facts in voxstyle/series/flayel/bible.py).
"""

def S(mode, beats, copy=(), rate=None, tin=None, tier=None, **x):
    return dict(mode=mode, beats=beats, copy=list(copy), rate=rate or beats, tin=tin, tier=tier, x=x)


DAILY = dict(mast='The Daily Prompt', dateline=['THE INTERNET', 'NEW CHAT EDITION', 'FREE'])

FILMS = [
    dict(id='A01-your-ai-forgets', song='18-trunks', world='noir', start=0, fade=2.4,
         title='YOUR AI FORGETS',
         idea='A case file: the AI keeps losing your project. Evidence, a ransom note of what it lost, the 15-minute '
              'dump on the clock, then Flayel connects every clue into one memory and hands it to every AI.',
         scenes=[
             # ---- 0:00 hook (quiet intro): the newspaper slams in, then the evidence in the dark
             S('headline', 8, ['YOUR AI|FORGOT YOUR|*PROJECT', '*AGAIN.'], rate=4, tin='cut', **DAILY),
             S('flashlight', 8, ['EXHIBIT A: A BRAND-NEW AI CHAT.', 'IT KNOWS NOTHING ABOUT YOUR PROJECT.'], rate=4,
               tin='shutter', big=1.45, imgs=['crops/blank-chat.png', 'crops/desk.png', 'crops/blank-chat.png'],
               labels=['A: NEW CHAT', 'B: 2 AM', 'C: NEW CHAT #47', 'D', 'E', 'F']),
             # ---- 0:07 the drop: what it lost, glued together like a ransom note
             S('ransom', 8, ['VISION?', 'STACK?', 'DECISIONS?', 'GONE.'], rate=2, tin='flash'),
             S('meter', 8, ['15-MIN|CONTEXT DUMP', '*EVERY NEW CHAT'], rate=4, tin='shutter'),
             S('broll', 8, ["Projects don't die *loudly.", 'They just go *quiet.'], rate=4, tin='cut',
               src='broll/a01-desk.mp4', from_=0.15),
             # ---- 0:17 the turn: the shiny bird, once, into the badge
             S('sting', 8, ['remembers.'], tin='flash', tier=1),
             # ---- 0:20 the fix: every clue on one board, strings to FLAYEL (the memory layer)
             S('board', 8, ['VISION', 'STACK', 'DECISIONS', 'PROGRESS', 'SHIP SCORE'], rate=1, tin='cut',
               hub='FLAYEL', title='ONE MEMORY FOR YOUR PROJECT'),
             S('screen', 8, ['All of it, in *one place.', 'Your *Project Brain.'], rate=4, tin='shutter', tier=1,
               src='rec/app-brain.mp4', from_=0.6, crop=[292, 78, 670, 489], crop2=[300, 222, 560, 409],
               frame='evidence', tag='THE FIX: PROJECT BRAIN', bg='radial-gradient(circle at 50% 38%, #3a3226, #0b0a09 72%)'),
             S('vox', 8, ['CLAUDE', 'CHATGPT', 'CURSOR', '*GEMINI'], rate=1.5, tin='cut', tier=1,
               title='HANDED TO EVERY AI', prop='brain', stamp='SAME MEMORY'),
             S('screen', 12, ['Tap the *bird.', 'Your project, *injected.'], rate=6, tin='shutter', tier=1,
               src='rec/bird-inject.mp4', from_=0.9,
               keys=[[0, [560, 262, 880, 628]], [2.7, [560, 262, 880, 628]], [3.4, [505, 250, 660, 471]], [5.0, [515, 262, 620, 443]]],
               frame='evidence', tag='THE BIRD: ONE TAP', bg='radial-gradient(circle at 50% 38%, #3a3226, #0b0a09 72%)'),
             # ---- 0:35 payoff: the same newspaper, the other headline
             S('headline', 4, ['AI REMEMBERS|YOUR|*PROJECT'], rate=4, tin='cut', **DAILY),
             # ---- 0:37 end card
             S('fend', 12, ['Your AI tools forget.', 'Flayel remembers.', 'PROJECT CONTINUITY FOR AI BUILDERS'], rate=4,
               tin='dissolve', tier=1),
         ]),
]
