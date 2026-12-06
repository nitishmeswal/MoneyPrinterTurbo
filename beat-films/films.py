"""Creative direction for the 20 beat-films: one entry per song.

Each film = a TEMPLATE (teaser / promo / viral), read from what the song is (searched + analysed):
  look    2-3 colour schemes (bg, ink, one accent, sub) + display/text/mono faces. One accent per film.
  hook    the scene + copy that opens the film on frame 0 (readable on the very first frame).
  pools   scenes allowed per energy tier: 0 calm, 1 mid-low, 2 high, 3 drop/peak. The planner rotates
          through them so no scene repeats back to back and every drop starts on `drop`.
  copy    per-scene text. Edit any line here, rerun plan.py + render, and the film updates in place.
          "*WORD" = accent colour, "A|B" = line break, redact "!STAMP" = the stamp text.
  brand   placeholder name used by HUD / product / endcard: swap for the real product or @handle.
"""

T, P, V = 'teaser', 'promo', 'viral'

FILMS = [
    # ------------------------------------------------------------------ 01 · cinematic war anthem
    dict(id='01-blood-sweat-tears', title='Blood Sweat & Tears', artist='Sheryl Lee Ralph · Arcane S2 OST', template=T, brand='IRON CROWN',
         read='Cinematic war anthem: commanding gospel-power vocal over war drums and brass. Written for a warlord backstory, so: an epic game/film teaser, crimson + bone, Cinzel, slow dossier reveals that explode on the drums.',
         look=dict(schemes=[dict(bg='#0d0b0a', ink='#efe6d6', acc='#c8102e', sub='#3a2f26'), dict(bg='#c8102e', ink='#0d0b0a', acc='#efe6d6', sub='#8a0b20'), dict(bg='#efe6d6', ink='#0d0b0a', acc='#c8102e', sub='#d8ccb6')],
                   display='cinzel', text='mont', mono='mono', grain=0.38, vignette=0.7, letterbox=True),
         hook='redact', drop='slam',
         pools={0: ['strings', 'stack', 'orbit'], 1: ['redact', 'flip', 'stack', 'halftone'], 2: ['slam', 'tape', 'split', 'morph', 'tunnel'], 3: ['slam', 'glitch', 'split', 'montage', 'tiles']},
         copy=dict(
             redact=['FILE 01 — THE WARLORD', 'BORN IN THE FIGHTING PITS', 'NEVER LOST A WAR', 'NEVER BOWED TO A KING', 'THE CROWN IS NEXT', '!CHAPTER ONE'],
             slam=['EVERY|EMPIRE', 'IS BUILT|ON', 'BLOOD', 'SWEAT', '*TEARS', 'NO|MERCY', 'NO|RETREAT', '*RISE'],
             stack=['THE WAR', 'was never about the crown', 'IT WAS', 'about who survives it', 'BLOOD', 'is the only currency', '*IRON CROWN', 'chapter one'],
             flip=['BLOOD', 'SWEAT', '*TEARS', 'WAR', 'CROWN', 'RISE'],
             words=['BLOOD', 'SWEAT', '*TEARS', 'WAR', 'EMPIRE', 'CONQUER', '*RISE', 'NO MERCY', 'THRONE', 'IRON'],
             tape=['WAR ZONE', 'NO RETREAT', 'HOLD THE LINE', 'ADVANCE'],
             endcard=['A NEW WAR BEGINS', 'COMING 2027', 'official teaser · chapter one'])),

    # ------------------------------------------------------------------ 02 · street money rap
    dict(id='02-cream-posse', title='C.R.E.A.M POSSE', artist='Baggh-e SMG, Farmaan SMG, BIG KAY SMG', template=V, brand='@YOURHANDLE',
         read='Posse-cut street rap from the "Sidewalk 2 Stardom" tape at 90 BPM: money, hustle, crew. A viral money-motivation template: deep green + gold, odometer cash, bank pings, word slams on the bars.',
         look=dict(schemes=[dict(bg='#0e1510', ink='#ece5d0', acc='#e0b23a', sub='#1d2b21'), dict(bg='#e0b23a', ink='#0e1510', acc='#0e1510', sub='#c79a26'), dict(bg='#ece5d0', ink='#0e1510', acc='#1f7a3a', sub='#d8cfb4')],
                   display='bigshoulders', text='inter', mono='mono', grain=0.3, vignette=0.6),
         hook='slam', drop='count',
         pools={0: ['stack', 'flap', 'orbit'], 1: ['cards', 'flap', 'stack', 'marquee'], 2: ['count', 'slam', 'split', 'montage', 'cards'], 3: ['slam', 'count', 'split', 'tiles', 'marquee']},
         copy=dict(
             hook=['POV:', 'YOU STOPPED|ASKING', 'FOR|*PERMISSION'],
             slam=['SIDEWALK', 'TO', '*STARDOM', 'CASH', 'RULES', '*EVERYTHING', 'STAY', 'HUNGRY'],
             count=['$1,000,000', 'FROM THE SIDEWALK', 'NO DAYS OFF', 'THE POSSE EATS', 'STARDOM LOADING'],
             cards=['Bank|Payment received|+$2,400.00', 'Studio|Session booked|Tonight 11:00 PM', 'Crew|We outside|Pull up', 'Bank|Payment received|+$9,800.00', 'Label|New offer|Call me back', 'Bank|Payment received|+$31,000.00'],
             flap=['SIDEWALK', 'TO', 'STARDOM', 'NO SLEEP', '*CASH', 'RULES'],
             stack=['STARTED', 'on the sidewalk', '*NOW', 'look at the posse', 'CASH RULES', 'everything around us'],
             words=['CASH', 'RULES', '*EVERYTHING', 'POSSE', 'HUSTLE', 'STARDOM', '*GRIND', 'NO DAYS OFF'],
             endcard=['FOLLOW FOR PART 2', 'SAVE THIS', 'sound: C.R.E.A.M POSSE'])),

    # ------------------------------------------------------------------ 03 · apocalyptic dubstep
    dict(id='03-doomsday', title='Doomsday', artist='NERO', template=T, brand='SIGNAL 2808',
         read='NERO opened their sets with it for two years: epic, progressive arrangement into hard gritty dubstep, from an album set in the year 2808 after a doomsday event. A sci-fi teaser: steel black + ember, wide Michroma type, countdowns, transmissions, tunnels on the drop.',
         look=dict(schemes=[dict(bg='#0a0b0c', ink='#dfe4e8', acc='#ff6b2c', sub='#22272b'), dict(bg='#dfe4e8', ink='#0a0b0c', acc='#ff6b2c', sub='#b8c0c6'), dict(bg='#ff6b2c', ink='#0a0b0c', acc='#dfe4e8', sub='#d4541c')],
                   display='michroma', text='space', mono='mono', grain=0.42, vignette=0.75, letterbox=True),
         hook='countdown', drop='tunnel',
         pools={0: ['strings', 'orbit', 'redact'], 1: ['redact', 'flap', 'halftone', 'ripple'], 2: ['glitch', 'tunnel', 'ripple', 'split', 'spectrum'], 3: ['glitch', 'tunnel', 'halftone', 'tiles', 'slam']},
         copy=dict(
             countdown=['ZERO', 'TRANSMISSION IN'],
             redact=['TRANSMISSION — YEAR 2808', 'THE OLD WORLD ENDED', 'WE KEPT THE SIGNAL', 'NOBODY ANSWERED', 'UNTIL NOW', '!RECEIVED'],
             glitch=['THE END', 'IS NOT', '*THE END', 'SIGNAL', '*LOST', 'REBOOT'],
             flap=['YEAR 2808', 'SIGNAL', 'FOUND', '*DOOMSDAY', 'REBOOT'],
             words=['DOOMSDAY', 'SIGNAL', '*2808', 'REBOOT', 'THE END', 'ZERO', '*WAKE UP', 'SURVIVE'],
             endcard=['THE SIGNAL RETURNS', 'COMING SOON', 'teaser · transmission 01'])),

    # ------------------------------------------------------------------ 04 · dark techno-rap product
    dict(id='04-frankenstein', title='Frankenstein', artist='Swedish House Mafia feat. A$AP Rocky', template=P, brand='MONOLITH',
         read='Swedish House Mafia\'s dark, industrial "Paradise Again" era with A$AP Rocky\'s flow: monochrome, menacing, premium. A hardware product promo (headphones): black + acid, Archivo Black, a 3D package that turns on the beat, spec callouts, odometer stats.',
         look=dict(schemes=[dict(bg='#0a0a0a', ink='#f2f2f2', acc='#e4ff3a', sub='#1f1f1f'), dict(bg='#f2f2f2', ink='#0a0a0a', acc='#0a0a0a', sub='#d6d6d6'), dict(bg='#e4ff3a', ink='#0a0a0a', acc='#0a0a0a', sub='#c9e31f')],
                   display='archivoBlack', text='inter', mono='mono', grain=0.25, vignette=0.55),
         hook='slam', drop='product',
         pools={0: ['stack', 'morph', 'orbit'], 1: ['product', 'phone', 'stack', 'halftone'], 2: ['product', 'count', 'slam', 'split', 'eq'], 3: ['slam', 'tiles', 'glitch', 'product', 'split']},
         copy=dict(
             hook=['BUILT', '*DIFFERENT'],
             slam=['ALIVE', 'BUILT', '*DIFFERENT', 'SILENCE', 'THE', '*WORLD', 'MONOLITH'],
             product=['OVER-EAR / 01', '48H BATTERY', 'ADAPTIVE ANC', 'SPATIAL AUDIO', 'MAGNESIUM FRAME', '12 MIN = 6H'],
             phone=['PAIR NOW', 'NOISE CANCEL', 'SPATIAL MODE', 'BASS BOOST', 'FIND MY'],
             count=['48H', 'BATTERY LIFE', 'ONE CHARGE', 'ALL WEEK'],
             stack=['IT WAS BUILT', 'in the dark', '*MONOLITH', 'silence, engineered'],
             words=['MONOLITH', '*ALIVE', 'SILENCE', 'BASS', 'BUILT DIFFERENT', '48H', 'ANC', '*ENGINEERED'],
             endcard=['SILENCE, ENGINEERED', 'PRE-ORDER NOW', 'monolith.audio'])),

    # ------------------------------------------------------------------ 05 · grit / fitness app
    dict(id='05-grit', title='GRIT', artist='Suray Sertin', template=P, brand='IRONDAY',
         read='Suray Sertin makes dance-floor records about rebuilding strength; "GRIT" sits at a heavy 90 BPM half-time stomp. A fitness-app promo: charcoal + orange, Anton, streak counters, workout notifications, phone UI, athlete montage on the drops.',
         look=dict(schemes=[dict(bg='#121212', ink='#f4efe6', acc='#ff6a00', sub='#262626'), dict(bg='#ff6a00', ink='#121212', acc='#f4efe6', sub='#d85a00'), dict(bg='#f4efe6', ink='#121212', acc='#ff6a00', sub='#e2dccf')],
                   display='anton', text='mont', mono='mono', grain=0.3, vignette=0.6),
         hook='slam', drop='montage',
         pools={0: ['stack', 'orbit', 'strings'], 1: ['phone', 'cards', 'stack', 'count'], 2: ['count', 'phone', 'slam', 'speedo', 'split'], 3: ['montage', 'slam', 'tiles', 'split', 'glitch']},
         copy=dict(
             hook=['NOBODY', 'IS COMING', 'TO|*SAVE YOU'],
             slam=['GRIT', 'OVER', '*TALENT', '5 AM', 'AGAIN', '*AGAIN', 'NO', 'EXCUSES'],
             count=['365', 'DAY STREAK', 'NEVER MISSED', 'NOT ONCE', 'GRIT'],
             phone=['START WORKOUT', 'STREAK MODE', 'COACH VOICE', 'REST TIMER', 'PR ALERTS'],
             cards=['IRONDAY|Workout logged|Leg day · 62 min', 'IRONDAY|New PR|Deadlift 180 kg', 'IRONDAY|Streak|Day 214. Keep going.', 'IRONDAY|Coach|You showed up again.', 'IRONDAY|New PR|Squat 150 kg'],
             speedo=['FULL SEND', 'ZONE 5', 'NO BRAKES'],
             montage=['GRIT', '*AGAIN', 'EARN IT', 'DAY 214', 'NO EXCUSES', 'SHOW UP'],
             stack=['DISCIPLINE', 'is a quiet thing', '*GRIT', 'is doing it anyway'],
             words=['GRIT', '*EARN IT', 'SHOW UP', 'AGAIN', 'DAY ONE', 'STRONGER', '*NO EXCUSES'],
             endcard=['SHOW UP. EVERY DAY.', 'DOWNLOAD IRONDAY', 'free 30-day trial'])),

    # ------------------------------------------------------------------ 06 · groovy tech-house lifestyle
    dict(id='06-hendrix-flow', title='Hendrix Flow', artist='PAWSA', template=P, brand='SOLE FLOW',
         read='PAWSA (Solid Grooves) tech house at 131 BPM: sax riffs, funky bass licks, warped vocal chops, groove-locked. A lifestyle / sneaker drop promo that grooves instead of hits: cream + terracotta, Syne, jelly type, flipping tiles, a shoebox that turns on the beat.',
         look=dict(schemes=[dict(bg='#f3ece0', ink='#1a1714', acc='#e2552b', sub='#e3d6c1'), dict(bg='#1a1714', ink='#f3ece0', acc='#e2552b', sub='#2c2723'), dict(bg='#e2552b', ink='#1a1714', acc='#f3ece0', sub='#c9461f')],
                   display='syne', text='space', mono='mono', grain=0.22, vignette=0.35),
         hook='jelly', drop='tiles',
         pools={0: ['morph', 'strings', 'stack'], 1: ['product', 'jelly', 'marquee', 'cards'], 2: ['tiles', 'product', 'split', 'morph', 'marquee'], 3: ['tiles', 'jelly', 'split', 'halftone', 'slam']},
         copy=dict(
             jelly=['FLOW', 'GROOVE', 'DROP', 'SOLE'],
             product=['DROP 03 / SUMMER', 'HAND-STITCHED', 'CORK FOOTBED', 'ONLY 300 PAIRS', 'RECYCLED SOLE'],
             cards=['SOLE FLOW|Order confirmed|Flow 03 · Size 42', 'SOLE FLOW|Shipped|Arrives Friday', 'SOLE FLOW|Restock|You asked. We listened.', 'SOLE FLOW|Order confirmed|Flow 03 · Size 39'],
             marquee=['SOLE FLOW', 'DROP 03', 'FEEL THE GROOVE', 'SUMMER'],
             words=['FLOW', '*GROOVE', 'DROP 03', 'SUMMER', 'SOLE', 'MOVE', '*FEEL IT', 'STEP IN'],
             endcard=['WALK LIKE IT GROOVES', 'SHOP DROP 03', 'soleflow.co']),
             ),

    # ------------------------------------------------------------------ 07 · nostalgic synth-pop, aesthetic viral
    dict(id='07-instant-crush', title='Instant Crush', artist='Daft Punk feat. Julian Casablancas', template=V, brand='@YOURHANDLE',
         read='Random Access Memories: 110 BPM, vocoder heartbreak, warm analogue nostalgia, a long 5:37 arc. An aesthetic/storytelling viral template: blush + coral, Instrument Serif in lower case, caption words that land on the beat, plucked strings, orbits, a slow photo diary.',
         look=dict(schemes=[dict(bg='#efe4da', ink='#2a1f1d', acc='#d6453d', sub='#e2d2c4'), dict(bg='#2a1f1d', ink='#efe4da', acc='#e9a23b', sub='#3a2c29'), dict(bg='#d6453d', ink='#f6ece3', acc='#2a1f1d', sub='#b83a33')],
                   display='instrument', text='inter', mono='mono', grain=0.4, vignette=0.55, upper=False),
         hook='quote', drop='montage',
         pools={0: ['strings', 'orbit', 'quote'], 1: ['quote', 'flip', 'stack', 'halftone'], 2: ['montage', 'morph', 'spectrum', 'split', 'quote'], 3: ['montage', 'flip', 'tiles', 'morph', 'split']},
         copy=dict(
             hook=['some songs *feel like a person', 'this one feels like *you'],
             quote=['we were never on *time', 'but we were always *there', 'i still know your *laugh by heart', 'some songs *feel like a person', 'you would have *loved this part', 'maybe that was the *point'],
             flip=['then', '*now', 'us', 'later', '*always', 'maybe'],
             montage=['then', '*now', 'remember', 'again', 'us', '*stay'],
             stack=['it was only', 'one summer', '*it was', 'everything'],
             words=['remember', '*stay', 'us', 'again', 'later', 'always', '*crush', 'maybe'],
             endcard=['send this to them', 'part 2 tomorrow', 'sound: instant crush']),
             ),

    # ------------------------------------------------------------------ 08 · afro house viral dance
    dict(id='08-jamaican-bam-bam', title='Jamaican (Bam Bam)', artist='HUGEL & SOLTO', template=V, brand='@YOURHANDLE',
         read='Afro house rework of Sister Nancy\'s 1982 "Bam Bam" vocal, 123 BPM, heavy percussion, a #1 Beatport Afro House and Shazam top-3 hit. A dance/viral template: black + sun yellow + green, Unbounded, comic "BAM!" panels, jelly letters, tiles that flip with the percussion.',
         look=dict(schemes=[dict(bg='#121212', ink='#f5efe1', acc='#ffd23f', sub='#1f7a4d'), dict(bg='#1f7a4d', ink='#f5efe1', acc='#ffd23f', sub='#176a41'), dict(bg='#ffd23f', ink='#121212', acc='#1f7a4d', sub='#e9bd2c')],
                   display='unbounded', text='inter', mono='mono', grain=0.25, vignette=0.45),
         hook='comic', drop='comic',
         pools={0: ['morph', 'stack', 'orbit'], 1: ['jelly', 'marquee', 'ripple', 'flip'], 2: ['comic', 'tiles', 'jelly', 'split', 'ripple'], 3: ['comic', 'tiles', 'slam', 'split', 'marquee']},
         copy=dict(
             hook=['TRY NOT', 'TO|*DANCE', 'BAM!', '*BAM!'],
             comic=['BAM!', '*BAM!', 'WHAT A|BAM BAM', 'DANCE!', 'BOOM!', '*AYY!', 'MOVE!'],
             jelly=['BAM', 'BAM', 'DANCE', 'MOVE'],
             slam=['BAM', '*BAM', 'TRY NOT', 'TO', '*DANCE', 'YOU', 'FAILED'],
             marquee=['BAM BAM', 'DANCE', 'TRY NOT TO DANCE', 'AFRO HOUSE'],
             words=['BAM', '*BAM', 'DANCE', 'MOVE', 'GROOVE', '*AYY', 'SUMMER', 'TRY NOT TO'],
             endcard=['TAG WHO CAN\'T STOP', 'FOLLOW FOR MORE', 'sound: jamaican (bam bam)'])),

    # ------------------------------------------------------------------ 09 · haryanvi rap, the car as strength
    dict(id='09-maruti', title='Maruti', artist='Dhanda Nyoliwala, Ron Likhari, Miki Malang', template=V, brand='@YOURHANDLE',
         read='2025 Haryanvi hip-hop (#33 in India) that uses the car as a symbol of strength, 90 BPM, swagger. A desi car/road viral template: black + amber, Khand (Latin + Devanagari), a speedometer that jumps on the beat, road lines, odometer, word slams.',
         look=dict(schemes=[dict(bg='#0d0d0d', ink='#f1f1f1', acc='#ffb000', sub='#232323'), dict(bg='#ffb000', ink='#0d0d0d', acc='#0d0d0d', sub='#e09a00'), dict(bg='#f1f1f1', ink='#0d0d0d', acc='#ffb000', sub='#dddddd')],
                   display='khand', text='rajdhani', mono='mono', grain=0.3, vignette=0.6),
         hook='speedo', drop='speedo',
         pools={0: ['stack', 'orbit', 'flap'], 1: ['speedo', 'flap', 'marquee', 'stack'], 2: ['speedo', 'slam', 'count', 'split', 'montage'], 3: ['slam', 'speedo', 'glitch', 'tiles', 'split']},
         copy=dict(
             speedo=['TOP GEAR', 'नो ब्रेक', 'FULL SPEED', 'देसी ENGINE', 'GAON SE'],
             slam=['GAON', 'SE', '*SHEHAR', 'नो', '*ब्रेक', 'FULL', 'SPEED', 'देसी'],
             count=['180', 'KM/H', 'NO BRAKES', 'DESI POWER'],
             flap=['GAON SE', 'SHEHAR', 'TOP GEAR', '*NO BRAKE', 'FULL SPEED'],
             stack=['CHHOTI GAADI', 'bada dil', '*NO BRAKE', 'full speed ahead'],
             words=['TOP GEAR', '*नो ब्रेक', 'देसी', 'FULL SPEED', 'ENGINE ON', 'GAON SE', '*POWER'],
             endcard=['FOLLOW FOR PART 2', 'SHARE WITH YOUR CREW', 'sound: maruti'])),

    # ------------------------------------------------------------------ 10 · UKG heat-haze product
    dict(id='10-mirage', title='Mirage', artist='MPH & Skrillex', template=P, brand='HAZE',
         read='August 2026 UK garage single: MPH\'s swing with Skrillex\'s sound-design chaos over a Red Rat dancehall sample, ~142 BPM, made in one afternoon. An eyewear summer-drop promo: sand + tomato, Unbounded, heat-haze halftone and ripple fields, a turning product box, order pings.',
         look=dict(schemes=[dict(bg='#f2e6d0', ink='#1b1410', acc='#ff4f2e', sub='#e6d5b6'), dict(bg='#ff4f2e', ink='#1b1410', acc='#f2e6d0', sub='#e43f1f'), dict(bg='#1b1410', ink='#f2e6d0', acc='#ff4f2e', sub='#2b221c')],
                   display='unbounded', text='inter', mono='mono', grain=0.3, vignette=0.4),
         hook='halftone', drop='ripple',
         pools={0: ['morph', 'halftone', 'stack'], 1: ['product', 'halftone', 'cards', 'marquee'], 2: ['ripple', 'product', 'split', 'morph', 'count'], 3: ['ripple', 'tiles', 'halftone', 'slam', 'split']},
         copy=dict(
             halftone=['HAZE', 'SUMMER', '*MIRAGE', 'UV400', 'HEAT'],
             product=['SUMMER 26 / DROP', 'UV400 LENSES', 'TITANIUM HINGE', '22 GRAMS', 'POLARISED'],
             cards=['HAZE|Order confirmed|Mirage · Tortoise', 'HAZE|Low stock|Only 40 left', 'HAZE|Order confirmed|Mirage · Black', 'HAZE|Sold out|Restock Friday'],
             count=['$89', 'ALL FRAMES', 'FREE SHIPPING', 'SUMMER DROP'],
             words=['HAZE', '*MIRAGE', 'SUMMER', 'HEAT', 'UV400', 'SEE IT', '*SHINE', 'DROP'],
             endcard=['SEE THROUGH THE HEAT', 'SHOP SUMMER 26', 'haze.eyewear'])),

    # ------------------------------------------------------------------ 11 · introspective desi rap
    dict(id='11-namastute', title='Namastute', artist='Seedhe Maut', template=V, brand='@YOURHANDLE',
         read='Seedhe Maut (Delhi) 2021: an introspective track that examines the intricacies of life, 2 minutes, half-time rap. A "thoughts" caption template: ink + saffron, Tiro Devanagari serif in lower case, one word per beat, flip cards, strings in the quiet parts.',
         look=dict(schemes=[dict(bg='#101010', ink='#ece8df', acc='#f2c14e', sub='#222222'), dict(bg='#ece8df', ink='#101010', acc='#c2410c', sub='#d9d3c6'), dict(bg='#f2c14e', ink='#101010', acc='#101010', sub='#dca935')],
                   display='tiro', text='inter', mono='mono', grain=0.35, vignette=0.6, upper=False),
         hook='quote', drop='flip',
         pools={0: ['strings', 'orbit', 'quote'], 1: ['quote', 'stack', 'flip', 'halftone'], 2: ['flip', 'quote', 'glitch', 'split', 'morph'], 3: ['flip', 'slam', 'glitch', 'split', 'tiles']},
         copy=dict(
             hook=['नमस्तुते', 'to everyone who *doubted', 'thank you'],
             quote=['to everyone who *doubted me', 'thank you, *seriously', 'the noise got *quiet', 'when the work got *loud', 'नमस्तुते to the *process', 'still here, still *writing'],
             flip=['नमस्तुते', '*thank you', 'still here', 'process', 'quiet', '*loud'],
             slam=['नमस्तुते', 'STILL', '*HERE', 'QUIET', 'WORK', '*LOUD'],
             stack=['the noise', 'got quiet', '*the work', 'got loud'],
             words=['नमस्तुते', '*still here', 'process', 'quiet', 'loud', 'thank you', '*doubt'],
             endcard=['save this for the bad days', 'follow for more', 'sound: namastute'])),

    # ------------------------------------------------------------------ 12 · restricted drop teaser
    dict(id='12-no-trespassing', title='NO TRESPASSING', artist='A$AP Rocky', template=T, brand='DROP 001',
         read='Track 7 of A$AP Rocky\'s No.1 album "Don\'t Be Dumb" (Jan 2026), 95 BPM, menacing and minimal. A members-only fashion drop teaser: black + hazard yellow, Bebas, caution tapes that sweep in on the beat, a redacted invite, a countdown, split-flap dates.',
         look=dict(schemes=[dict(bg='#0c0c0c', ink='#f0f0f0', acc='#ffd400', sub='#1e1e1e'), dict(bg='#ffd400', ink='#0c0c0c', acc='#0c0c0c', sub='#e6bf00'), dict(bg='#f0f0f0', ink='#0c0c0c', acc='#ffd400', sub='#d9d9d9')],
                   display='bebas', text='archivo', mono='mono', grain=0.35, vignette=0.65, letterbox=True),
         hook='tape', drop='tape',
         pools={0: ['redact', 'stack', 'strings'], 1: ['redact', 'flap', 'countdown', 'stack'], 2: ['tape', 'glitch', 'slam', 'split', 'flap'], 3: ['tape', 'slam', 'glitch', 'tiles', 'split']},
         copy=dict(
             tape=['NO TRESPASSING', 'PRIVATE', 'MEMBERS ONLY', 'KEEP OUT', 'DROP 001'],
             redact=['INVITE — DROP 001', 'LOCATION: UNDISCLOSED', 'DATE: 12.12', 'DRESS: ALL BLACK', 'PHONES: AT THE DOOR', '!ACCESS GRANTED'],
             countdown=['ACCESS', 'DOORS OPEN IN'],
             flap=['DROP 001', 'PRIVATE', '12.12', '*INVITE', 'ONLY'],
             slam=['PRIVATE', 'PROPERTY', 'NO', '*TRESPASSING', 'INVITE', '*ONLY'],
             words=['PRIVATE', '*KEEP OUT', 'MEMBERS', 'DROP 001', 'INVITE ONLY', '12.12', '*NO ENTRY'],
             endcard=['ACCESS BY INVITE', 'DROP 001 · 12.12', 'request access · link in bio'])),

    # ------------------------------------------------------------------ 13 · high-energy UKG drink promo
    dict(id='13-raw', title='Raw', artist='MPH', template=P, brand='VOLTA',
         read='MPH\'s debut single on Black Book Records (Jul 2025): a high-energy UK garage cut at ~131 BPM that "gives the genre a fresh angle". An energy-drink launch promo: white + teal, Teko, a can-box that spins per beat, caffeine counters, tunnels on the drop.',
         look=dict(schemes=[dict(bg='#f4f4f0', ink='#0f0f0f', acc='#00b383', sub='#e2e2dc'), dict(bg='#0f0f0f', ink='#f4f4f0', acc='#00b383', sub='#1f1f1f'), dict(bg='#00b383', ink='#0f0f0f', acc='#f4f4f0', sub='#009a70')],
                   display='teko', text='inter', mono='mono', grain=0.2, vignette=0.35),
         hook='slam', drop='tunnel',
         pools={0: ['stack', 'morph', 'orbit'], 1: ['product', 'count', 'cards', 'marquee'], 2: ['product', 'tunnel', 'split', 'eq', 'slam'], 3: ['tunnel', 'slam', 'tiles', 'split', 'glitch']},
         copy=dict(
             hook=['ZERO', 'SUGAR', '*ALL GAS'],
             slam=['RAW', '*ENERGY', 'ZERO', 'SUGAR', 'ALL', '*GAS', 'VOLTA'],
             product=['RAW CITRUS / 500ML', '160MG CAFFEINE', 'ZERO SUGAR', 'B-VITAMINS', '12 CALORIES'],
             count=['160MG', 'NATURAL CAFFEINE', 'ZERO CRASH', 'ALL NIGHT'],
             cards=['VOLTA|Order shipped|12-pack · Raw Citrus', 'VOLTA|Back in stock|Raw Citrus is back', 'VOLTA|Order shipped|24-pack · Mixed'],
             words=['RAW', '*VOLTA', 'ENERGY', 'ZERO SUGAR', 'ALL NIGHT', '*CHARGED', 'GO'],
             endcard=['RAW ENERGY. NOTHING ELSE.', 'FIND US IN STORES', 'drinkvolta.com'])),

    # ------------------------------------------------------------------ 14 · dubstep "wait for the drop"
    dict(id='14-red-lips', title='Red Lips (Skrillex Remix)', artist='GTA feat. Sam Bruno · Skrillex', template=V, brand='@YOURHANDLE',
         read='Skrillex remix: sultry vocal, then brutal mid-range dubstep drops at ~145 BPM. The classic "wait for the drop" viral template: black + lipstick red, Playfair Display (beauty) clashing with glitch, a countdown into every drop, halftone hearts, a real-spectrum visualiser.',
         look=dict(schemes=[dict(bg='#0b0b0b', ink='#f5f1ea', acc='#e8132b', sub='#1e1e1e'), dict(bg='#e8132b', ink='#0b0b0b', acc='#f5f1ea', sub='#c80f24'), dict(bg='#f5f1ea', ink='#0b0b0b', acc='#e8132b', sub='#e2ddd3')],
                   display='playfair', text='mont', mono='mono', grain=0.3, vignette=0.6),
         hook='slam', drop='glitch',
         pools={0: ['morph', 'strings', 'halftone'], 1: ['countdown', 'halftone', 'spectrum', 'flip'], 2: ['glitch', 'eq', 'spectrum', 'split', 'tunnel'], 3: ['glitch', 'slam', 'tunnel', 'tiles', 'halftone']},
         copy=dict(
             hook=['WAIT FOR', 'THE', '*DROP'],
             drop=['*THERE', 'IT', '*IS', 'BASS', '*FACE', 'RED', '*LIPS'],
             countdown=['DROP', 'BRACE YOURSELF'],
             glitch=['RED', '*LIPS', 'DROP', 'BASS', '*FACE', 'AGAIN'],
             slam=['WAIT', 'FOR', 'IT', '*RED', 'LIPS', 'BASS', '*FACE'],
             halftone=['RED', '*LIPS', 'KISS', 'DROP'],
             words=['RED LIPS', '*DROP', 'BASS', 'WAIT FOR IT', 'KISS', '*BASS FACE', 'AGAIN'],
             endcard=['DID YOUR FACE DO THIS TOO', 'FOLLOW FOR MORE DROPS', 'sound: red lips (skrillex remix)'])),

    # ------------------------------------------------------------------ 15 · comic-book action teaser
    dict(id='15-shell-shocked', title='Shell Shocked', artist='Juicy J, Wiz Khalifa, Ty Dolla $ign, Kill The Noise, Madsonik', template=T, brand='NIGHT PATROL',
         read='The 2014 action-movie anthem: trap verses into Kill The Noise dubstep drops, ~82/165 BPM, pure comic-book energy. An original comic-style game teaser: charcoal + green + yellow, Bangers, panels that slam onto the page on the beat, halftone, action bursts.',
         look=dict(schemes=[dict(bg='#121212', ink='#f4f0e6', acc='#56c42a', sub='#ffd23f'), dict(bg='#56c42a', ink='#121212', acc='#ffd23f', sub='#45a81f'), dict(bg='#ffd23f', ink='#121212', acc='#56c42a', sub='#e9bd2c')],
                   display='bangers', text='inter', mono='mono', grain=0.28, vignette=0.55, letterbox=True),
         hook='comic', drop='comic',
         pools={0: ['halftone', 'stack', 'orbit'], 1: ['comic', 'halftone', 'countdown', 'flip'], 2: ['comic', 'slam', 'split', 'glitch', 'jelly'], 3: ['comic', 'slam', 'tiles', 'split', 'halftone']},
         copy=dict(
             comic=['BOOM!', '*KRAK!', 'WHAM!', 'SHELL|SHOCKED', 'POW!', '*SKREE!', 'GO GO!'],
             slam=['NIGHT', '*PATROL', 'FOUR', 'BROTHERS', 'ONE', '*CITY', 'SHELL', 'SHOCKED'],
             countdown=['GO!', 'PATROL STARTS IN'],
             jelly=['BOOM', 'WHAM', 'POW'],
             halftone=['NIGHT', '*PATROL', 'CITY', 'BOOM'],
             words=['BOOM', '*PATROL', 'NIGHT', 'WHAM', 'SHELL SHOCKED', 'GO GO', '*CITY'],
             endcard=['THE CITY NEEDS HEROES', 'PLAY NOW · ALL PLATFORMS', 'game teaser · night patrol'])),

    # ------------------------------------------------------------------ 16 · chaos esports teaser
    dict(id='16-spitfire', title='SPITFIRE', artist='Skrillex & HAWAII SLIM', template=T, brand='FIRESTORM',
         read='From Skrillex\'s "F*CK U SKRILLEX YOU THINK UR ANDY WARHOL BUT UR NOT!! <3" (played at Ultra 2025), ~150 BPM rap-bass chaos. An esports tournament teaser in LIGHT mode for contrast: bone + fire orange, Rubik Mono One, Warhol-ish halftone and split screens, glitch slams.',
         look=dict(schemes=[dict(bg='#f0ece4', ink='#111111', acc='#ff3d00', sub='#dcd6ca'), dict(bg='#111111', ink='#f0ece4', acc='#ff3d00', sub='#222222'), dict(bg='#ff3d00', ink='#111111', acc='#f0ece4', sub='#e03500')],
                   display='rubikmono', text='inter', mono='mono', grain=0.3, vignette=0.4, letterbox=True),
         hook='glitch', drop='split',
         pools={0: ['halftone', 'stack', 'orbit'], 1: ['flap', 'countdown', 'halftone', 'glitch'], 2: ['split', 'glitch', 'slam', 'tunnel', 'tiles'], 3: ['split', 'glitch', 'slam', 'tiles', 'montage']},
         copy=dict(
             glitch=['SPIT', '*FIRE', '64 TEAMS', 'ONE', '*CROWN', 'LIVE'],
             flap=['FIRESTORM', '64 TEAMS', 'FINALS', '*LIVE', '12.20'],
             countdown=['LIVE', 'FINALS START IN'],
             slam=['64', 'TEAMS', 'ONE', '*CROWN', 'NO', 'RESPAWN'],
             split=['FIRE', '*STORM', 'FINALS', 'LIVE'],
             words=['FIRESTORM', '*LIVE', 'FINALS', '64 TEAMS', 'ONE CROWN', 'NO RESPAWN', '*SPITFIRE'],
             endcard=['FIRESTORM INVITATIONAL', 'LIVE 12.20', 'watch live · link in bio'])),

    # ------------------------------------------------------------------ 17 · tour recap
    dict(id='17-tour-shit', title='Tour Shit!', artist='Seedhe Maut', template=V, brand='@YOURHANDLE',
         read='Seedhe Maut wrote it on the "Lunch Break" album tour: ~128 BPM, celebratory, road life. A tour/travel recap template: charcoal + sky blue, Oswald, a route map that draws to the next city on the beat, split-flap tour dates, odometer of cities, photo diary.',
         look=dict(schemes=[dict(bg='#161616', ink='#f2efe8', acc='#4cc9f0', sub='#262626'), dict(bg='#f2efe8', ink='#161616', acc='#0b84b8', sub='#dedad0'), dict(bg='#4cc9f0', ink='#161616', acc='#161616', sub='#36b2d8')],
                   display='oswald', text='inter', mono='mono', grain=0.3, vignette=0.5),
         hook='flap', drop='route',
         pools={0: ['stack', 'orbit', 'flap'], 1: ['route', 'flap', 'cards', 'stack'], 2: ['route', 'montage', 'count', 'split', 'slam'], 3: ['montage', 'slam', 'tiles', 'split', 'route']},
         copy=dict(
             flap=['DELHI', 'MUMBAI', 'PUNE', 'BENGALURU', 'KOLKATA', '*SOLD OUT'],
             route=['DELHI', 'JAIPUR', 'MUMBAI', 'PUNE', 'BENGALURU', 'HYDERABAD', 'CHENNAI', 'KOLKATA', 'GUWAHATI'],
             count=['12', 'CITIES', 'SOLD OUT', 'NO SLEEP', 'TOUR LIFE'],
             cards=['Tour|Sold out|Mumbai · 2,400 tickets', 'Tour|Bus call|Lobby 6:00 AM', 'Tour|Sold out|Bengaluru · added a 2nd show', 'Tour|Soundcheck|Doors at 7'],
             montage=['DAY 01', 'SOLD OUT', '*TOUR', 'NO SLEEP', 'NEXT CITY', '*AGAIN'],
             slam=['TOUR', '*LIFE', 'NO', 'SLEEP', 'NEXT', '*CITY'],
             words=['TOUR LIFE', '*SOLD OUT', 'NEXT CITY', 'NO SLEEP', 'BUS CALL', 'DAY 12', '*ENCORE'],
             endcard=['SEE YOU IN YOUR CITY', 'TOUR DATES IN BIO', 'sound: tour shit!'])),

    # ------------------------------------------------------------------ 18 · noir ransom thriller teaser
    dict(id='18-trunks', title='Trunks', artist='A$AP Rocky · Highest 2 Lowest OST', template=T, brand='THE RANSOM',
         read='Released Aug 2025 for Spike Lee\'s "Highest 2 Lowest" (a New York kidnapping-ransom thriller, Kurosawa\'s High & Low remade) with Rocky in the lead; ~144 BPM, tense. A noir thriller teaser: near-black + brass, DM Serif + mono, a ransom dossier, a ransom odometer, split-flap clues, city photos.',
         look=dict(schemes=[dict(bg='#0e0e0c', ink='#e8e2d4', acc='#d1b06b', sub='#22211d'), dict(bg='#e8e2d4', ink='#0e0e0c', acc='#9a1b1b', sub='#d6cfbf'), dict(bg='#d1b06b', ink='#0e0e0c', acc='#0e0e0c', sub='#b8975a')],
                   display='dmserif', text='mono', mono='mono', grain=0.45, vignette=0.75, letterbox=True),
         hook='redact', drop='count',
         pools={0: ['redact', 'stack', 'strings'], 1: ['redact', 'flap', 'count', 'stack'], 2: ['count', 'montage', 'slam', 'split', 'glitch'], 3: ['slam', 'montage', 'glitch', 'split', 'tiles']},
         copy=dict(
             redact=['CASE 2508 — MISSING PERSON', 'THE WRONG KID WAS TAKEN', 'THE PRICE: SEVENTEEN MILLION', 'NO POLICE', 'NO SECOND CHANCE', '!RANSOM'],
             count=['$17,500,000', 'THE RANSOM', 'IN TRUNKS', 'BY MIDNIGHT', 'NO POLICE'],
             flap=['MIDNIGHT', 'NO POLICE', '17.5M', '*TRUNKS', 'BROOKLYN'],
             slam=['HIGH', 'AND', '*LOW', 'PAY', 'THE', '*PRICE', 'MIDNIGHT'],
             montage=['NEW YORK', '*MIDNIGHT', 'THE CALL', 'NO POLICE', 'THE DROP', '*PAY'],
             words=['RANSOM', '*MIDNIGHT', 'NO POLICE', 'THE CALL', '17.5M', 'PAY', '*TRUNKS'],
             endcard=['EVERYONE HAS A PRICE', 'IN THEATRES SOON', 'official teaser'])),

    # ------------------------------------------------------------------ 19 · philosophical illusion
    dict(id='19-vartmaan', title='Vartmaan', artist='UNIYAL · prod. Soumya Rawat', template=V, brand='@YOURHANDLE',
         read='Hindi rap by UNIYAL (Uttarakhand), Jul 2024, under 2 minutes; full title "Vartmaan Aankhon Ka Dhoka Hai" = the present is a trick of the eyes. An optical-illusion thought template: paper + magenta, Khand with Devanagari, halftone shapes that morph, tiles, orbits, captions.',
         look=dict(schemes=[dict(bg='#f1ede4', ink='#121212', acc='#e0218a', sub='#e0dbcf'), dict(bg='#121212', ink='#f1ede4', acc='#e0218a', sub='#222222'), dict(bg='#e0218a', ink='#121212', acc='#f1ede4', sub='#c51b78')],
                   display='khand', text='inter', mono='mono', grain=0.3, vignette=0.45),
         hook='halftone', drop='tiles',
         pools={0: ['orbit', 'strings', 'quote'], 1: ['halftone', 'quote', 'morph', 'stack'], 2: ['tiles', 'halftone', 'morph', 'split', 'ripple'], 3: ['tiles', 'halftone', 'slam', 'split', 'glitch']},
         copy=dict(
             halftone=['वर्तमान', '*आँखों का धोखा', 'NOW', 'ILLUSION'],
             quote=['the present is a *trick of the eyes', 'वर्तमान *आँखों का धोखा है', 'look again, *closer', 'what you saw is *already gone'],
             slam=['वर्तमान', 'LOOK', '*AGAIN', 'NOW', 'IS', '*GONE'],
             stack=['WHAT YOU SAW', 'is already gone', '*वर्तमान', 'a trick of the eyes'],
             words=['वर्तमान', '*धोखा', 'NOW', 'LOOK AGAIN', 'ILLUSION', '*GONE', 'आँखें'],
             endcard=['did you see it change?', 'follow for part 2', 'sound: vartmaan'])),

    # ------------------------------------------------------------------ 20 · grime posse-cut launch
    dict(id='20-victory-lap-five', title='Victory Lap Five', artist='Fred again.., Skepta, PlaqueBoyMax, Denzel Curry, Hanumankind & more', template=P, brand='VELOCITY 5',
         read='A 5:44 posse cut at 140 BPM: Fred again.. production with a relay of MCs (Skepta, Denzel Curry, Hanumankind, D Double E...), each verse a new energy. A running-shoe launch promo where every MC relay = a new scene: cobalt + black, Big Shoulders, laps odometer, speedo, track route, shoebox turns.',
         look=dict(schemes=[dict(bg='#1238ff', ink='#ffffff', acc='#0b0b0b', sub='#0e2ed6'), dict(bg='#0b0b0b', ink='#ffffff', acc='#1238ff', sub='#1b1b1b'), dict(bg='#ffffff', ink='#0b0b0b', acc='#1238ff', sub='#e6e6e6')],
                   display='bigshoulders', text='inter', mono='mono', grain=0.22, vignette=0.4),
         hook='slam', drop='speedo',
         pools={0: ['stack', 'orbit', 'morph'], 1: ['product', 'count', 'route', 'cards', 'phone'], 2: ['speedo', 'product', 'slam', 'split', 'marquee', 'eq'], 3: ['slam', 'tunnel', 'tiles', 'speedo', 'split', 'montage']},
         copy=dict(
             hook=['THE', 'VICTORY', '*LAP'],
             slam=['ONE', 'MORE', '*LAP', 'FASTER', 'THAN', '*YESTERDAY', 'VICTORY'],
             speedo=['FINAL LAP', 'PERSONAL BEST', 'NO LIMITS'],
             count=['42,195', 'METRES', 'ONE SHOE', 'EVERY LAP'],
             route=['START', 'KM 5', 'KM 10', 'HALF', 'KM 30', 'THE WALL', 'KM 40', 'FINISH'],
             product=['VELOCITY 5 / RACE', 'CARBON PLATE', '178 GRAMS', 'FOAM RETURN 89%', '8MM DROP'],
             phone=['START RUN', 'PACE COACH', 'SPLITS', 'SHOE MILES', 'RACE MODE'],
             cards=['Run club|New PB|10K in 38:12', 'Run club|Victory lap|Marathon finished', 'Run club|New PB|Half in 1:24'],
             marquee=['VELOCITY 5', 'VICTORY LAP', 'ONE MORE LAP', 'RACE DAY'],
             words=['VICTORY', '*LAP', 'FASTER', 'PB', 'RACE DAY', 'VELOCITY', '*ONE MORE'],
             endcard=['EVERY RUN IS A VICTORY LAP', 'SHOP VELOCITY 5', 'available now'])),
]
