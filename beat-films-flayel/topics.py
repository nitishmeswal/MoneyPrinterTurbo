"""Series A: the 10 explainer topics (what Flayel is + its vision). Each topic is played through 10 song worlds.

One topic = one story in fixed slots (the director, films.py, maps slots to each world's modes):
  hook    2 states, the problem headline ("|" = line break, "*word" = accent)
  evid    the problem shown: 2 lines + real screenshots (imgs for photo worlds) + a screen (for screen worlds)
  drop    4 single words on the drop
  stat    2 states, a number / clock line
  broll   the MPT2 shot (broll.py) + 2 caption-pill lines
  sting   the line under the shiny bird
  fix     5 items that all connect to FLAYEL (board / list worlds) + a title
  proof1  real product footage (PROOFS key) + 2 captions
  vox     the Vox paper insert: title, cut-out prop, 3-4 tags, stamp
  proof2  real product footage + 2 captions
  payoff  1 state, the callback headline
  end     3 lines on the flayel.com end card
Facts: flayel.com, the app (demo project "Beam"), flayel-api code facts (voxstyle/series/flayel/bible.py).
"""

# ------------------------------------------------------------------ real product footage (flayel-videos/2026-11-14)
# rec/*.mp4 coordinates are 1440x900 CSS px (event times = video time); shots/*.png are 2880x1800 (2x coordinates)
PROOFS = {
    'brain': dict(src='rec/app-brain.mp4', from_=0.6, crop=[292, 78, 670, 489], crop2=[300, 222, 560, 409]),
    'brain-vision': dict(src='rec/app-brain.mp4', from_=11.6, crop=[300, 220, 720, 525], crop2=[310, 330, 600, 438]),
    'inject': dict(src='rec/bird-inject.mp4', from_=0.9, long=True,
                   keys=[[0, [505, 230, 935, 668]], [2.7, [505, 230, 935, 668]], [3.4, [500, 250, 670, 479]], [5.0, [505, 262, 650, 464]]]),
    'insight': dict(src='rec/bird-insight.mp4', from_=1.2, long=True,
                    keys=[[0, [320, 175, 714, 528]], [2.6, [320, 175, 714, 528]], [3.3, [1048, 610, 392, 290], 'lock'], [5.0, [1048, 610, 392, 290], 'lock']]),
    'formats': dict(src='rec/live-formats.mp4', from_=8.0,
                    keys=[[0, [160, 330, 600, 429]], [1.3, [160, 330, 600, 429]], [2.0, [735, 75, 545, 390]], [4.0, [745, 90, 520, 372]]]),
    # crown: the page scrolls until ~8 s; the card is framed after it settles (fine grid 2026-12-02)
    'crown': dict(src='rec/app-crown.mp4', from_=8.4, crop=[290, 82, 445, 318], crop2=[290, 82, 445, 318]),
    'captures': dict(src='rec/app-captures.mp4', from_=3.6, crop=[300, 85, 720, 514], crop2=[305, 170, 700, 500]),
    'tasks': dict(src='rec/app-tasks.mp4', from_=0.9, crop=[303, 180, 620, 443], crop2=[310, 190, 560, 400]),
    'milestones': dict(src='rec/app-milestones.mp4', from_=1.0, long=True,
                       keys=[[0, [300, 90, 700, 500]], [2.6, [300, 90, 700, 500]], [3.2, [985, 570, 455, 325]], [5.0, [1000, 586, 440, 314]]]),
    # overview: still until 4.6 s (scrolls 4.6-6.8 s, measured); the Copy-context click at 2.7 s lands inside the window
    'overview': dict(src='rec/app-overview.mp4', from_=1.0, until=4.5, crop=[290, 100, 640, 457], crop2=[290, 100, 640, 457]),   # static: a tooltip floats in later
    'score': dict(src='shots/app-progress.png', crop=[610, 360, 1000, 714], crop2=[610, 860, 1000, 714]),
    'sessions': dict(src='shots/app-progress.png', crop=[1700, 1000, 1090, 778], crop2=[1705, 1010, 1040, 743]),
    'landing': dict(src='shots/live-landing-hero.png', crop=[1210, 120, 1480, 1057], crop2=[1240, 160, 1300, 929]),
    # fine grid 2026-12-03: 'REMEMBERS.' ends y~1040, headline starts ~1210, 'Restore Instantly' at ~1730; the gradient
    # headline is too light for the ink test, so the snapper had pulled the top into the line above -> hand-framed, nosnap
    'builders': dict(src='shots/live-landing-hero.png', crop=[160, 1110, 1040, 610], nosnap=True),
    'voice': dict(src='rec/live-voice.mp4', from_=17.5, crop=[230, 150, 1000, 714], crop2=[260, 180, 900, 643]),
    'blank': dict(src='shots/bird-ai-empty.png', crop=[1010, 400, 1300, 929], crop2=[1030, 440, 1260, 900]),
    'docs': dict(src='shots/bird-page.png', crop=[620, 160, 1680, 1200], crop2=[640, 190, 1600, 1143]),
    # Series B sources (stills = 2880x1800). Boxes are the intended framing; review_crops.py snaps them to gaps.
    'step-home': dict(src='shots/live-home.png', crop=[290, 190, 1480, 1057], crop2=[330, 200, 1300, 929]),
    'cards': dict(src='shots/live-cards.png', crop=[320, 170, 1440, 1029], crop2=[330, 180, 1320, 943]),
    'step-memory': dict(src='shots/live-step-memory.png', keys=[[0, [250, 180, 1545, 1103], 'lock'], [3.6, [190, 175, 1590, 1135], 'lock']]),   # fine grid: the brain panel starts at x 1820
    'step-personality': dict(src='shots/live-step-personality.png', crop=[290, 200, 1480, 1057], crop2=[330, 230, 1300, 929]),
    'step-brain': dict(src='shots/live-step-brain.png', crop=[290, 180, 1480, 1057], crop2=[330, 190, 1320, 943]),
    'week': dict(src='shots/app-week-after.png', crop=[1670, 315, 1155, 690]),   # static Thu-Sat + 'Re-plan all projects with AI' (a pan sliced the day columns mid-move)   # pan Mon-Wed -> Thu-Sat (fine grid 12-02); usage panel never in frame
    'auth': dict(src='shots/live-auth.png', crop=[900, 380, 1080, 1000], crop2=[930, 410, 1020, 944]),
    'connect': dict(src='shots/bird-connect.png', crop=[880, 360, 1130, 1080], crop2=[905, 385, 1080, 1032]),
    'dashboard': dict(src='shots/app-dashboard.png', crop=[525, 760, 1540, 810]),   # static Beam + Northstar + todos (a pan sliced the cards mid-move)   # pan the 3 project cards + todos; credits panel stays out
}

