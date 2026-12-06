"""v2 direction: every film gets its OWN visual world (renderer + modes + transitions + palette + type).

v1 ran all 20 songs through one scene pool, so every film read as the same cream-poster template.
Here each world is a different way of making pictures, chosen from what the song is:

  world      technique                                   song
  ember      canvas smoke + rising embers, blade cuts     01 Blood Sweat & Tears (war epic)
  mint       engraved banknote: guilloche, bills, stamps  02 C.R.E.A.M POSSE (money)
  orbital    3D wireframe planet / warp / terrain HUD     03 Doomsday (sci-fi)
  blueprint  exploded-view line drawing + lightning       04 Frankenstein (headphones)
  pulse      ECG, activity rings, rep counter, stripes    05 GRIT (fitness app)
  iso        isometric 3D blocks, stairs, shoebox         06 Hendrix Flow (sneakers)
  vhs        camcorder footage, polaroids, CRT            07 Instant Crush (nostalgia)
  dance      rubber-hose characters dancing on the beat   08 Jamaican Bam Bam
  truck      Indian truck-art panels, road, speedometer   09 Maruti
  liquid     metaball chrome, heat haze, desert sun        10 Mirage (sunglasses)
  doodle     notebook paper, boiling pen doodles          11 Namastute
  cctv       security feeds, laser grid, keypad, alarm    12 NO TRESPASSING
  fizz       spinning can, bubbles, pour, splash          13 Raw (energy drink)
  bauhaus    geometric tiles, truchet, lips from shapes   14 Red Lips
  comic      comic page panels, bursts, speech bubbles    15 Shell Shocked
  particles  thousands of particles forming words, fire   16 SPITFIRE
  scrapbook  passport stamps, route map, tickets, photos  17 Tour Shit!
  noir       ransom letters, flashlight, evidence board   18 Trunks
  opart      moire, spirals, Riley waves, bulge checker   19 Vartmaan
  track      athletics lanes, stopwatch, photo-finish     20 Victory Lap Five

modes: name -> (copy key, min beats/state, max beats/state, fast). `fast` modes may change faster than 0.3 s.
"""

def m(copy, lo=0.5, hi=4, fast=False):
    return dict(copy=copy, lo=lo, hi=hi, fast=fast)


def S(bg, ink, acc, sub):
    return dict(bg=bg, ink=ink, acc=acc, sub=sub)


def look(schemes, d, t, mo='mono', x=None, grain=0.25, vig=0.5, upper=True):
    return dict(schemes=schemes, display=d, text=t, mono=mo, extra=x or d, grain=grain, vignette=vig, upper=upper)


