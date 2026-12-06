// Review sheets: two moments of every shot (40% and 85% through it), one sheet per film, one bundle.
//   node scripts/sheets.mjs                 # every film
//   node scripts/sheets.mjs Teaser Voice
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import { execFileSync } from 'node:child_process';
import { mkdirSync, rmSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.join(here, '..', '..', 'out');
const ffmpeg = path.join(here, '..', '..', '..', '..', '.venv', 'Lib', 'site-packages', 'imageio_ffmpeg', 'binaries', 'ffmpeg-win-x86_64-v7.1.exe');

// bpm and shot boundaries (beats) per film, matching src/films/*
const PLAN = {
  Teaser: [132, [0, 8, 10, 14, 18, 22, 26, 30, 36, 44]],
  Intro: [124, [0, 12, 18, 32, 46, 60, 74, 88, 96]],
  Hero: [128, [0, 8, 14, 17, 33, 45, 59, 71, 83, 95, 110, 120]],
  Voice: [126, [0, 8, 10, 20, 30, 40, 50, 64, 72]],
  Cards: [134, [0, 8, 10, 26, 38, 48, 56, 64]],
  Steps: [128, [0, 8, 10, 16, 32, 44, 56, 70, 80, 88]],
  Personality: [122, [0, 8, 10, 22, 46, 56, 64, 72]],
  Momentum: [130, [0, 8, 10, 26, 40, 52, 60, 68]],
  Formats: [136, [0, 8, 10, 26, 46, 62, 80, 88]],
  Brain: [126, [0, 8, 10, 18, 26, 34, 42, 50, 58, 72, 80]],
  Thoughts: [124, [0, 8, 10, 28, 40, 54, 64, 72]],
  Crown: [120, [0, 8, 10, 24, 36, 46, 58, 68, 76]],
  Score: [132, [0, 8, 10, 28, 40, 52, 64, 72]],
  Week: [128, [0, 8, 10, 26, 38, 48, 56, 64]],
  Dash: [124, [0, 8, 10, 26, 38, 50, 60, 68]],
  Bird: [134, [0, 8, 10, 26, 38, 56, 68, 80, 88]],
  Sessions: [126, [0, 8, 10, 26, 40, 50, 60, 68]],
  Milestones: [130, [0, 8, 10, 26, 36, 48, 56, 64]],
  Dump: [118, [0, 24, 26, 44, 56, 66, 76, 84]],
  Cold: [122, [0, 8, 10, 24, 36, 52, 60, 68, 76]]
};

const films = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(PLAN);
const serveUrl = await bundle({ entryPoint: path.join(here, '..', 'src', 'index.ts') });
for (const id of films) {
  const [bpm, b] = PLAN[id];
  const spb = 60 / bpm;
  const times = [];
  for (let i = 0; i < b.length - 1; i++) {
    const a = b[i] * spb;
    const d = (b[i + 1] - b[i]) * spb;
    times.push(a + 0.4 * d, a + 0.85 * d);
  }
  const tmp = path.join(OUT, `_sheet_${id}`);
  rmSync(tmp, { recursive: true, force: true });
  mkdirSync(tmp, { recursive: true });
  const composition = await selectComposition({ serveUrl, id });
  let i = 0;
  for (const s of times) {
    const frame = Math.min(composition.durationInFrames - 1, Math.round(s * composition.fps));
    await renderStill({ composition, serveUrl, frame, output: path.join(tmp, `${String(i++).padStart(3, '0')}.png`), scale: 0.3 });
  }
  const cols = 4;
  const rows = Math.ceil(times.length / cols);
  const sheet = path.join(OUT, `${id.toLowerCase()}-sheet.png`);
  execFileSync(ffmpeg, ['-v', 'error', '-y', '-framerate', '1', '-i', path.join(tmp, '%03d.png'), '-vf', `pad=w=iw+6:h=ih+6:x=3:y=3:color=white,tile=${cols}x${rows}`, '-frames:v', '1', sheet]);
  rmSync(tmp, { recursive: true, force: true });
  console.log(`sheet ${id} -> ${sheet}`);
}