T = []


def topic(**k):
    T.append(k)


topic(id='A01', slug='your-ai-forgets', title='YOUR AI FORGETS',
      hook=['YOUR AI|FORGOT YOUR|*PROJECT', '*AGAIN.'],
      evid=dict(lines=['A brand-new AI chat.', 'It knows *nothing about your project.'], imgs=['crops/blank-chat.png', 'crops/a01-desk.png', 'crops/blank-chat.png'], screen='blank'),
      drop=['VISION?', 'STACK?', 'DECISIONS?', 'GONE.'],
      stat=['15-MIN|CONTEXT DUMP', '*EVERY|NEW CHAT'],
      broll=dict(id='a01-desk', lines=["Projects don't die *loudly.", 'They just go *quiet.']),
      sting='remembers.',
      fix=dict(items=['VISION', 'STACK', 'DECISIONS', 'PROGRESS', 'SHIP SCORE'], title='ONE MEMORY FOR YOUR PROJECT'),
      proof1=dict(p='brain', cap=['All of it, in *one place.', 'Your *Project Brain.'], tag='THE FIX: PROJECT BRAIN'),
      vox=dict(title='HANDED TO EVERY AI', prop='brain', items=['CLAUDE', 'CHATGPT', 'CURSOR', '*GEMINI'], stamp='SAME MEMORY'),
      proof2=dict(p='inject', cap=['Tap the *bird.', 'Your project, *injected.'], tag='THE BIRD: ONE TAP'),
      payoff='AI REMEMBERS|YOUR|*PROJECT',
      end=['Your AI tools forget.', 'Flayel remembers.'])

topic(id='A02', slug='not-another-ai-tool', title='NOT ANOTHER AI TOOL',
      hook=['NOT ANOTHER|*AI TOOL', 'PROMISE.'],
      evid=dict(lines=['You already have *ChatGPT.', 'And Claude. And *Cursor.'], imgs=['crops/blank-chat.png', 'crops/a02-tools.png', 'crops/builders.png'], screen='blank'),
      drop=['NOT A|CHATBOT', 'NOT A|DASHBOARD', 'NOT A|NEW IDE', '*A MEMORY.'],
      stat=['KEEP YOUR|AI TOOLS', '*ADD ONE|MEMORY'],
      broll=dict(id='a02-tools', lines=['Keep the tools you *use.', 'Give them *one memory.']),
      sting='sits underneath.',
      fix=dict(items=['CHATGPT', 'CLAUDE', 'CURSOR', 'GEMINI', 'PERPLEXITY'], title='ONE MEMORY UNDER ALL OF THEM'),
      proof1=dict(p='builders', cap=['Project continuity', 'for *AI builders.'], tag='FLAYEL.COM'),
      vox=dict(title='WHAT IT KEEPS', prop='safe', items=['YOUR VISION', 'YOUR STACK', 'YOUR DECISIONS', '*YOUR PROGRESS'], stamp='MEMORY'),
      proof2=dict(p='inject', cap=['Open *any AI.', 'Tap. *Remembered.'], tag='WORKS IN YOUR AI'),
      payoff='KEEP YOUR|TOOLS. ADD|*MEMORY.',
      end=['Not another AI tool.', 'The memory under all of them.'])

