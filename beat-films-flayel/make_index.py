"""out/INDEX.md: every film (full + 15 s cut-down) per topic, from the plans and topics.

    .venv\\Scripts\\python.exe beat-films-flayel\\make_index.py
"""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('flayel_films', HERE / 'films.py')
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
PLANS = HERE / 'motion' / 'src' / 'plans'
SONG = {'18-trunks': 'Trunks', '20-victory-lap-five': 'Victory Lap Five', '05-grit': 'GRIT', '12-no-trespassing': 'NO TRESPASSING',
        '17-tour-shit': 'Tour Shit!', '09-maruti': 'Maruti', '01-blood-sweat-tears': 'Blood Sweat & Tears',
        '07-instant-crush': 'Instant Crush', '16-spitfire': 'SPITFIRE', '11-namastute': 'Namastute'}


def dur(fid):
    f = PLANS / f'{fid}.json'
    return json.loads(f.read_text(encoding='utf-8'))['duration'] if f.exists() else None


L = ['# FLAYEL beat-films: the 400 films', '',
     'Every film is 1080x1920 at 30 fps, carries the song instrumental only (no voice, vocals removed with Demucs),',
     'is mastered to about -14 LUFS, and ends on the flayel.com end card. Files: `out/<topic>-<world>.mp4` (full) and',
     '`out/<topic>-<world>-15s.mp4` (15 s cut-down: hook, the bird on the drop, one real product shot, end card).',
     'QC rows: `out/QC.md`. Review sheets: `review/qc_<topic>.jpg` and `review/qc_<topic>-15s.jpg`.', '',
     '- **Series A (A01-A10):** what Flayel is and why.',
     '- **Series B (B01-B10):** start here, for beginners and for builders who are not developers.', '']
for series, topics in (('A', F.TOPICS), ('B', F.TOPICS_B)):
    L.append(f'# Series {series}')
    L.append('')
    for tid, t in topics.items():
        hook = ' '.join(h.replace('|', ' ').replace('*', '') for h in t['hook'])
        L += [f"## {tid} · {t['title']}", f'Hook: "{hook}" · end: "{" ".join(t["end"])}"', '',
              '| world / song | full film | 15 s cut |', '|---|---|---|']
        for w in F.ORDER:
            fid = f'{tid}-{w}'
            d, c = dur(fid), dur(fid + '-15s')
            L.append(f"| {w} / {SONG[F.WORLDS[w]['song']]} | `{fid}.mp4` {d:.1f} s | `{fid}-15s.mp4` {c:.1f} s |")
        L.append('')
(HERE / 'out' / 'INDEX.md').write_text('\n'.join(L), encoding='utf-8')
print(HERE / 'out' / 'INDEX.md', sum(1 for x in L if x.startswith('| ') and '.mp4' in x) * 2, 'films')
