// Render many shorts with one bundle.
//   node scripts/render.mjs i01-levels-d1 p03-press-d2 ...
//   node scripts/render.mjs --stills <sheet.png> id@sec id@sec ...   (sec may be "end" or "r" = payoff, "r1.5" = 1.5 s after it)
import { bundle } from '@remotion/bundler';
import { renderMedia, renderStill, selectComposition } from '@remotion/renderer';
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.join(here, '..');
// VIRAL_RAW puts the big intermediate renders on another drive (finish.py reads the same variable)
const out = process.env.VIRAL_RAW || path.join(root, '..', 'out', 'raw');
const statusPath = path.join(root, '..', 'out', 'render_status.json');
const ffmpeg = path.join(root, '..', '..', '.venv', 'Lib', 'site-packages', 'imageio_ffmpeg', 'binaries', 'ffmpeg-win-x86_64-v7.1.exe');
const COMP = { play: 'Play', mech: 'Mech', breaker: 'Breaker', cups: 'Cups', spin: 'Spin', pixel: 'Pixel', rings: 'Rings' };

const args = process.argv.slice(2);
const GL = process.env.GL || 'angle';
const CONCURRENCY = Number(process.env.CONCURRENCY || 8);
const serveUrl = await bundle({ entryPoint: path.join(root, 'src', 'index.ts') });

const dataOf = (id) => JSON.parse(readFileSync(path.join(root, 'public', 'data', `${id}.json`), 'utf8'));
const compFor = async (id) => {
  const data = dataOf(id);
  const inputProps = { id };
  const composition = await selectComposition({ serveUrl, id: COMP[data.engine], inputProps, timeoutInMilliseconds: 120000 });
  return { composition, inputProps, data };
};

if (args[0] === '--stills') {
  const [, sheet, ...shots] = args;
  const tmp = path.join(path.dirname(path.resolve(sheet)), `_stills_${path.basename(sheet, '.png')}`);
  rmSync(tmp, { recursive: true, force: true });
  mkdirSync(tmp, { recursive: true });
  let i = 0;
  for (const shot of shots) {
    const [id, s] = shot.split('@');
    const { composition, inputProps, data } = await compFor(id);
    const pay = Math.round((data.payoffAt ?? 0) * 60);
    const at = s === 'end' ? composition.durationInFrames - 30 : s.startsWith('r') ? pay + Math.round(Number(s.slice(1) || 0) * 60) : Math.round(Number(s) * 60);
    const frame = Math.max(0, Math.min(composition.durationInFrames - 1, at));
    await renderStill({ composition, serveUrl, inputProps, frame, output: path.join(tmp, `${String(i++).padStart(3, '0')}.png`), scale: 0.4, chromiumOptions: { gl: GL }, timeoutInMilliseconds: 120000 });
  }
  const cols = Math.min(5, shots.length);
  const rows = Math.ceil(shots.length / cols);
  execFileSync(ffmpeg, ['-v', 'error', '-y', '-framerate', '1', '-i', path.join(tmp, '%03d.png'), '-vf', `pad=w=iw+8:h=ih+8:x=4:y=4:color=white,tile=${cols}x${rows}`, '-frames:v', '1', path.resolve(sheet)]);
  console.log(`sheet -> ${path.resolve(sheet)}`);
} else {
  mkdirSync(out, { recursive: true });
  for (const id of args) {
    const t0 = Date.now();
    const { composition, inputProps } = await compFor(id);
    const outputLocation = path.join(out, `${id}.mp4`);
    for (let attempt = 1; ; attempt++) {
      try {
        let last = 0;
        const total = composition.durationInFrames;
        const onProgress = ({ renderedFrames, encodedFrames }) => {
          const now = Date.now();
          if (now - last < 500) return;
          last = now;
          try {
            writeFileSync(statusPath, JSON.stringify({ id, rendered: renderedFrames, encoded: encodedFrames, total, t: now / 1000, started: t0 / 1000 }));
          } catch {}
        };
        await renderMedia({ composition, serveUrl, codec: 'h264', crf: 14, x264Preset: 'ultrafast', inputProps, outputLocation, concurrency: CONCURRENCY, audioBitrate: '256k', timeoutInMilliseconds: 180000, chromiumOptions: GL ? { gl: GL } : {}, onProgress });
        break;
      } catch (e) {
        if (attempt >= 3) throw e;
        console.log(`retry ${id} (attempt ${attempt + 1}): ${String(e).slice(0, 120)}`);
      }
    }
    console.log(`rendered ${id} (${(composition.durationInFrames / 60).toFixed(1)}s) in ${((Date.now() - t0) / 1000).toFixed(0)}s -> ${outputLocation}`);
  }
}
// the bundle is a full copy of public/ in %TEMP%; drop it so renders don't fill the disk
try { rmSync(serveUrl, { recursive: true, force: true }); } catch {}