topic(id='A03', slug='models-change', title='MODELS CHANGE. YOUR VISION STAYS.',
      hook=['A NEW|MODEL.|*AGAIN.', 'SMARTER.|STILL|*BLANK.'],
      evid=dict(lines=['Every new model starts *blank.', 'Your vision lives in *your head.'], imgs=['crops/blank-chat.png', 'crops/a03-notebook.png', 'crops/voice.png'], screen='blank'),
      drop=['SMARTER', 'FASTER', 'NEWER', '*FORGOT.'],
      stat=['MODELS|KEEP CHANGING', '*YOUR VISION|SHOULDN\'T'],
      broll=dict(id='a03-notebook', lines=['The vision is the *scarce part.', 'Keep it *safe.']),
      sting='keeps your vision.',
      fix=dict(items=['ONE-LINER', 'WHO IT\'S FOR', 'THE PROBLEM', 'THE INSIGHT', 'NORTH STAR'], title='YOUR VISION, KEPT'),
      proof1=dict(p='brain-vision', cap=['The *North Star.', 'Written *once.'], tag='VISION BUCKET'),
      vox=dict(title='THE BEST MODEL OF THE DAY', prop='telescope', items=['READS IT', 'BUILDS IT', '*SHIPS IT'], stamp='YOUR VISION'),
      proof2=dict(p='inject', cap=['Any new *model.', 'Same *vision.'], tag='ONE TAP'),
      payoff='MODELS|CHANGE. VISION|*STAYS.',
      end=['Models change.', 'Your vision stays.'])

topic(id='A04', slug='one-memory-every-ai', title='ONE MEMORY, EVERY AI',
      hook=['CLAUDE READS|*XML', 'CURSOR READS|*BULLETS'],
      evid=dict(lines=['Same project.', 'Every AI reads it *differently.'], imgs=['crops/formats.png', 'crops/a04-key.png', 'crops/blank-chat.png'], screen='blank'),
      drop=['XML', 'BULLETS', 'PROSE', '*UNIVERSAL'],
      stat=['5 FORMATS', '*1 CLICK'],
      broll=dict(id='a04-key', lines=['One click *copies.', 'The version your tool *reads best.']),
      sting='speaks them all.',
      fix=dict(items=['UNIVERSAL', 'CLAUDE', 'GPT', 'CURSOR', 'GEMINI'], title='ONE BRAIN, FIVE DIALECTS'),
      proof1=dict(p='formats', cap=['Pick your *tool.', 'The context *rewrites.'], tag='LIVE ON FLAYEL.COM'),
      vox=dict(title="WHAT'S IN THE BLOCK", prop='gears', items=['VISION', 'STACK', 'DECISIONS', '*SHIP SCORE'], stamp='ONE BRAIN'),
      proof2=dict(p='inject', cap=['Or let the *bird', 'drop it *in.'], tag='THE BIRD'),
      payoff='ONE BRAIN.|FIVE|*DIALECTS.',
      end=['One memory.', 'Every AI.'])

topic(id='A05', slug='context-dump', title='THE 15-MINUTE CONTEXT DUMP',
      hook=['15 MINUTES.|*EVERY CHAT.', 'STILL|*TYPING.'],
      evid=dict(lines=['Explaining your project.', '*Again. And again.'], imgs=['crops/blank-chat.png', 'crops/a05-hourglass.png', 'crops/blank-chat.png'], screen='blank'),
      drop=['TYPE', 'PASTE', 'EXPLAIN', '*REPEAT'],
      stat=['15:00|THE DUMP', '*0:01|ONE TAP'],
      broll=dict(id='a05-hourglass', lines=['Four new chats a day.', 'An *hour, gone.']),
      sting='does it in one tap.',
      fix=dict(items=['VISION', 'STACK', 'DECISIONS', 'PROGRESS', 'LAST SESSION'], title='ALREADY WRITTEN'),
      proof1=dict(p='overview', cap=['Copy the *context.', 'Paste it *anywhere.'], tag='ONE CLICK'),
      vox=dict(title='4 CHATS × 15 MIN', prop='hourglass', items=['CHAT 1', 'CHAT 2', 'CHAT 3', '*CHAT 4'], stamp='1 HOUR'),
      proof2=dict(p='inject', cap=['Or tap the *bird.', 'Context *in.'], tag='ZERO TYPING'),
      payoff='STOP|*RE-EXPLAINING.',
      end=['Stop re-explaining.', 'Start building.'])

