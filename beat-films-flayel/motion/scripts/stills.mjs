// Contact sheets for review.
//   node scripts/stills.mjs blocks F06            one still per block (at 60% of the block) -> ../review/F06.png
//   node scripts/stills.mjs at F06 out.png 1.2 3.4 one still per time (s)
//   node scripts/stills.mjs strip F06 out.png 58.5 10 2   10 frames from 58.5 s, every 2nd frame
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync, readdirSync, rmSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const ffmpeg = path.join(here, '..', '..', '..', '.venv', 'Lib', 'site-packages', 'imageio_ffmpeg', 'binaries', 'ffmpeg-win-x86_64-v7.1.exe');
const serveUrl = await bundle({ entryPoint: path.join(here, '..', 'src', 'index.ts') });
process.on('exit', () => { try { rmSync(serveUrl, { recursive: true, force: true }); } catch {} });
const planOf = (id) => {
  const dir = path.join(here, '..', 'src', 'plans');
  // exact id first: 'A01-noir-15s.json' sorts before 'A01-noir.json' and a prefix match picked the cut-down's blocks
  const fs = readdirSync(dir);
  const f = fs.find((x) => x === `${id}.json`) ?? fs.find((x) => x.startsWith(id) && x.endsWith('.json'));
  return JSON.parse(readFileSync(path.join(dir, f), 'utf8'));
};

async function sheet(id, out, frames, scale = 0.25, cols = 6) {
  const tmp = path.join(path.dirname(path.resolve(out)), `_tmp_${id}_${Date.now()}`);
  mkdirSync(tmp, { recursive: true });
  const composition = await selectComposition({ serveUrl, id });
  let i = 0;
  for (const f of frames) {
    const frame = Math.max(0, Math.min(composition.durationInFrames - 1, Math.round(f)));
    await renderStill({ composition, serveUrl, frame, output: path.join(tmp, `${String(i++).padStart(3, '0')}.png`), scale, chromiumOptions: { gl: 'angle' }, timeoutInMilliseconds: 120000 });
  }
  const c = Math.min(cols, i);
  const rows = Math.ceil(i / c);
  execFileSync(ffmpeg, ['-v', 'error', '-y', '-framerate', '1', '-i', path.join(tmp, '%03d.png'), '-vf', `pad=w=iw+6:h=ih+6:x=3:y=3:color=0x1b1b1b,tile=${c}x${rows}`, '-frames:v', '1', path.resolve(out)]);
  rmSync(tmp, { recursive: true, force: true });
  console.log(`sheet -> ${path.resolve(out)}`);
}

const [mode, id, ...rest] = process.argv.slice(2);
if (mode === 'blocks') {
  for (const one of [id, ...rest]) {
    const p = planOf(one);
    const bt = (x) => (x < p.beats.length ? p.beats[x] : p.duration);
    const frames = p.blocks.map((b, k) => {
      const a = bt(b.a), z = k === p.blocks.length - 1 ? p.duration : bt(b.b);
      return (a + (z - a) * 0.6) * 30;
    });
    await sheet(one, path.join(here, '..', '..', 'review', `${one}.png`), frames, 0.2, 8);
  }
} else if (mode === 'multi') {
  // node scripts/stills.mjs multi out.png A01-noir@29.9 A01-track@30.6 ...   one frame from each film, one sheet
  const out = id;
  const tmp = path.join(path.dirname(path.resolve(out)), `_tmp_multi_${Date.now()}`);
  mkdirSync(tmp, { recursive: true });
  let i = 0;
  for (const spec of rest) {
    const [comp, sec] = spec.split('@');
    const composition = await selectComposition({ serveUrl, id: comp });
    await renderStill({ composition, serveUrl, frame: Math.round(Number(sec) * 30), output: path.join(tmp, `${String(i++).padStart(3, '0')}.png`), scale: 0.25, chromiumOptions: { gl: 'angle' }, timeoutInMilliseconds: 120000 });
  }
  const c = Math.min(10, i);
  execFileSync(ffmpeg, ['-v', 'error', '-y', '-framerate', '1', '-i', path.join(tmp, '%03d.png'), '-vf', `pad=w=iw+6:h=ih+6:x=3:y=3:color=0x1b1b1b,tile=${c}x${Math.ceil(i / c)}`, '-frames:v', '1', path.resolve(out)]);
  rmSync(tmp, { recursive: true, force: true });
  console.log(`sheet -> ${path.resolve(out)}`);
} else if (mode === 'strip') {
  const [out, start, n = 8, every = 2] = rest;
  await sheet(id, out, Array.from({ length: Number(n) }, (_, i) => Number(start) * 30 + i * Number(every)), 0.25, Number(n));
} else {
  const [out, ...ts] = rest;
  await sheet(id, out, ts.map((s) => Number(s) * 30), 0.3, 5);
}
// the bundle copies public/ (2.3 GB): never leave it in %TEMP% (C: filled up on 2026-12-02)
rmSync(serveUrl, { recursive: true, force: true });
