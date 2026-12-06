// Contact sheets for review.
//   node scripts/stills.mjs blocks F06            one still per block (at 60% of the block) -> ../review/F06.png
//   node scripts/stills.mjs at F06 out.png 1.2 3.4 one still per time (s)
//   node scripts/stills.mjs strip F06 out.png 58.5 10 2   10 frames from 58.5 s, every 2nd frame
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync, rmSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const ffmpeg = path.join(here, '..', '..', '..', '.venv', 'Lib', 'site-packages', 'imageio_ffmpeg', 'binaries', 'ffmpeg-win-x86_64-v7.1.exe');
const serveUrl = await bundle({ entryPoint: path.join(here, '..', 'src', 'index.ts') });
const planOf = (id) => {
  const files = ['01-blood-sweat-tears', '02-cream-posse', '03-doomsday', '04-frankenstein', '05-grit', '06-hendrix-flow', '07-instant-crush', '08-jamaican-bam-bam', '09-maruti', '10-mirage', '11-namastute', '12-no-trespassing', '13-raw', '14-red-lips', '15-shell-shocked', '16-spitfire', '17-tour-shit', '18-trunks', '19-vartmaan', '20-victory-lap-five'];
  const f = files.find((x) => x.startsWith(id.slice(1)));
  return JSON.parse(readFileSync(path.join(here, '..', 'src', 'plans', `${f}.json`), 'utf8'));
};

async function sheet(id, out, frames, scale = 0.25, cols = 6) {
  const tmp = path.join(path.dirname(path.resolve(out)), `_tmp_${id}_${Date.now()}`);
  mkdirSync(tmp, { recursive: true });
  const composition = await selectComposition({ serveUrl, id });
  let i = 0;
  for (const f of frames) {
    const frame = Math.max(0, Math.min(composition.durationInFrames - 1, Math.round(f)));
    await renderStill({ composition, serveUrl, frame, output: path.join(tmp, `${String(i++).padStart(3, '0')}.png`), scale, chromiumOptions: { gl: 'angle' } });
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
} else if (mode === 'strip') {
  const [out, start, n = 8, every = 2] = rest;
  await sheet(id, out, Array.from({ length: Number(n) }, (_, i) => Number(start) * 30 + i * Number(every)), 0.25, Number(n));
} else {
  const [out, ...ts] = rest;
  await sheet(id, out, ts.map((s) => Number(s) * 30), 0.3, 5);
}