topic(id='A06', slug='projects-die-quietly', title='PROJECTS DIE QUIETLY',
      hook=["PROJECTS|DON'T|*CRASH.", 'THEY GO|*QUIET.'],
      evid=dict(lines=['You meant to come *back.', "You *didn't."], imgs=['crops/a06-dust.png', 'crops/blank-chat.png', 'crops/sessions.png'], screen='blank'),
      drop=['DAY 1', 'DAY 7', 'DAY 30', '*SILENCE'],
      stat=['ACTIVE THIS WEEK|10 POINTS', '*QUIET A MONTH|0 POINTS'],
      broll=dict(id='a06-dust', lines=["Most projects don't *fail.", 'They get *forgotten.']),
      sting='keeps the pulse.',
      fix=dict(items=['SESSIONS', 'CAPTURES', 'TASKS', 'MILESTONES', 'PICK UP HERE'], title='THE THREAD STAYS'),
      proof1=dict(p='sessions', cap=['Every session *logged.', 'Your *momentum.'], tag='SESSIONS'),
      vox=dict(title='HOW A PROJECT STAYS ALIVE', prop='seedling', items=['CAPTURE', 'LOG', 'SHIP', '*REPEAT'], stamp='FRESH'),
      proof2=dict(p='captures', cap=['Even *thinking counts.', 'Fresh on *paper days.'], tag='CAPTURES'),
      payoff='KEEP IT|*ALIVE.',
      end=['Projects die quietly.', "Yours won't."])

topic(id='A07', slug='your-ide-reads-it', title='YOUR IDE READS IT',
      hook=['YOUR IDE|CAN READ|*YOUR PROJECT', '*NOW.'],
      evid=dict(lines=['New session in your IDE.', '*Zero context.'], imgs=['crops/blank-chat.png', 'crops/a07-plug.png', 'crops/overview.png'], screen='blank'),
      drop=['LIST', 'READ', 'OPEN', '*LOG'],
      stat=['1 TOKEN', '*EVERY|IDE'],
      broll=dict(id='a07-plug', lines=['Connect *once.', 'With a personal *token.']),
      sting='speaks MCP.',
      fix=dict(items=['PROJECTS', 'CONTEXT', 'DRAFTS', 'INBOX', 'SESSIONS'], title='FLAYEL OVER MCP'),
      proof1=dict(p='overview', cap=['Claude Code *reads it.', 'Cursor *reads it.'], tag='YOUR CONTEXT'),
      vox=dict(title='AN IDEA ON YOUR PHONE', prop='microphone', items=['SAY IT', 'FLAYEL', '*IDE INBOX'], stamp='IN YOUR IDE'),
      proof2=dict(p='sessions', cap=['The AI logs the *session.', 'The next tool starts *there.'], tag='LOGGED BACK'),
      payoff='YOUR IDE|ALREADY|*KNOWS.',
      end=['Your IDE reads it.', 'Every session.'])

topic(id='A08', slug='ship-score', title="A SCORE YOU CAN'T FAKE",
      hook=['HOW FAR|ALONG ARE|*YOU?', '*REALLY?'],
      evid=dict(lines=['Vibes say *almost done.', 'Nobody *measured.'], imgs=['crops/a08-checklist.png', 'crops/score.png', 'crops/blank-chat.png'], screen='tasks'),
      drop=['MEMORY', 'SESSIONS', 'RECENCY', '*TRACTION'],
      stat=['0 TO 100', '*SHIP|SCORE'],
      broll=dict(id='a08-checklist', lines=['Every point is something you *did.', 'No AI *guesses it.']),
      sting='keeps score.',
      fix=dict(items=['MEMORY 20', 'SESSIONS 15', 'RECENCY 10', 'EXECUTION 20', 'PROGRESS 13', 'TRACTION 22'], title='A FORMULA, NOT A GUESS'),
      proof1=dict(p='score', cap=['Where the score *comes from.', 'Point by *point.'], tag='SHIP SCORE'),
      vox=dict(title='GO QUIET FOR A MONTH', prop='trophy', items=['RECENCY 10', '6', '3', '*0'], stamp='SHIP IT'),
      proof2=dict(p='milestones', cap=['Record a *milestone.', 'It *counts.'], tag='MILESTONES'),
      payoff='SHIP YOUR|WAY|*UP.',
      end=["You can't vibe your way up.", 'You ship your way up.'])

