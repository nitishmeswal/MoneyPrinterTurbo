// Contact sheets for review (and for handing a style to Claude as pictures).
//   node scripts/stills.mjs sheet S01 ../review/S01.png 0.1 0.6 1.6 3 5 8 11      one still per time (s), 5 per row
//   node scripts/stills.mjs strip S01 ../review/S01-strip.png 8.0 8 2               8 frames from 8.0 s, every 2nd
//   node scripts/stills.mjs auto S01 S02 ...                                        10 evenly spaced stills -> ../review/<id>.png
//   add --mb to render with motion blur (as the final pass does)
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import { execFileSync } from 'node:child_process';
import { mkdirSync, rmSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2).filter((a) => a !== '--mb');
const mb = process.argv.includes('--mb');
const inputProps = mb ? { mb: true } : {};
const ffmpeg = process.env.FFMPEG ?? path.join(here, '..', '..', '..', '.venv', 'Lib', 'site-packages', 'imageio_ffmpeg', 'binaries', 'ffmpeg-win-x86_64-v7.1.exe');
const serveUrl = await bundle({ entryPoint: path.join(here, '..', 'src', 'index.ts') });

async function sheet(mode, id, out, frames) {
  const tmp = path.join(path.dirname(path.resolve(out)), `_tmp_${id}_${mode}`);
  rmSync(tmp, { recursive: true, force: true });
  mkdirSync(tmp, { recursive: true });
  const composition = await selectComposition({ serveUrl, id, inputProps });
  let i = 0;
  for (const f of frames(composition)) {
    const frame = Math.max(0, Math.min(composition.durationInFrames - 1, f));
    await renderStill({ composition, serveUrl, frame, inputProps, output: path.join(tmp, `${String(i++).padStart(3, '0')}.png`), scale: mode === 'strip' ? 0.2 : 0.3, chromiumOptions: { gl: 'angle' } });
  }
  const cols = mode === 'strip' ? i : Math.min(5, i);
  const rows = Math.ceil(i / cols);
  execFileSync(ffmpeg, ['-v', 'error', '-y', '-framerate', '1', '-i', path.join(tmp, '%03d.png'), '-vf', `pad=w=iw+6:h=ih+6:x=3:y=3:color=0x1b1b1b,tile=${cols}x${rows}`, '-frames:v', '1', path.resolve(out)]);
  rmSync(tmp, { recursive: true, force: true });
  console.log(`${mode} -> ${path.resolve(out)}`);
}

const [mode, ...rest] = args;
if (mode === 'auto') {
  for (const id of rest) {
    await sheet('sheet', id, path.join(here, '..', '..', 'review', `${id}.png`), (c) => Array.from({ length: 10 }, (_, k) => Math.round(((k + 0.5) / 10) * c.durationInFrames)));
  }
} else if (mode === 'strip') {
  const [id, out, start, n = 8, every = 2] = rest;
  await sheet('strip', id, out, (c) => Array.from({ length: Number(n) }, (_, i) => Math.round(Number(start) * c.fps) + i * Number(every)));
} else {
  const [id, out, ...ts] = rest;
  await sheet('sheet', id, out, (c) => ts.map((s) => Math.round(Number(s) * c.fps)));
}
