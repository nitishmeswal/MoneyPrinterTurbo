"""FLAYEL, EXPLAINED: the series bible. Run it to write eps/<id>-<slug>/script.json.

Sources (read 2026-11-28): the Flayel MCP (list_projects, get_project_context for all 7 projects, all 16 drafts) and
flayel-api origin/main (app/domain/ship_score.py, personalities.py, context_generator.py, routes/captures.py).
Every claim on screen comes from those; planned work is labelled IN THE WORKS / CONCEPT on screen.
Left out on purpose: pricing (competition mode hides it), the founder's name, drafts about the AI clone and the
adult-video draft, user counts and revenue.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SERIES = "FLAYEL, EXPLAINED"
VOICE, RATE = "en-US-AndrewMultilingualNeural", "+6%"

# spoken form -> caption form (applied to the caption line, phrase never split across captions)
CAPTION_FIX = {
    "fifteen-minute": "15-minute", "twenty-three and a half": "23.5", "fifty-seven": "57", "twenty-eight": "28",
    "twenty-seven": "27", "twelve-gigabyte": "12 GB", "LTX two point five": "LTX-2.5", "eighty-plus": "80+",
    "One hundred and eight": "108", "Four hundred and thirty-two": "432", "forty-eight": "48", "Twenty": "20",
    "Fifteen": "15", "Ten": "10", "Thirteen": "13", "Twenty-two": "22", "zero to a hundred": "0 to 100",
    "ten-minute": "10-minute", "Ship Score six": "Ship Score 6", "Ship Score ten": "Ship Score 10",
    "Ship Score eighteen": "Ship Score 18", "five builders": "5 builders", "Seven projects": "7 projects",
    "Sixteen draft": "16 draft", "fiancee": "fiancée",
    # THE PAIN
    "three hundred and eighty-eight": "388", "six hundred and nine": "609", "forty-four percent": "44%",
    "Sixty-six percent": "66%", "Forty-nine thousand": "49,000", "Forty-six percent": "46%", "three percent": "3%",
    "eighteen": "18", "ninety-one percent": "91%", "sixty-four percent": "64%", "twenty-nine percent": "29%",
    "twenty-four percent": "24%", "nineteen percent": "19%", "Sixty-seven percent": "67%", "twenty-seven": "27",
    "flayel dot com": "flayel.com",
}

EPISODES = [
    # ------------------------------------------------------------------ Flayel, every aspect
    dict(id="e01", slug="amnesia", title="YOUR AI HAS AMNESIA", kind="flayel",
         hot=["amnesia", "again", "quiet", "remembers", "Flayel", "memory"],
         facts="Flayel vision (MCP context): problem = every AI chat starts knowing nothing; re-explain vision, stack, "
               "decisions, what broke last week; most thinking sits in notes, DMs and heads; projects die quietly between "
               "sessions. Landing copy: 'the 15-min context dump', 'Your AI tools forget. Flayel remembers.'",
         beats=["Every AI chat you open starts with amnesia.",
                "It doesn't know your project. Not the vision, not the stack, not what you decided last week.",
                "So you explain it again. And again. The fifteen-minute context dump, every single chat.",
                "And most of your thinking never even reaches the tool. It lives in notes, DMs, and your head.",
                "That's how projects die. Not loudly. They just go quiet between sessions.",
                "Flayel is the memory layer for building with AI.",
                "It holds your vision, stack, decisions and progress, and hands them to Claude, ChatGPT, Cursor or Gemini.",
                "Your AI tools forget. Flayel remembers."]),
    dict(id="e02", slug="speak-it", title="JUST SAY IT", kind="flayel",
         hot=["talk", "card", "draft", "account", "saved", "speak"],
         facts="Onboarding works signed out, by voice or typing; draft cards move into the account on sign-up "
               "(MCP context: progress). Live voice flow 'Speak your project' fills notes as you talk (flayel.com).",
         beats=["The best project ideas show up when you can't type.",
                "On a walk. In the shower. Halfway through a call.",
                "So Flayel lets you just talk. Say what you're building, who it's for, and what's stuck.",
                "It listens, and fills in your project while you speak.",
                "Every idea becomes a draft card. No account needed.",
                "Sign up later, and the cards move into your account. Nothing gets lost.",
                "Talk first. Your idea is already saved."]),
    dict(id="e03", slug="six-lenses", title="SIX WAYS TO THINK", kind="flayel",
         hot=["Launcher", "Explorer", "Grower", "Scaler", "Artisan", "Operator", "lenses"],
         facts="flayel-api app/domain/personalities.py: six memory personalities with these taglines (paraphrased "
               "closely). Projects pick which buckets they run.",
         beats=["Should an AI think about your project like a cofounder, or like an accountant?",
                "Flayel says: you pick. Every project gets memory personalities.",
                "The Launcher keeps it small and shipping, and flags anything that delays your first sale.",
                "The Explorer protects your momentum, and tells you when an experiment gets real interest.",
                "The Grower asks one thing. Does this keep customers longer, or earn more from each one?",
                "The Scaler asks what would make it ten times bigger. The Artisan hunts rough edges that cost trust.",
                "And the Operator finds the work you repeat for every client, the part to automate.",
                "Same project. Six lenses. You choose how your memory thinks."]),
    dict(id="e04", slug="thinking-counts", title="THINKING COUNTS", kind="flayel",
         hot=["captures", "paper", "ships", "Crown", "fresh", "counts"],
         facts="flayel-api routes/captures.py: captures = 'a thought on a walk, a decision made in a call, a feature "
               "shipped on paper'; 'Thinking without shipping still counts: a project whose founder keeps capturing stays "
               "fresh, and the Crown turns paper ships into first steps.'",
         beats=["Most of your building happens when you're not building.",
                "A thought on a walk. A decision in a call. A feature you shipped, but only on paper.",
                "Flayel calls those captures. Thoughts, and paper ships.",
                "Drop one in, in seconds, and it lands in your project's memory instead of a random notes app.",
                "Then the Crown, Flayel's AI cofounder, reads them, and turns paper ships into first steps.",
                "And a project you keep capturing for stays fresh, even on days you don't ship.",
                "Thinking counts. Flayel counts it."]),
    dict(id="e05", slug="the-bird", title="THE BIRD", kind="flayel",
         hot=["bird", "tap", "insight", "memory", "context"],
         facts="The bird = Flayel's Chrome MV3 extension with its own session (MCP architecture). Filmed 2026-11-14: "
               "inject into a fresh Perplexity chat, Insight on a Stripe docs page. Supports ChatGPT, Claude, Gemini, "
               "Perplexity (flayel-videos README).",
         beats=["Your project lives in Flayel. Your work happens in fifty other tabs.",
                "So Flayel has a bird.",
                "It's a Chrome extension that sits on every page you open.",
                "Start a fresh AI chat, tap the bird, and your project context drops straight into the prompt.",
                "Reading docs? Ask the bird for an insight, and it answers with your project in mind.",
                "ChatGPT, Claude, Gemini, Perplexity. Same bird. Same memory.",
                "Your memory, one tap away, on any page."]),
    dict(id="e06", slug="ide-reads-it", title="YOUR IDE READS IT", kind="flayel",
         hot=["MCP", "token", "session", "IDE", "read"],
         facts="Flayel MCP tools (live 2026-11-28): list_projects, get_project_context, list_drafts, get_draft, "
               "check_inbox (items dropped onto the IDE from Flayel), log_session. An IDE = a personal MCP token (MCP "
               "decisions). This series was planned by reading Flayel through that MCP. Founder quote: 'Drag and drop my "
               "idea to the IDE and make it start working.'",
         beats=["This video series was planned by an AI that read one founder's Flayel.",
                "No intro call. No fifteen-minute context dump. It just read.",
                "Flayel speaks MCP, the standard way AI tools plug into outside data.",
                "Connect your IDE once with a personal token, and Claude Code or Cursor can list your projects, read their context, and open your draft ideas.",
                "Drop an idea from your phone, and it shows up in the IDE's inbox.",
                "When the work is done, the AI logs the session back into Flayel.",
                "So the next tool starts exactly where the last one stopped."]),
    dict(id="e07", slug="five-dialects", title="ONE BRAIN, FIVE DIALECTS", kind="flayel",
         hot=["XML", "bullets", "prose", "five", "dialects", "brain"],
         facts="flayel-api app/domain/context_generator.py: one context block rendered as XML for Claude, markdown "
               "bullets for Cursor, prose for ChatGPT/Gemini, plus universal. Formats in the MCP: universal, claude, gpt, "
               "cursor, gemini. Block = vision, stack, decisions, progress, last session, Ship Score.",
         beats=["Every AI tool reads context a little differently.",
                "Claude follows XML tags. Cursor likes markdown bullets. ChatGPT and Gemini read plain prose.",
                "So Flayel writes your project's context block five ways. Universal, Claude, GPT, Cursor and Gemini.",
                "Same brain underneath. Vision, stack, decisions, progress, your last session and your Ship Score.",
                "One click copies the version your tool reads best.",
                "One brain. Five dialects."]),
    dict(id="e08", slug="ship-score", title="THE SHIP SCORE", kind="flayel",
         hot=["Ship", "Score", "formula", "climbs", "zero"],
         facts="flayel-api app/domain/ship_score.py: deterministic 0-100, weights memory 20, sessions 15, recency 10 "
               "(<=7 days 10, <=14 6, <=30 3, else 0), execution 20 (todos + milestones), progress 13, traction 22 "
               "(stage, MRR, users). 'The AI ... produces qualitative insight only; the number lives here.' TypeScript "
               "twin pinned by shared golden fixtures.",
         beats=["How far along is your project, really?",
                "Flayel answers with one number, from zero to a hundred. The Ship Score.",
                "And every point comes from something you actually did.",
                "Twenty for the memory you filled. Fifteen for sessions you logged. Ten for working this week.",
                "Twenty for tasks and milestones you closed. Thirteen for progress you posted. Twenty-two for real traction.",
                "No AI guesses the number. It's a formula, the same in the app and the API.",
                "Go quiet for a month, and your recency points drop to zero. Ship, and it climbs.",
                "You can't vibe your way up. You ship your way up."]),
    dict(id="e09", slug="retrace", title="RETRACE", kind="flayel",
         hot=["reasons", "Retrace", "because", "rebuild"],
         facts="Flayel last session 2026-11-25 + docs/RETRACE.md (flayel-api PR #26, not merged): retrace = founder's "
               "words + context block, then every session and capture oldest-first; next steps: Retrace button (Copy "
               "for AI / Rebuild from here), a 'because' on every decision. Shown as IN THE WORKS.",
         beats=["AI work keeps the results, and loses the reasons.",
                "Six weeks later you still have the code, but not why you chose it.",
                "So Flayel is building Retrace.",
                "It replays a project the way you thought it. Your own words first, then every session and every capture, oldest to newest.",
                "Every decision will carry its because.",
                "Hand it to any AI, and it can rebuild from any point, with your reasoning intact.",
                "Results are easy to keep. Retrace keeps the reasons."]),
    dict(id="e10", slug="where-memory-lives", title="WHERE YOUR MEMORY LIVES", kind="flayel",
         hot=["browser", "keys", "yours", "token", "locked"],
         facts="Flayel architecture (MCP context): browser holds no config, keys or tokens and talks only to its own "
               "origin (BFF, httpOnly cookies, X-Flayel-BFF secret); the API is the only thing with database credentials; "
               "Postgres RLS on every table; the bird has its own session; a device = one auth session (WhatsApp-style "
               "list); an IDE = a personal MCP token.",
         beats=["Your project memory is your edge. So where does it actually live?",
                "Not in your browser. Flayel's web app holds no keys, no tokens and no config.",
                "It only talks to its own server, which keeps your session in a sealed cookie.",
                "Only Flayel's API can touch the database. And every table checks, row by row, that the data is yours.",
                "The bird gets its own session, every device shows up in one list, and every IDE gets its own token.",
                "Memory you can trust, because it's locked where it lives."]),
    dict(id="e11", slug="one-builder", title="ONE BUILDER'S FLAYEL", kind="flayel",
         hot=["seven", "Sixteen", "testimonial", "Flayel", "projects"],
         facts="MCP list_projects + list_drafts, 2026-11-28: 7 projects, 16 drafts. Flayel Ship Score 57 (beta). "
               "Founder quote (Flayel user feedback): 'what's a better testimonial to a product than this?'",
         beats=["This is what one builder's head looks like, inside Flayel.",
                "Seven projects. Sixteen draft ideas, most of them spoken out loud.",
                "An AI film studio on one PC. A network for renting idle GPUs. A creature-collecting game.",
                "A neon sudoku. A bike you design by its sound. A tool that shows what you're learning.",
                "And Flayel itself, at Ship Score fifty-seven, tracked inside Flayel.",
                "In the founder's words: what's a better testimonial to a product than this?",
                "Next, we open the projects, one by one."]),
    # ------------------------------------------------------------------ the projects inside it
    dict(id="p01", slug="match-match", title="MATCH MATCH", kind="project", project="Match Match", score=28,
         stage="building",
         hot=["studio", "Whisper", "viewer", "one"],
         facts="Match Match = the video studio brain (Flayel sessions 2026-11-25). realdrama/CLAUDE.md: RTX 5070 12 GB, "
               "Z-Image stills, LTX-2.5 video + dialogue audio in one pass, Whisper checks every clip; POWER LEVEL: 4 "
               "ep02 = 9:58; studio viewer (studio/view.cmd). Next action from Flayel.",
         beats=["What if a whole AI film studio ran on one gaming PC?",
                "That's Match Match, tracked in Flayel at Ship Score twenty-eight.",
                "One twelve-gigabyte graphics card. Stills from Z-Image. The video and the actors' voices from LTX two point five, in one pass.",
                "Whisper transcribes every clip and checks it against the script. Bad takes get rendered again.",
                "Its first show is POWER LEVEL: 4, a ten-minute AI drama, cut into shorts.",
                "A live studio viewer shows every stage, so the founder approves instead of asking.",
                "Next step in Flayel: web series two."]),
    dict(id="p02", slug="gpu-rewards", title="GPU-REWARDS", kind="project", project="gpu-rewards", score=27,
         stage="building",
         hot=["GPU", "idle", "proof", "receipt", "renter"],
         facts="gpu-rewards Flayel session 2026-11-25: ~23.5 s of RTX 5070 GPU per second of finished video; card runs "
               "81-83 C at 100% fan. gpu-rewards/BRAIN.md + memory: hash-chained ledger, ed25519 signed receipts, "
               "proof-of-GPU, random-chunk verify, escrow/stake; e2e on RTX 5070 passed incl. fake-host rejection; "
               "first renter = the founder's studio. Next action from Flayel.",
         beats=["One second of AI video costs this PC twenty-three and a half seconds of GPU.",
                "A ten-minute episode keeps a graphics card at eighty-plus degrees for hours.",
                "gpu-rewards is the fix: rent idle gaming GPUs from friends, overnight.",
                "Each host proves it has a real GPU. Each job comes back with a signed receipt. Random chunks get re-checked.",
                "In its first end-to-end test, it caught and rejected a fake host.",
                "The first renter is the founder's own film studio.",
                "Next step in Flayel: one real clip, on a friend's GPU, end to end."]),
    dict(id="p03", slug="skill-repo", title="SKILL REPO", kind="project", project="Skill repo", score=18, stage="idea",
         hot=["receipt", "hidden", "skills", "learning"],
         facts="Skill repo (Flayel): vision = plug into any AI tool and surface the skills you are learning; last session "
               "= LEARNING RECEIPT #1 made by hand from a month of the founder's Claude Code memory: six hidden skills + "
               "the pattern; next action = retrace in, receipt out, test on 5 builders.",
         beats=["You're learning skills right now, and you don't even know it.",
                "Skill repo is an idea in Flayel. Plug it into the AI tools you use, and it shows the skills you're quietly picking up.",
                "Its first output was made by hand. A learning receipt, from one month of a founder's AI work.",
                "Hidden skills found: video direction, prompting video models, GPU literacy, growth experiments, product taste, honest feasibility.",
                "And the pattern behind them. Idea. Loop until it works. Brutal review. Write the rule down.",
                "Next step in Flayel: feed a project's history in, get a receipt out, and test it on five builders."]),
    dict(id="p04", slug="creature-game", title="MISCRITS X DRAGON VILLAGE", kind="project",
         project="MiscritsXdragonvillage", score=28, stage="building",
         hot=["creatures", "forms", "elements", "lore", "rerolled"],
         facts="Flayel draft + last session 2026-11-23: creature collector, 3 starters, 6 gamified elements; art v2 = "
               "108 creature lines x 4 forms = 432 images redrawn from per-creature lore in Flash-era glossy vector style; "
               "drift fixed with body-aware wording, 48 forms rerolled; next = founder approves sheets. Element sheets: "
               "abyss, grove, lumen, pyre, storm, umbra (wildbound-art/out_v2/sheets).",
         beats=["One hundred and eight creatures. Four forms each. Four hundred and thirty-two drawings.",
                "That's the art for MiscritsXdragonvillage, a creature-collecting game tracked in Flayel.",
                "You start with three creatures, explore, collect and evolve, across six elements built to feel like a game.",
                "Every creature was redrawn from its own lore, in a glossy Flash-era style.",
                "When the art drifted, like plants turning into muscle men, the prompts learned about bodies, and forty-eight forms were rerolled.",
                "Next step in Flayel: the founder approves the sheets, and the new art goes into the game."]),
    dict(id="p05", slug="neondoku", title="NEONDOKU", kind="project", project="Neondoku", score=6, stage="idea",
         hot=["neon", "beam", "colour", "palette"],
         facts="Neondoku (Flayel, building, Ship Score 6, no sessions): founder's words: 'Neon colour sudoku ... beam of "
               "light through the number is removed one colour so that it's a nice colour sequence and colour "
               "combination'. Board on screen is a drawn CONCEPT.",
         beats=["Sudoku. But every number is a neon light.",
                "That's Neondoku, an idea in Flayel, at Ship Score six.",
                "Place a number, and a beam of light crosses it out, and one colour leaves the board.",
                "Solve it, and the colours you cleared become a sequence. A palette you made by solving.",
                "Right now it's one spoken sentence in Flayel. Next: the first playable board."]),
    dict(id="p06", slug="soundaero", title="SOUNDAERO", kind="project", project="Soundaero", score=10, stage="idea",
         hot=["sound", "exhaust", "meter", "accuracy"],
         facts="Soundaero (Flayel, Ship Score 10, no sessions): founder's words: car/bike model render, tweak "
               "aerodynamics, exhaust, cylinders, all based on sound tuning; sound meter on the right, design on the "
               "left; 'we have to work on the accuracy of getting the systems right'. Next = core flow for one user.",
         beats=["What if you designed a bike by how you want it to sound?",
                "That's Soundaero, an idea in Flayel.",
                "On the left, the car or the bike. Exhaust, cylinders, aerodynamics. On the right, a live sound meter.",
                "Change the exhaust, and the sound changes. Pick the sound you want, and the design follows.",
                "The hard part, in the founder's own words: getting the accuracy of the systems right.",
                "Ship Score ten. Next step: the first working loop, for one real user."]),
    # ------------------------------------------------------------------ THE VISION (manifesto, 2026-11-29)
    # The founder's thesis: models keep getting better (and scarier); the scarce input is the founder's vision and how
    # they led it out in the real world. Flayel preserves it so the best model of the day can build it; the goal is to
    # ship to the world. Every mechanic named is real (MCP context / flayel-api code); Retrace = in the works.
    dict(id="v01", slug="models-change", title="MODELS CHANGE. YOU DON'T.", kind="vision",
         hot=["smarter", "nothing", "rented", "vision", "stays"],
         facts="Thesis reel. Flayel vision fields (one-liner, for, problem) from the MCP context block.",
         beats=["Every few months, a smarter AI model comes out.",
                "Faster. Cheaper. A little scarier.",
                "And every single one of them starts out knowing nothing about you.",
                "The model is rented. It gets replaced. Your vision is the one thing that stays yours.",
                "So Flayel keeps the vision. What you're building, who it's for, and why.",
                "Then whichever model is best today starts exactly where you are.",
                "Models change. Your vision stays."]),
    dict(id="v02", slug="cant-want", title="AI CAN'T WANT", kind="vision",
         hot=["want", "why", "founder", "insight"],
         facts="Flayel's vision bucket fields, as printed in the context block: One-liner, For, Problem, Insight.",
         beats=["AI can write your code, your copy, and your pitch deck.",
                "But it can't want anything.",
                "It doesn't know why this project, why now, or who it's for.",
                "That part is the founder. It's the one input no model update ships.",
                "Flayel stores it first. A one-liner, who it's for, the problem, and your insight.",
                "So every AI you open starts from your why, not from zero.",
                "The AI brings the power. You bring the want."]),
    dict(id="v03", slug="in-your-words", title="IN YOUR WORDS", kind="vision",
         hot=["weird", "words", "exact", "messy"],
         facts="Flayel keeps the founder's raw words next to the structured vision ('In your words' in every MCP project "
               "and draft). The quote on screen is the founder's real Neondoku draft.",
         beats=["When an AI summarizes your idea, it sands off the weird parts.",
                "And the weird parts are usually the idea.",
                "So Flayel keeps two things. The clean version, and your exact words.",
                "Like this one, spoken into Flayel. Neon colour sudoku, where a beam of light crosses out the number.",
                "Messy. Specific. Impossible to fake.",
                "Every AI that reads your project gets both, so it builds your idea, not a safer copy of it.",
                "Keep your words. Keep your idea."]),
    dict(id="v04", slug="dont-get-averaged", title="DON'T GET AVERAGED", kind="vision",
         hot=["common", "likely", "original", "edge", "average"],
         facts="LLMs predict likely text; Flayel keeps the project's memory and its personality lens "
               "(personalities.py) in every context block.",
         beats=["Ask an AI for a startup idea, and you'll get the most common one.",
                "That's how these models work. They predict the likely answer.",
                "Likely is the opposite of original.",
                "Your edge is the part nobody else would say.",
                "Flayel holds that edge in your project's memory, and in the lens you pick for it.",
                "So the model works inside your angle, instead of pulling you back to the middle.",
                "Use the average machine. Don't become average."]),
    dict(id="v05", slug="model-times-vision", title="BEST MODEL × BEST VISION", kind="vision",
         hot=["generic", "head", "both", "times", "vision"],
         facts="Flayel carries the project into Claude, ChatGPT, Cursor and Gemini via the bird, the context block "
               "(5 formats) and the MCP server.",
         beats=["The best model with no vision writes generic software.",
                "The best vision with no model stays in your head.",
                "The next big project needs both, at the same time.",
                "Flayel is the part in the middle. It carries your vision into whichever model you use.",
                "Claude, ChatGPT, Cursor, Gemini. Through the bird, a context block, or MCP.",
                "Upgrade the model whenever you like. The vision comes along.",
                "Best model, times best vision. That's how the next big thing gets built."]),
    dict(id="v06", slug="in-your-head", title="IN YOUR HEAD ISN'T SHIPPED", kind="vision",
         hot=["Zero", "trap", "world", "ship", "launched"],
         facts="The founder's Flayel via MCP 2026-11-28: 16 drafts, 7 projects, 1 in beta (Flayel), none launched. "
               "Stages idea/building/beta/launched/scaling from ship_score.py; Ship Score inputs are things you did.",
         beats=["Here's one founder's Flayel, in numbers.",
                "Sixteen draft ideas. Seven projects. One in beta. Zero launched.",
                "Every idea feels finished in your head. That's the trap.",
                "An idea only counts when the world can see it.",
                "So Flayel tracks the climb. Idea, building, beta, launched, scaling.",
                "And the Ship Score only climbs when you actually ship.",
                "Don't just finish it in your mind. Present it to the world."]),
    dict(id="v07", slug="you-make-the-call", title="YOU MAKE THE CALL", kind="vision",
         hot=["options", "believe", "decides", "decided", "call"],
         facts="Flayel's decisions bucket; the decision on screen is from Flayel's own context ('The browser gets no "
               "configuration; everything goes through the BFF').",
         beats=["AI will give you ten options in ten seconds.",
                "It will not tell you which one you believe in.",
                "That call is yours. The founder decides.",
                "Flayel writes your calls down, as decisions, in your project's memory.",
                "Like this one, from Flayel's own. The browser gets no configuration. Everything goes through the server.",
                "Next time any AI suggests the opposite, it already knows what you decided.",
                "Let AI advise. You make the call."]),
    dict(id="v08", slug="new-model-day-one", title="NEW MODEL, DAY ONE", kind="vision",
         hot=["dropped", "again", "one", "MCP", "restart"],
         facts="Context block (vision, stack, decisions, progress, last session) via copy or MCP get_project_context.",
         beats=["A new model just dropped. Everyone's switching.",
                "Day one usually goes like this. Open it, and explain your whole project again.",
                "With Flayel, day one is one step.",
                "Paste your context block, or let the model read your project through MCP.",
                "Vision, stack, decisions, progress, and where you stopped last session.",
                "The new model is up to speed before your coffee is.",
                "New model. Same founder. No restart."]),
    dict(id="v09", slug="the-path", title="THE PATH, NOT JUST THE PLAN", kind="vision",
         hot=["plan", "path", "reason", "Retrace", "proof"],
         facts="Sessions (log_session) and captures are stored in order; Retrace (flayel-api PR #26, not merged) "
               "replays them oldest-first: labelled IN THE WORKS.",
         beats=["A plan says where you want to go.",
                "Your vision is also how you got here. Every turn, every reason, every call you made in the real world.",
                "That's the part AI tools throw away.",
                "Flayel logs it. Every session, every thought, every paper ship, in order.",
                "And Retrace, now in the works, will replay it, so any AI can learn how you think, not just what you built.",
                "Your path is the proof of your vision.",
                "Keep the path. Not just the plan."]),
    dict(id="v10", slug="ship-it", title="PRESENT IT TO THE WORLD", kind="vision",
         hot=["scarier", "vision", "ship", "world", "stays"],
         facts="This series was planned by an AI reading the founder's Flayel through the MCP (true for all 27 reels).",
         beats=["AI is getting better, and scarier, every few months.",
                "That race will keep going. You don't need to win it.",
                "Your job is the part no model has. A vision worth building, and the guts to ship it.",
                "Flayel holds that vision, so the best AI of the day can build it with you.",
                "This whole series was made that way. An AI read one founder's Flayel, and made the videos.",
                "Now it's out in the world, where ideas actually count.",
                "Models change. Your vision stays. Ship it."]),
    # ------------------------------------------------------------------ THE PAIN (market pain points, 2026-11-29)
    # Each reel = one real, cited pain point in today's AI market -> how Flayel fixes it. Sources in out/PAIN-POINTS.md
    # and on screen. Claims that could not be verified at the source (e.g. "5.5 h/month re-explaining") are NOT used.
    dict(id="w01", slug="top-complaint", title="THE #1 COMPLAINT", kind="pain",
         src="arXiv 2603.25220 (2026), 388 chatbot users",
         hot=["context", "gone", "once", "losing"],
         facts="arXiv 2603.25220 'Beyond Benchmarks: How Users Evaluate AI Chat Assistants': N=388; context loss was the "
               "most commonly cited problem for ChatGPT.",
         beats=["Researchers asked three hundred and eighty-eight people what goes wrong with their AI chatbots.",
                "For ChatGPT, the problem they named most was losing context.",
                "You explain your project. The chat gets long, or you open a new one. And it's gone.",
                "Flayel keeps that context outside the chat, in your project's memory.",
                "Any new chat can start with it, in one tap.",
                "The most common AI complaint has a fix. Remember once."]),
    dict(id="w02", slug="misses-context", title="TWO IN THREE DEVELOPERS", kind="pain",
         src="Qodo, State of AI Code Quality 2025 (609 developers)",
         hot=["context", "uninformed", "missing", "once"],
         facts="Qodo 2025 (June, 609 devs): 'two in three developers say AI misses critical context'; among those who say "
               "AI degrades quality, 44% blame missing context.",
         beats=["Two in three developers say their AI misses critical context.",
                "That's from Qodo's 2025 survey of six hundred and nine developers.",
                "And of the ones who say AI made their code worse, forty-four percent blame missing context.",
                "Flayel hands the AI your project before it writes a line. Your stack, your decisions, what broke last week.",
                "The AI isn't dumb. It's uninformed.",
                "Inform it once. Flayel carries it from there."]),
    dict(id="w03", slug="almost-right", title="ALMOST RIGHT", kind="pain",
         src="Stack Overflow Developer Survey 2025 (49,000+ developers)",
         hot=["almost", "distrust", "guess", "guesses"],
         facts="Stack Overflow 2025 survey: 66% say their biggest AI frustration is solutions that are 'almost right, but "
               "not quite'; 46% distrust AI accuracy (up from 31%), 3% highly trust; 49,000+ responses, 177 countries.",
         beats=["Sixty-six percent of developers say their biggest AI frustration is answers that are almost right, but not quite.",
                "That's the 2025 Stack Overflow survey. Forty-nine thousand developers.",
                "And trust is falling. Forty-six percent now distrust AI accuracy. Only three percent highly trust it.",
                "Almost right often means the AI had to guess what it didn't know about your project.",
                "Flayel fills that in. Your decisions, your constraints, your stack.",
                "Fewer guesses. Fewer almost-rights."]),
    dict(id="w04", slug="context-rot", title="CONTEXT ROT", kind="pain",
         src="Chroma, Context Rot report (July 2025), 18 models",
         hot=["worse", "rot", "reliable", "short", "sharp"],
         facts="Chroma 'Context Rot' (July 2025): 18 LLMs incl. GPT-4.1, Claude 4, Gemini 2.5; performance becomes "
               "increasingly unreliable as input length grows. Du et al. (arXiv 2510.05381): length alone hurts accuracy.",
         beats=["The longer your AI chat gets, the worse the AI can get.",
                "Researchers call it context rot. Chroma tested eighteen top models in 2025.",
                "As the input grew, their answers got less reliable.",
                "So pasting your whole history into one giant chat isn't the fix.",
                "Flayel gives the AI a short, organized context block. Vision, stack, decisions, progress.",
                "Small and sharp beats long and lost."]),
    dict(id="w05", slug="memory-lock-in", title="MEMORY LOCK-IN", kind="pain",
         src="AI memory portability, 2026 (vendor memory is not a shared standard)",
         hot=["own", "partial", "over", "vendor", "follow"],
         facts="Each assistant's memory is vendor-specific with no shared standard; 2026 import tools move a partial "
               "snapshot at best (multiple 2026 analyses). Flayel context block: universal/claude/gpt/cursor/gemini.",
         beats=["ChatGPT remembers you. Claude remembers you. Gemini remembers you.",
                "But each one keeps its own memory, and moving it between them is partial at best.",
                "Switch tools, and you start over.",
                "Flayel's memory belongs to your project, not to one AI company.",
                "It writes the same project five ways. Claude, GPT, Cursor, Gemini, or universal.",
                "Your memory should follow you, not the vendor."]),
    dict(id="w06", slug="too-many-ais", title="TOO MANY AIs", kind="pain",
         src="Inflection AI survey, 2026 (~1,000 weekly chatbot users)",
         hot=["one", "over", "bird", "every"],
         facts="Inflection AI 2026 survey of ~1,000 U.S. weekly chatbot users: ChatGPT 91%, Gemini 64%, Claude 29% "
               "(multi-select). Pew 2026: no single dominant pattern; many use several.",
         beats=["Most AI users don't stick to one assistant.",
                "In a 2026 survey of weekly chatbot users, ninety-one percent used ChatGPT, sixty-four percent Gemini, and twenty-nine percent Claude.",
                "That's one project, explained over and over, to several AIs.",
                "Flayel's bird carries your project into whichever one you open.",
                "One memory. Every assistant."]),
    dict(id="w07", slug="feels-faster", title="IT ONLY FEELS FASTER", kind="pain",
         src="METR randomized trial (July 2025), 16 developers, 246 tasks",
         hot=["slower", "felt", "prompting", "shipped"],
         facts="METR RCT 2025: experienced OSS devs forecast 24% speedup, were 19% slower with early-2025 AI tools, still "
               "believed ~20% faster; more time prompting, waiting, reviewing. Ship Score counts what you did.",
         beats=["Experienced developers expected AI to make them twenty-four percent faster.",
                "In METR's 2025 study, it made them nineteen percent slower. And afterwards, they still felt faster.",
                "The time went into prompting, waiting, and reviewing AI output.",
                "Flayel can't make the model smarter. It cuts the prompting part. Your context is already written.",
                "And its Ship Score counts what you shipped, not how busy you felt.",
                "Measure it. Don't just feel it."]),
    dict(id="w08", slug="prompt-anxiety", title="PROMPT ANXIETY", kind="pain",
         src="Hostinger survey (Oct 2026), 1,002 U.S. AI users",
         hot=["anxiety", "longer", "half", "question"],
         facts="Hostinger Oct 2026, 1,002 U.S. AI users: 67% experience prompt anxiety; more than 1 in 4 say writing the "
               "right prompt takes longer than doing the task; rewriters lose ~16 h/year.",
         beats=["Sixty-seven percent of AI users say they get prompt anxiety.",
                "More than one in four say writing the right prompt takes longer than doing the task itself.",
                "That's a 2026 Hostinger survey of a thousand AI users.",
                "Half of a good prompt is context. Who you are, what you're building, what you've decided.",
                "Flayel writes that half for you, every time.",
                "You just ask the question."]),
    dict(id="w09", slug="projects-die", title="PROJECTS DIE BETWEEN SESSIONS", kind="pain",
         src="Builders on DEV Community, 2026 (first-hand accounts)",
         hot=["dead", "context", "remembers", "quiet", "seconds"],
         facts="DEV Community: 'My GitHub graveyard has 27 dead projects'; 'Reviving abandoned projects with AI coding "
               "assistants': 'The core issue is context loss.' Ship Score recency drops after 7/14/30 quiet days.",
         beats=["One developer counted twenty-seven dead side projects in their GitHub.",
                "Another builder put it simply. The core issue is context loss.",
                "You come back after two weeks, and neither you nor the AI remembers how it works.",
                "Flayel keeps the thread. Your last session, your next action, what you decided.",
                "And your Ship Score drops when a project goes quiet, so you notice before it dies.",
                "Come back in seconds, not days."]),
    dict(id="w10", slug="the-fix", title="THE FIX", kind="pain",
         src="All sources: out/PAIN-POINTS.md",
         hot=["forgets", "one", "holds", "remembers"],
         facts="Recap of w01-w09; CTA = activation (start one project, paste it into the next chat).",
         beats=["Here's the AI market's pain, in one list.",
                "It forgets you. It misses context. It's almost right. Long chats rot. Memory is locked in. You juggle too many tools.",
                "Every one of those comes down to one thing. Your AI doesn't hold your project.",
                "Flayel does. One memory for your project, carried into any AI.",
                "Your AI tools forget. Flayel remembers.",
                "Start one project at flayel dot com, and paste it into your next chat."]),
]


def ep_dir(e):
    return os.path.join(HERE, "eps", f"{e['id']}-{e['slug']}")


def write():
    for e in EPISODES:
        d = ep_dir(e)
        os.makedirs(d, exist_ok=True)
        s = {"title": e["title"], "series": SERIES, "id": e["id"], "kind": e["kind"], "voice": VOICE, "rate": RATE,
             "facts": e["facts"], "hot": e["hot"], "project": e.get("project"), "score": e.get("score"),
             "src": e.get("src"),
             "stage": e.get("stage"),
             "beats": [{"id": i + 1, "narration": n} for i, n in enumerate(e["beats"])]}
        p = os.path.join(d, "script.json")
        old = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None
        if old != s:
            json.dump(s, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        words = sum(len(n.split()) for n in e["beats"])
        print(f"{e['id']} {e['title']:28s} {len(e['beats'])} beats {words} words")


if __name__ == "__main__":
    write()