topic(id='A09', slug='the-crown', title='A COFOUNDER WHO READ EVERYTHING',
      hook=['A COFOUNDER|WHO READ|*EVERYTHING', '*REAL?'],
      evid=dict(lines=['Your AI read *nothing.', 'Not your notes. Not your *decisions.'], imgs=['crops/blank-chat.png', 'crops/a09-chess.png', 'crops/crown.png'], screen='blank'),
      drop=['NOTES', 'DECISIONS', 'THOUGHTS', '*EVERYTHING'],
      stat=['PAPER SHIPS', '*FIRST|STEPS'],
      broll=dict(id='a09-chess', lines=['It reads your whole *project.', 'Then names the *next move.']),
      sting='has a Crown.',
      fix=dict(items=['VISION', 'CAPTURES', 'SESSIONS', 'TASKS', 'NEXT MOVE'], title='THE CROWN READS IT ALL'),
      proof1=dict(p='crown', cap=['The *Crown.', 'Your next *move.'], tag='THE CROWN'),
      vox=dict(title='PAPER SHIPS', prop='paperboat', items=['A THOUGHT', 'A DECISION', 'A FEATURE', '*FIRST STEPS'], stamp='FOLDED IN'),
      proof2=dict(p='captures', cap=['Captured on a *walk.', 'Folded *in.'], tag='CAPTURES'),
      payoff='A COFOUNDER|THAT|*REMEMBERS.',
      end=['A cofounder who read everything.', "That's the Crown."])

topic(id='A10', slug='the-bird', title='THE BIRD ON EVERY PAGE',
      hook=['YOUR PROJECT:|*ONE TAB.', 'YOUR WORK:|*FIFTY.'],
      evid=dict(lines=['Docs. Chats. *Tabs.', 'None of them know your *project.'], imgs=['crops/docs.png', 'crops/a10-trackpad.png', 'crops/blank-chat.png'], screen='docs'),
      drop=['CHATGPT', 'CLAUDE', 'GEMINI', '*PERPLEXITY'],
      stat=['50 TABS', '*1 BIRD'],
      broll=dict(id='a10-trackpad', lines=['It lives on *every page.', 'One *tap.']),
      sting='is on every page.',
      fix=dict(items=['INJECT', 'INSIGHT', 'SAVE', 'ANY TAB', 'YOUR CONTEXT'], title='ONE BIRD, EVERY PAGE'),
      proof1=dict(p='insight', cap=['Reading *docs?', 'Ask the *bird.'], tag='INSIGHT'),
      vox=dict(title='WORKS WITH', prop='megaphone', items=['CHATGPT', 'CLAUDE', 'GEMINI', '*PERPLEXITY'], stamp='SAME BIRD'),
      proof2=dict(p='inject', cap=['New *chat?', 'Tap. *Injected.'], tag='INJECT'),
      payoff='YOUR MEMORY.|*ONE TAP|AWAY.',
      end=['Your memory,', 'one tap away.'])

TOPICS = {t['id']: t for t in T}

# ------------------------------------------------------------------ Series B: start here (beginners + who else it's for)
TB = []


def topic_b(**k):
    TB.append(k)


topic_b(id='B01', slug='say-it', title="SAY IT, DON'T TYPE IT",
        hook=['YOUR BEST IDEA|CAME IN|*THE SHOWER', 'NOW|*TYPE IT ALL?'],
        evid=dict(lines=['Ideas show up when you *can\'t type.', 'On a walk. Mid-*call.'], imgs=['crops/b01-walk.png', 'crops/blank-chat.png', 'crops/voice.png'], screen='blank'),
        drop=['WALK', 'SHOWER', 'CALL', '*GONE'],
        stat=['JUST|*TALK', 'NO ACCOUNT|*NEEDED'],
        broll=dict(id='b01-walk', lines=['Say what you\'re *building.', 'Flayel fills it *in.']),
        sting='listens.',
        fix=dict(items=['WHAT IT IS', "WHO IT'S FOR", 'THE STACK', "WHAT'S NEXT", 'DRAFT CARD'], title='SPEAK YOUR PROJECT'),
        proof1=dict(p='voice', cap=['Talk. It *listens.', 'The project *fills in.'], tag='SPEAK YOUR PROJECT'),
        vox=dict(title='EVERY IDEA GETS A CARD', prop='', items=['TALK', 'CARD', 'SIGN UP', '*SAVED'], stamp='NOTHING LOST'),
        proof2=dict(p='cards', cap=['Every idea, a *card.', 'Kept until you *sign up.'], tag='DRAFT CARDS'),
        payoff='TALK FIRST.|IT\'S *SAVED.',
        end=["Say it, don't type it.", "It's already saved."])