WORLDS = {
    '01-blood-sweat-tears': dict(world='ember', hook='slash', drop='embers', punch=1.2, shake=1.2,
        modes=dict(smoke=m('stack', 1), banner=m('flip', 1), slash=m('slam', 0.5, 2), march=m('words', 1, 4, True), embers=m('slam', 0.5, 2), end=m('endcard', 1, 1)),
        pools={0: ['smoke', 'banner'], 1: ['banner', 'smoke', 'march'], 2: ['slash', 'march', 'embers'], 3: ['embers', 'slash', 'march']},
        trans={3: ['slash', 'burn', 'flash'], 2: ['slash', 'burn', 'cut'], 1: ['burn', 'dissolve', 'slash'], 0: ['dissolve', 'burn']},
        look=look([S('#0b0807', '#f1e4cf', '#d4291c', '#3b1d12'), S('#140806', '#f1e4cf', '#ff7a1a', '#4a1c10'), S('#2a0705', '#f1e4cf', '#ff3b1f', '#5a120c')], 'cinzel', 'gloock', grain=0.35, vig=0.8)),
    '02-cream-posse': dict(world='mint', hook='stamp', drop='bills', punch=1,
        modes=dict(guilloche=m('words', 1), bills=m('count', 0.5, 2, True), ticker=m('cards', 1), stack=m('count', 0.5, 2, True), stamp=m('slam', 0.5, 2), end=m('endcard', 1, 1)),
        pools={0: ['guilloche', 'ticker'], 1: ['ticker', 'guilloche', 'stack'], 2: ['bills', 'stamp', 'stack', 'ticker'], 3: ['bills', 'stamp', 'stack']},
        trans={3: ['blinds', 'whip', 'cut'], 2: ['whip', 'blinds', 'push'], 1: ['push', 'dissolve'], 0: ['dissolve', 'push']},
        look=look([S('#0f2a1f', '#efe7cf', '#d6b25e', '#1d4433'), S('#efe7cf', '#0f2a1f', '#1f6b47', '#d9cfae'), S('#d6b25e', '#0f2a1f', '#0f2a1f', '#b8964a')], 'bodoni', 'courier', 'courier', 'abril', grain=0.3, vig=0.6)),
    '03-doomsday': dict(world='orbital', hook='planet', drop='warp', punch=0.8, shake=1.3,
        modes=dict(planet=m('redact', 1), radar=m('flap', 1), warp=m('glitch', 0.5, 2, True), impact=m('words', 0.5, 2), terrain=m('words', 1, 4, True), end=m('endcard', 1, 1)),
        pools={0: ['planet', 'radar'], 1: ['radar', 'planet', 'terrain'], 2: ['terrain', 'impact', 'warp', 'radar'], 3: ['warp', 'impact', 'terrain']},
        trans={3: ['static', 'zoom', 'cut'], 2: ['zoom', 'static', 'iris'], 1: ['iris', 'static'], 0: ['dissolve', 'iris']},
        look=look([S('#050607', '#ffb347', '#ff5a1f', '#3a2a14'), S('#04090c', '#9fe8ff', '#ffb347', '#13303a')], 'michroma', 'mono', grain=0.4, vig=0.8)),
    '04-frankenstein': dict(world='blueprint', hook='spin', drop='bolt', punch=1,
        modes=dict(exploded=m('product', 1), bolt=m('slam', 0.5, 2), xray=m('count', 1), stitch=m('stack', 1), spin=m('words', 1, 4), end=m('endcard', 1, 1)),
        pools={0: ['stitch', 'spin', 'xray'], 1: ['exploded', 'xray', 'stitch', 'spin'], 2: ['exploded', 'spin', 'bolt', 'xray'], 3: ['bolt', 'spin', 'exploded']},
        trans={3: ['flash', 'static', 'cut'], 2: ['shutter', 'cut', 'whip'], 1: ['shutter', 'push'], 0: ['dissolve', 'shutter']},
        look=look([S('#0a0d0c', '#e8efe9', '#c6ff3d', '#1d2a24'), S('#0c1d2c', '#d8e8f5', '#c6ff3d', '#1f3a52')], 'delagothic', 'space', grain=0.25, vig=0.6)),
    '05-grit': dict(world='pulse', hook='ecg', drop='stripes', punch=1.3, shake=1.2,
        modes=dict(ecg=m('words', 1), rings=m('count', 1), reps=m('count', 0.5, 2), stripes=m('slam', 0.5, 2), app=m('phone', 1), end=m('endcard', 1, 1)),
        pools={0: ['ecg', 'rings'], 1: ['app', 'rings', 'ecg', 'reps'], 2: ['reps', 'stripes', 'app', 'rings'], 3: ['stripes', 'reps', 'ecg']},
        trans={3: ['whip', 'blinds', 'cut'], 2: ['whip', 'push', 'cut'], 1: ['push', 'blinds'], 0: ['dissolve', 'push']},
        look=look([S('#111111', '#f5f1ea', '#ff5a00', '#2a2a2a'), S('#ff5a00', '#111111', '#f5f1ea', '#d44a00'), S('#1a1a1a', '#f5f1ea', '#c6ff3d', '#2e2e2e')], 'anton', 'space', x='bigshoulders', grain=0.28, vig=0.55)),
    '06-hendrix-flow': dict(world='iso', hook='cubes', drop='city', punch=0.8,
        modes=dict(city=m('words', 0.5, 2, True), stairs=m('words', 1), box=m('product', 1), dominos=m('jelly', 0.5, 2, True), cubes=m('marquee', 1), end=m('endcard', 1, 1)),
        pools={0: ['box', 'stairs'], 1: ['stairs', 'box', 'dominos', 'cubes'], 2: ['city', 'dominos', 'cubes', 'stairs'], 3: ['city', 'dominos', 'cubes']},
        trans={3: ['tiles', 'push', 'cut'], 2: ['tiles', 'push', 'drop'], 1: ['push', 'drop'], 0: ['dissolve', 'tiles']},
        look=look([S('#f4e9da', '#2b1d16', '#e2552b', '#7fb3a6'), S('#2b1d16', '#f4e9da', '#f2a93b', '#e2552b'), S('#9cc9bd', '#2b1d16', '#e2552b', '#f4e9da')], 'syne', 'space', grain=0.18, vig=0.3)),
    '07-instant-crush': dict(world='vhs', hook='tape', drop='crt', punch=0.6, shake=0.6,
        modes=dict(tape=m('quote', 2), polaroid=m('flip', 1), rewind=m('words', 0.5, 2, True), crt=m('montage', 0.5, 2), heart=m('stack', 1), end=m('endcard', 1, 1)),
        pools={0: ['tape', 'polaroid', 'heart'], 1: ['polaroid', 'tape', 'heart', 'crt'], 2: ['crt', 'rewind', 'polaroid', 'tape'], 3: ['crt', 'rewind', 'polaroid']},
        trans={3: ['tracking', 'cut', 'zoom'], 2: ['tracking', 'static', 'cut'], 1: ['tracking', 'dissolve'], 0: ['dissolve', 'tracking']},
        look=look([S('#0d0b10', '#f3e9dc', '#ff6b5a', '#2a2230'), S('#1b1320', '#f3e9dc', '#ffd36b', '#3a2a40')], 'instrument', 'vt323', 'vt323', grain=0.45, vig=0.7, upper=False)),
    '08-jamaican-bam-bam': dict(world='dance', hook='solo', drop='crowd', punch=1,
        modes=dict(solo=m('comic', 1, 2), crowd=m('jelly', 1, 2), mirror=m('slam', 1, 2), speaker=m('marquee', 1, 2), timer=m('hook', 1, 2), end=m('endcard', 1, 1)),
        pools={0: ['speaker', 'solo'], 1: ['solo', 'timer', 'speaker', 'mirror'], 2: ['crowd', 'mirror', 'solo', 'speaker'], 3: ['crowd', 'mirror', 'solo']},
        trans={3: ['drop', 'iris', 'whip'], 2: ['drop', 'whip', 'iris'], 1: ['iris', 'drop'], 0: ['iris', 'dissolve']},
        look=look([S('#ffd23f', '#141414', '#e63946', '#1f9d55'), S('#1f9d55', '#141414', '#ffd23f', '#e63946'), S('#ff8c42', '#141414', '#ffd23f', '#1f9d55')], 'luckiest', 'fredoka', 'fredoka', grain=0.15, vig=0.3)),
    '09-maruti': dict(world='truck', hook='speedo', drop='road', punch=1.1,
        modes=dict(road=m('speedo', 0.5, 2, True), panel=m('slam', 0.5, 2), speedo=m('count', 1), lights=m('flap', 1), end=m('endcard', 1, 1)),
        pools={0: ['panel', 'lights'], 1: ['lights', 'panel', 'speedo', 'road'], 2: ['road', 'speedo', 'panel', 'lights'], 3: ['road', 'panel', 'speedo']},
        trans={3: ['whip', 'blinds', 'cut'], 2: ['whip', 'blinds', 'push'], 1: ['blinds', 'push'], 0: ['dissolve', 'blinds']},
        look=look([S('#0f3d3a', '#fff4d6', '#ffb703', '#e63946'), S('#7a1020', '#fff4d6', '#ffb703', '#0f7c6e'), S('#1a1a1a', '#fff4d6', '#ffb703', '#e63946')], 'yatra', 'rozha', x='shrikhand', grain=0.3, vig=0.55)),
    '10-mirage': dict(world='liquid', hook='haze', drop='blobs', punch=0.8,
        modes=dict(blobs=m('halftone', 0.5, 2, True), sun=m('words', 1), lens=m('product', 1), haze=m('words', 1), drip=m('count', 1), end=m('endcard', 1, 1)),
        pools={0: ['sun', 'haze'], 1: ['lens', 'sun', 'haze', 'drip'], 2: ['blobs', 'lens', 'drip', 'sun'], 3: ['blobs', 'haze', 'drip']},
        trans={3: ['goo', 'zoom', 'cut'], 2: ['goo', 'zoom'], 1: ['goo', 'dissolve'], 0: ['dissolve', 'goo']},
        look=look([S('#f6d9b8', '#2a1410', '#ff4f2e', '#f2a65a'), S('#2a1410', '#f6d9b8', '#ff4f2e', '#7a3324'), S('#ff4f2e', '#2a1410', '#fff1dc', '#ffb36b')], 'unbounded', 'italiana', grain=0.22, vig=0.35)),
    '11-namastute': dict(world='doodle', hook='note', drop='scribble', punch=0.6, shake=0.5,
        modes=dict(note=m('quote', 1), circle=m('flip', 1), stick=m('words', 1), scribble=m('slam', 0.5, 2), sticky=m('stack', 1), end=m('endcard', 1, 1)),
        pools={0: ['note', 'sticky'], 1: ['note', 'circle', 'sticky', 'stick'], 2: ['circle', 'stick', 'scribble', 'note'], 3: ['scribble', 'stick', 'circle']},
        trans={3: ['ink', 'push', 'cut'], 2: ['tear', 'ink', 'push'], 1: ['tear', 'dissolve'], 0: ['dissolve', 'tear']},
        look=look([S('#f7f3e8', '#1d2a5b', '#e4572e', '#9fc3e6'), S('#fdf0b0', '#1d2a5b', '#e4572e', '#e9d77a')], 'kalam', 'caveat', 'kalam', grain=0.2, vig=0.3, upper=False)),
    '12-no-trespassing': dict(world='cctv', hook='laser', drop='alarm', punch=0.9,
        modes=dict(quad=m('redact', 1), laser=m('tape', 0.5, 2), keypad=m('flap', 0.5, 2), scan=m('words', 1), alarm=m('slam', 0.5, 2), end=m('endcard', 1, 1)),
        pools={0: ['quad', 'scan'], 1: ['quad', 'keypad', 'scan', 'laser'], 2: ['laser', 'keypad', 'alarm', 'quad'], 3: ['alarm', 'laser', 'keypad']},
        trans={3: ['static', 'cut', 'flash'], 2: ['static', 'shutter', 'cut'], 1: ['static', 'shutter'], 0: ['static', 'dissolve']},
        look=look([S('#050505', '#e9f1e6', '#ff2a2a', '#1b1f1b'), S('#0a0a0a', '#e9f1e6', '#ffd400', '#222222')], 'staatliches', 'mono', grain=0.45, vig=0.75)),
    '13-raw': dict(world='fizz', hook='splash', drop='splash', punch=1.1,
        modes=dict(can=m('product', 1), bubbles=m('words', 1), pour=m('count', 1), splash=m('slam', 0.5, 2), label=m('product', 1), end=m('endcard', 1, 1)),
        pools={0: ['bubbles', 'can'], 1: ['can', 'label', 'pour', 'bubbles'], 2: ['can', 'pour', 'splash', 'bubbles'], 3: ['splash', 'can', 'pour']},
        trans={3: ['goo', 'zoom', 'flash'], 2: ['goo', 'whip', 'zoom'], 1: ['goo', 'push'], 0: ['dissolve', 'goo']},
        look=look([S('#0b0b0b', '#f4fff0', '#b6ff2e', '#1d3b16'), S('#b6ff2e', '#0b0b0b', '#0b0b0b', '#93d81d'), S('#00b383', '#0b0b0b', '#b6ff2e', '#009a70')], 'bungee', 'inter', grain=0.2, vig=0.4)),
    '14-red-lips': dict(world='bauhaus', hook='wait', drop='lips', punch=1.2, shake=1.3,
        modes=dict(grid=m('words', 0.5, 2, True), truchet=m('halftone', 0.5, 2, True), poster=m('glitch', 1), lips=m('drop', 0.5, 2), wait=m('countdown', 1), end=m('endcard', 1, 1)),
        pools={0: ['poster', 'truchet'], 1: ['wait', 'poster', 'truchet', 'grid'], 2: ['grid', 'truchet', 'poster', 'lips'], 3: ['lips', 'grid', 'truchet']},
        trans={3: ['tiles', 'iris', 'cut'], 2: ['tiles', 'iris', 'blinds'], 1: ['iris', 'tiles'], 0: ['iris', 'dissolve']},
        look=look([S('#efe6d2', '#141414', '#d7261e', '#1d4fa0'), S('#141414', '#efe6d2', '#d7261e', '#f2b51d'), S('#d7261e', '#141414', '#efe6d2', '#1d4fa0')], 'rubikmono', 'space', x='bodoni', grain=0.2, vig=0.3)),
    '15-shell-shocked': dict(world='comic', hook='cover', drop='pow', punch=1.1, shake=1.3,
        modes=dict(panels=m('slam', 1, 2), pow=m('comic', 0.5, 2), speed=m('words', 0.5, 2), bubble=m('bubble', 1), cover=m('cover', 1), end=m('endcard', 1, 1)),
        pools={0: ['bubble', 'cover'], 1: ['panels', 'bubble', 'speed'], 2: ['panels', 'pow', 'speed', 'bubble'], 3: ['pow', 'panels', 'speed']},
        trans={3: ['panel', 'flash', 'cut'], 2: ['panel', 'whip', 'cut'], 1: ['panel', 'push'], 0: ['panel', 'dissolve']},
        look=look([S('#fff4d6', '#111111', '#3fb93a', '#ffd23f'), S('#3fb93a', '#111111', '#ffd23f', '#e63946'), S('#141414', '#fff4d6', '#3fb93a', '#ffd23f')], 'bangers', 'inter', x='luckiest', grain=0.18, vig=0.35)),
    '16-spitfire': dict(world='particles', hook='form', drop='burst', punch=1, shake=1.2,
        modes=dict(form=m('glitch', 1, 2), vortex=m('words', 1), fire=m('slam', 0.5, 2), burst=m('split', 1, 2), grid=m('flap', 1), end=m('endcard', 1, 1)),
        pools={0: ['vortex', 'grid'], 1: ['form', 'grid', 'vortex'], 2: ['form', 'fire', 'grid', 'burst'], 3: ['burst', 'fire', 'form']},
        trans={3: ['zoom', 'flash', 'burn'], 2: ['zoom', 'burn', 'cut'], 1: ['dissolve', 'zoom'], 0: ['dissolve']},
        look=look([S('#060403', '#fff3e0', '#ff4d00', '#ffb000'), S('#0a0612', '#fff3e0', '#ff2e63', '#ffb000')], 'blackops', 'rajdhani', grain=0.25, vig=0.6)),
    '17-tour-shit': dict(world='scrapbook', hook='stamps', drop='photos', punch=0.9,
        modes=dict(stamps=m('flap', 0.5, 2), map=m('route', 1), tickets=m('cards', 1), photos=m('montage', 0.5, 2), dates=m('route', 0.5, 2), end=m('endcard', 1, 1)),
        pools={0: ['map', 'dates'], 1: ['map', 'tickets', 'dates', 'stamps'], 2: ['stamps', 'photos', 'map', 'tickets'], 3: ['photos', 'stamps', 'dates']},
        trans={3: ['tear', 'drop', 'cut'], 2: ['tear', 'drop', 'push'], 1: ['tear', 'drop'], 0: ['tear', 'dissolve']},
        look=look([S('#cfae84', '#1e1a16', '#1f5fa8', '#b5312a'), S('#ede4d3', '#1e1a16', '#b5312a', '#1f5fa8')], 'specialelite', 'courier', 'courier', 'rye', grain=0.3, vig=0.45)),
    '18-trunks': dict(world='noir', hook='flashlight', drop='ransom', punch=0.9, shake=1.1,
        modes=dict(ransom=m('slam', 0.5, 2), flashlight=m('redact', 1), board=m('flap', 1), headline=m('montage', 1, 2), meter=m('count', 1), end=m('endcard', 1, 1)),
        pools={0: ['flashlight', 'board'], 1: ['flashlight', 'board', 'meter', 'headline'], 2: ['ransom', 'headline', 'meter', 'board'], 3: ['ransom', 'headline', 'meter']},
        trans={3: ['shutter', 'flash', 'cut'], 2: ['shutter', 'whip', 'cut'], 1: ['shutter', 'dissolve'], 0: ['dissolve', 'iris']},
        look=look([S('#0b0a09', '#e9e1cf', '#b3121b', '#c9a86a'), S('#e9e1cf', '#0b0a09', '#b3121b', '#8a7a5c')], 'abril', 'specialelite', 'courier', 'bodoni', grain=0.45, vig=0.8)),
    '19-vartmaan': dict(world='opart', hook='moire', drop='checker', punch=0.8,
        modes=dict(moire=m('halftone', 1), spiral=m('words', 1), waves=m('quote', 2), checker=m('slam', 0.5, 2, True), cafe=m('stack', 1), end=m('endcard', 1, 1)),
        pools={0: ['waves', 'moire', 'cafe'], 1: ['moire', 'spiral', 'cafe', 'waves'], 2: ['checker', 'spiral', 'moire', 'cafe'], 3: ['checker', 'spiral', 'moire']},
        trans={3: ['iris', 'cut', 'zoom'], 2: ['iris', 'blinds', 'zoom'], 1: ['iris', 'blinds'], 0: ['iris', 'dissolve']},
        look=look([S('#f2eee6', '#0d0d0d', '#e0218a', '#cfc9bd'), S('#0d0d0d', '#f2eee6', '#e0218a', '#2a2a2a')], 'rozha', 'khand', grain=0.18, vig=0.3)),
    '20-victory-lap-five': dict(world='track', hook='streak', drop='finish', punch=1,
        modes=dict(lanes=m('route', 1), stopwatch=m('count', 1), finish=m('slam', 0.5, 2), streak=m('words', 0.5, 2), splits=m('cards', 1), end=m('endcard', 1, 1)),
        pools={0: ['lanes', 'splits'], 1: ['lanes', 'stopwatch', 'splits', 'streak'], 2: ['streak', 'stopwatch', 'finish', 'lanes'], 3: ['finish', 'streak', 'stopwatch']},
        trans={3: ['whip', 'cut', 'flash'], 2: ['whip', 'push', 'cut'], 1: ['whip', 'push'], 0: ['dissolve', 'whip']},
        look=look([S('#c8432b', '#ffffff', '#0b0b0b', '#a83620'), S('#0b0b0b', '#ffffff', '#ff5a1f', '#c8432b'), S('#1238ff', '#ffffff', '#ffdd00', '#0b0b0b')], 'teko', 'bigshoulders', grain=0.2, vig=0.4)),
}

# copy the worlds need that v1 did not have
EXTRA_COPY = {
    '15-shell-shocked': dict(bubble=['WHO GOES|THERE?', 'THE CITY|IS QUIET...', 'TOO|QUIET.', '*NIGHT|PATROL!', 'SHELLS|UP!', 'LET\'S|ROLL!'],
                             cover=['NIGHT PATROL', '#1', 'SHELL SHOCKED', 'THE CITY NEEDS HEROES']),
    '08-jamaican-bam-bam': dict(hook=['TRY NOT', 'TO|*DANCE', 'BAM!', '*BAM!']),
}
