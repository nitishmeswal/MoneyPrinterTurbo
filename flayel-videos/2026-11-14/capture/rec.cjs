// Crisp screen recordings of a Playwright page at 2x: Chrome's screencast frames (with their
// real timestamps) -> a constant 30 fps H.264 mp4, plus a JSON log of clicks, keys and marks
// (in seconds from the start), so the films can draw a cursor and cut on real events.
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const FFMPEG = path.join(__dirname, '..', '..', '..', '.venv', 'Lib', 'site-packages', 'imageio_ffmpeg', 'binaries', 'ffmpeg-win-x86_64-v7.1.exe');

async function startRec(page, name, outDir) {
  const cdp = await page.context().newCDPSession(page);
  const frames = [];
  const events = [];
  let t0 = null;
  let firstWall = null;
  const wall0 = Date.now();
  cdp.on('Page.screencastFrame', async (f) => {
    const ts = f.metadata.timestamp;
    if (t0 === null) {
      t0 = ts;
      firstWall = Date.now();
    }
    frames.push({ t: ts - t0, data: Buffer.from(f.data, 'base64') });
    try {
      await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId });
    } catch {}
  });
  const vp = page.viewportSize();
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: vp.width * 2, maxHeight: vp.height * 2, everyNthFrame: 1 });
  const now = () => (Date.now() - wall0) / 1000;
  const rec = {
    name,
    mark: (label, extra = {}) => events.push({ t: now(), type: 'mark', label, ...extra }),
    /** move the mouse to an element (smoothly), log it, click it */
    click: async (target, opts = {}) => {
      const el = typeof target === 'string' ? page.locator(target).first() : target;
      await el.scrollIntoViewIfNeeded().catch(() => {});
      const b = await el.boundingBox();
      if (!b) throw new Error(`no box for ${target}`);
      const x = b.x + b.width * (opts.fx ?? 0.5);
      const y = b.y + b.height * (opts.fy ?? 0.5);
      events.push({ t: now(), type: 'move', x, y });
      await page.mouse.move(x, y, { steps: opts.steps ?? 18 });
      await page.waitForTimeout(opts.hover ?? 220);
      events.push({ t: now(), type: 'click', x, y, label: opts.label ?? String(target).slice(0, 60) });
      await page.mouse.down();
      await page.waitForTimeout(70);
      await page.mouse.up();
      return { x, y };
    },
    hover: async (target, opts = {}) => {
      const el = typeof target === 'string' ? page.locator(target).first() : target;
      const b = await el.boundingBox();
      const x = b.x + b.width * (opts.fx ?? 0.5);
      const y = b.y + b.height * (opts.fy ?? 0.5);
      events.push({ t: now(), type: 'move', x, y });
      await page.mouse.move(x, y, { steps: opts.steps ?? 18 });
    },
    type: async (text, delay = 45) => {
      events.push({ t: now(), type: 'type', text });
      await page.keyboard.type(text, { delay });
    },
    stop: async () => {
      await page.waitForTimeout(300);
      await cdp.send('Page.stopScreencast').catch(() => {});
      await new Promise((r) => setTimeout(r, 400));
      // events were timed from the call; the video starts at the first frame
      const shift = firstWall ? (firstWall - wall0) / 1000 : 0;
      return writeVideo(name, frames, events.map((e) => ({ ...e, t: Math.max(0, +(e.t - shift).toFixed(3)) })), outDir, now() - shift);
    }
  };
  return rec;
}

function writeVideo(name, frames, events, outDir, totalWall) {
  const tmp = path.join(outDir, `_${name}`);
  fs.rmSync(tmp, { recursive: true, force: true });
  fs.mkdirSync(tmp, { recursive: true });
  const lines = [];
  frames.forEach((f, i) => {
    const file = path.join(tmp, `${String(i).padStart(5, '0')}.jpg`);
    fs.writeFileSync(file, f.data);
    const next = i + 1 < frames.length ? frames[i + 1].t : Math.max(f.t + 0.5, totalWall);
    lines.push(`file '${file.replace(/\\/g, '/')}'`, `duration ${Math.max(0.001, next - f.t).toFixed(4)}`);
  });
  if (frames.length) lines.push(`file '${path.join(tmp, `${String(frames.length - 1).padStart(5, '0')}.jpg`).replace(/\\/g, '/')}'`);
  const list = path.join(tmp, 'list.txt');
  fs.writeFileSync(list, lines.join('\n'));
  const out = path.join(outDir, `${name}.mp4`);
  execFileSync(FFMPEG, ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list, '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-movflags', '+faststart', out]);
  // the first screencast frame arrives a little after recording starts: shift events onto the video clock
  const meta = { name, frames: frames.length, seconds: frames.length ? frames[frames.length - 1].t : 0, size: null, events };
  fs.writeFileSync(path.join(outDir, `${name}.json`), JSON.stringify(meta, null, 1));
  // keep the last frame as a still (handy for posters and end states)
  if (frames.length) fs.writeFileSync(path.join(outDir, `${name}-end.jpg`), frames[frames.length - 1].data);
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(`rec ${name}: ${frames.length} frames, ${meta.seconds.toFixed(1)}s -> ${out}`);
  return out;
}

module.exports = { startRec };