topic_b(id='B02', slug='five-steps', title='YOUR FIRST FIVE STEPS',
        hook=['NEW TO|*FLAYEL?', 'FIVE STEPS.|ONE|*BRAIN.'],
        evid=dict(lines=['Every new AI chat starts *blank.', 'Let\'s fix that *once.'], imgs=['crops/blank-chat.png', 'crops/b02-steps.png', 'crops/brainready.png'], screen='blank'),
        drop=['PROJECT', 'MEMORY', 'PERSONALITY', '*MOMENTUM'],
        stat=['5 STEPS', '*1 BRAIN'],
        broll=dict(id='b02-steps', lines=['Answer what you *can.', 'Skip the rest for *now.']),
        sting='builds your brain.',
        fix=dict(items=["WHAT YOU'RE BUILDING", 'FIRST 3 BUCKETS', 'HOW IT THINKS', "WHAT'S NEXT", 'BRAIN READY'], title='FIVE STEPS'),
        proof1=dict(p='step-memory', cap=['Fill the first *three.', '*Not sure yet? Skip it.'], tag='STEP 2: MEMORY'),
        vox=dict(title='WHAT YOU GET', prop='', items=['VISION', 'SHIP SCORE', 'A RHYTHM', '*A BRAIN'], stamp='READY'),
        proof2=dict(p='step-brain', cap=['Your brain is *ready.', 'Every AI can *read it.'], tag='STEP 5: YOUR BRAIN'),
        payoff='FIVE STEPS.|*DONE.',
        end=['Five steps.', 'Your project, remembered.'])

topic_b(id='B03', slug='project-brain', title='WHAT GOES IN A PROJECT BRAIN',
        hook=['WHAT DOES|YOUR AI NEED|*TO KNOW?', '*SIX THINGS.'],
        evid=dict(lines=['You explain it *differently.', 'Every *single time.'], imgs=['crops/blank-chat.png', 'crops/b03-buckets.png', 'crops/score.png'], screen='blank'),
        drop=['VISION', 'ARCHITECTURE', 'DECISIONS', '*FEEDBACK'],
        stat=['6 BUCKETS', '*FILL 3|TO START'],
        broll=dict(id='b03-buckets', lines=['Six buckets. One *project.', 'Start with *three.']),
        sting='keeps all six.',
        fix=dict(items=['VISION', 'ARCHITECTURE', 'PROGRESS', 'DECISIONS', 'USER FEEDBACK', 'MONETIZATION'], title='ONE PROJECT BRAIN'),
        proof1=dict(p='brain', cap=['Six *buckets.', 'Each one *fresh.'], tag='PROJECT BRAIN'),
        vox=dict(title='THE NORTH STAR', prop='', items=['ONE-LINER', "WHO IT'S FOR", 'THE PROBLEM', '*INSIGHT'], stamp='VISION'),
        proof2=dict(p='brain-vision', cap=['Start with the *vision.', 'The rest *fills in.'], tag='VISION BUCKET'),
        payoff='SIX BUCKETS.|*ONE BRAIN.',
        end=['Six buckets.', 'Every AI reads them.'])

topic_b(id='B04', slug='personalities', title='PICK HOW YOUR MEMORY THINKS',
        hook=['COFOUNDER|OR|*ACCOUNTANT?', '*YOU PICK.'],
        evid=dict(lines=['Every AI thinks about your project *the same way.', 'Yours *isn\'t the same.'], imgs=['crops/personality.png', 'crops/b04-lens.png', 'crops/blank-chat.png'], screen='blank'),
        drop=['LAUNCHER', 'EXPLORER', 'GROWER', '*SCALER'],
        stat=['6 PERSONALITIES', '*SWITCH|ANY TIME'],
        broll=dict(id='b04-lens', lines=['Same project.', 'A different *lens.']),
        sting='thinks your way.',
        fix=dict(items=['LAUNCHER', 'EXPLORER', 'GROWER', 'SCALER', 'ARTISAN', 'OPERATOR'], title='SIX WAYS TO THINK'),
        proof1=dict(p='step-personality', cap=['Pick the one that sounds like *you.', 'Switch *any time.'], tag='MEMORY PERSONALITY'),
        vox=dict(title='THE LAUNCHER', prop='', items=['SMALL', 'SHIPPING', 'FIRST SALE', '*NO DELAYS'], stamp='YOUR LENS'),
        proof2=dict(p='brain', cap=['Thinks as *The Launcher.', 'Every bucket, *your way.'], tag='PROJECT BRAIN'),
        payoff='YOUR PROJECT.|*YOUR LENS.',
        end=['Same project.', 'Six ways to think.'])

