// The roster as 9:16 story images:  node scripts/story.mjs   ->  out/story/roster-1.png, roster-2.png
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import { mkdirSync, rmSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const outDir = path.join(root, '..', 'out', 'story');
mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.join(root, 'src', 'index.ts') });
for (const page of [1, 2]) {
  const inputProps = { page };
  const composition = await selectComposition({ serveUrl, id: 'Roster', inputProps });
  const output = path.join(outDir, `roster-${page}.png`);
  await renderStill({ composition, serveUrl, inputProps, frame: 0, output, chromiumOptions: { gl: 'angle' } });
  console.log(`story -> ${output}`);
}
try { rmSync(serveUrl, { recursive: true, force: true }); } catch {}