topic_b(id='B05', slug='shower-thought', title='SHOWER THOUGHT TO SHIPPED',
        hook=['THE IDEA|HITS ON|*A WALK', 'THEN IT|*VANISHES.'],
        evid=dict(lines=['Notes app. DMs. *Your head.', 'None of it reaches your *AI.'], imgs=['crops/b05-thought.png', 'crops/blank-chat.png', 'crops/crown.png'], screen='blank'),
        drop=['THOUGHT', 'DECISION', 'PAPER SHIP', '*FOLDED IN'],
        stat=['CAPTURE IN|*SECONDS', 'FOLD INTO|*MEMORY'],
        broll=dict(id='b05-thought', lines=['A thought on a *walk.', 'Into your *project.']),
        sting='catches it.',
        fix=dict(items=['A THOUGHT', 'A DECISION', 'A PAPER SHIP', 'FOLD IT IN', 'FIRST STEPS'], title='THINKING COUNTS'),
        proof1=dict(p='captures', cap=['Capture it before it *scatters.', 'A *paper ship.'], tag='CAPTURES'),
        vox=dict(title='WHERE IT GOES', prop='', items=['CAPTURE', 'FOLD', 'CROWN', '*FIRST STEP'], stamp='SHIPPED'),
        proof2=dict(p='crown', cap=['The Crown *reads it.', 'Then names the *next step.'], tag='THE CROWN'),
        payoff='THINKING|*COUNTS.',
        end=['Shower thought.', 'Shipped.'])

topic_b(id='B06', slug='not-a-coder', title='NOT A CODER? STILL A BUILDER.',
        hook=['NOT A|*CODER?', 'STILL A|*BUILDER.'],
        evid=dict(lines=['Building something long *with AI?', 'It forgets you *too.'], imgs=['crops/b06-builder.png', 'crops/cards.png', 'crops/builders.png'], screen='blank'),
        drop=['A STARTUP', 'A CLIENT JOB', 'A CHANNEL', '*A THESIS'],
        stat=['IF YOU BUILD|*WITH AI', "IT'S A|*PROJECT"],
        broll=dict(id='b06-builder', lines=['No code *needed.', 'Just your *project.']),
        sting='is for builders.',
        fix=dict(items=['FOUNDERS', 'FREELANCERS', 'CREATORS', 'STUDENTS', 'TEAMS OF ONE'], title='PROJECT CONTINUITY FOR AI BUILDERS'),
        proof1=dict(p='step-home', cap=['Name it. Say *where it is.', 'Idea. Building. *Beta.'], tag='WHAT ARE YOU BUILDING?'),
        vox=dict(title='BUILT WITH AI', prop='', items=['A STARTUP', 'A CLIENT JOB', 'A CHANNEL', '*A THESIS'], stamp='A PROJECT'),
        proof2=dict(p='cards', cap=['Three ideas. *Three cards.', 'All *kept.'], tag='DRAFT CARDS'),
        payoff='IF YOU BUILD|IT WITH AI,|*IT COUNTS.',
        end=['Not a coder?', 'Still a builder.'])

topic_b(id='B07', slug='switch-ais', title='SWITCH AIs WITHOUT STARTING OVER',
        hook=['NEW AI.|*START OVER?', '*NOT ANYMORE.'],
        evid=dict(lines=['Every AI keeps its *own memory.', 'Switch, and it\'s *gone.'], imgs=['crops/blank-chat.png', 'crops/b07-switch.png', 'crops/formats.png'], screen='blank'),
        drop=['CHATGPT', 'CLAUDE', 'GEMINI', '*CURSOR'],
        stat=['YOUR MEMORY', '*GOES WITH|YOU'],
        broll=dict(id='b07-switch', lines=['Switch *tools.', 'Keep the *memory.']),
        sting='goes with you.',
        fix=dict(items=['UNIVERSAL', 'CLAUDE', 'GPT', 'CURSOR', 'GEMINI'], title='ONE MEMORY, ANY MODEL'),
        proof1=dict(p='formats', cap=['Pick the new *tool.', 'Same *context.'], tag='FIVE FORMATS'),
        vox=dict(title='MEMORY THAT MOVES', prop='', items=['TOOL A', 'TOOL B', 'TOOL C', '*SAME BRAIN'], stamp='NO LOCK-IN'),
        proof2=dict(p='inject', cap=['New AI. *One tap.', 'You\'re *back.'], tag='THE BIRD'),
        payoff='SWITCH AIs.|*KEEP|EVERYTHING.',
        end=['Switch AIs.', 'Never start over.'])

topic_b(id='B08', slug='plan-my-week', title='PLAN MY WEEK',
        hook=['SEVEN|OPEN|*TODOS', 'WHICH|*FIRST?'],
        evid=dict(lines=['Todos everywhere.', 'No *plan.'], imgs=['crops/b08-week.png', 'crops/week.png', 'crops/blank-chat.png'], screen='tasks'),
        drop=['MON', 'TUE', 'WED', '*DONE'],
        stat=['EVERY PROJECT', '*ONE WEEK'],
        broll=dict(id='b08-week', lines=['Open todos *in.', 'A week *out.']),
        sting='plans your week.',
        fix=dict(items=['MON', 'TUE', 'WED', 'THU', 'FRI'], title='YOUR WEEK, LAID OUT'),
        proof1=dict(p='tasks', cap=['Tick what\'s *done.', 'Then *plan my week.'], tag='TASKS & WEEK'),
        vox=dict(title='WITHIN YOUR HOURS', prop='', items=['ALL PROJECTS', 'OPEN TODOS', 'YOUR HOURS', '*A WEEK'], stamp='PLANNED'),
        proof2=dict(p='week', cap=['Every todo, a *day.', 'Across *every project.'], tag='WEEK PLAN'),
        payoff='YOUR WEEK.|*PLANNED.',
        end=['Plan my week.', 'Then ship it.'])

topic_b(id='B09', slug='locked-tight', title='LOCKED TIGHT',
        hook=['WHERE DOES|YOUR MEMORY|*LIVE?', '*LOCKED UP.'],
        evid=dict(lines=['Your project memory is your *edge.', 'So where does it *live?'], imgs=['crops/auth.png', 'crops/b09-lock.png', 'crops/connect.png'], screen='blank'),
        drop=['NO KEYS', 'NO TOKENS', 'NO CONFIG', '*IN THE BROWSER'],
        stat=['YOUR ROWS', '*ONLY YOURS'],
        broll=dict(id='b09-lock', lines=['Keys stay *server-side.', 'Your data stays *yours.']),
        sting='locks it.',
        fix=dict(items=['NO KEYS IN BROWSER', 'ROW-LEVEL SECURITY', 'BIRD HAS ITS OWN SESSION', 'A TOKEN PER IDE', 'SEE EVERY DEVICE'], title='WHERE YOUR MEMORY LIVES'),
        proof1=dict(p='auth', cap=['Sign in *once.', 'Your projects, *yours.'], tag='SIGN IN'),
        vox=dict(title='WHAT THE BROWSER HOLDS', prop='', items=['NO KEYS', 'NO TOKENS', 'NO CONFIG', '*NOTHING'], stamp='LOCKED'),
        proof2=dict(p='connect', cap=['The bird gets its *own session.', 'Linked. *Scoped.'], tag='BIRD CONNECTED'),
        payoff='YOUR MEMORY.|*LOCKED TIGHT.',
        end=['Your memory.', 'Locked tight.'])

topic_b(id='B10', slug='first-week', title='DAY 1 TO DAY 7',
        hook=['YOUR FIRST|WEEK WITH|*FLAYEL', 'DAY|*ONE.'],
        evid=dict(lines=['Day one: a blank *chat.', 'Day seven: it *knows you.'], imgs=['crops/b10-week.png', 'crops/dashboard.png', 'crops/blank-chat.png'], screen='blank'),
        drop=['DAY 1', 'DAY 3', 'DAY 5', '*DAY 7'],
        stat=['7 DAYS', '*1 HABIT'],
        broll=dict(id='b10-week', lines=['A little each *day.', 'A project that *remembers.']),
        sting='grows with you.',
        fix=dict(items=['DAY 1 SPEAK IT', 'DAY 2 FILL 3', 'DAY 3 ADD THE BIRD', 'DAY 5 CAPTURE', 'DAY 7 SHIP'], title='YOUR FIRST WEEK'),
        proof1=dict(p='voice', cap=['Day 1: *say it.', 'It *fills in.'], tag='DAY 1'),
        vox=dict(title='BY DAY SEVEN', prop='', items=['A BRAIN', 'A BIRD', 'A SCORE', '*A HABIT'], stamp='DAY 7'),
        proof2=dict(p='dashboard', cap=['Day 7: every project, *one screen.', 'Your *Ship Score.'], tag='DASHBOARD'),
        payoff='DAY 7.|*IT KNOWS|YOU.',
        end=['Day 1 to day 7.', 'Start at flayel.com.'])

TOPICS_B = {t['id']: t for t in TB}
