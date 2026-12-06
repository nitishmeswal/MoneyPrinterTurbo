// Record the real Flayel product for the films (2x frames, 30 fps mp4 + event log per take).
//   node record.cjs                 # every take
//   node record.cjs live-voice app-crown
// Live takes run on https://flayel.com as a signed-out visitor; draft saves are intercepted so a
// recording never writes to Flayel's database. App takes run the latest flayel-web locally
// (http://localhost:3000, production build) against mock-api.cjs (the demo account in demo.json).
const path = require('path');
const fs = require('fs');
const { chromium } = require('C:/Users/nitis/Desktop/recaphub_3.0/node_modules/playwright');
const { startRec } = require('./rec.cjs');

const OUT = path.join(__dirname, '..', 'motion', 'public', 'rec');
const SHOTS = path.join(__dirname, '..', 'motion', 'public', 'shots');
const LIVE = 'https://flayel.com';
const APP = 'http://localhost:3000';
const BEAM = '0b3e6f10-1111-4111-8111-0000000000b1';
const W = 1440;
const H = 900;

const VOICE = [
  'I am building Beam, invoices that chase themselves.',
  'It is for freelancers and small agencies who hate chasing late payments.',
  'We are in beta with twenty three paying users.',
  'The stack is Next.js, Supabase, Stripe and Claude.',
  'Next I want to auto schedule the reminders.'
];

const b64 = (o) => Buffer.from(JSON.stringify(o)).toString('base64url');
const JWT = `${b64({ alg: 'HS256', typ: 'JWT' })}.${b64({ sub: 'demo', exp: Math.floor(Date.now() / 1000) + 86400 * 30 })}.demo`;

async function liveContext(browser) {
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2, permissions: ['microphone'] });
  await ctx.route('**/api/v1/onboarding/drafts/**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: '{"ok":true}' }));
  await ctx.addInitScript({ content: `window.__FLAYEL_VOICE__ = ${JSON.stringify(VOICE)};` });
  await ctx.addInitScript({ path: path.join(__dirname, 'fake-voice.js') });
  // no scrollbars in the footage
  await ctx.addInitScript({ content: `addEventListener('DOMContentLoaded', () => { const s = document.createElement('style'); s.textContent = '::-webkit-scrollbar{display:none} html{scrollbar-width:none}'; document.head.appendChild(s); });` });
  return ctx;
}

async function appContext(browser) {
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
  await ctx.addInitScript({ content: `addEventListener('DOMContentLoaded', () => { const s = document.createElement('style'); s.textContent = '::-webkit-scrollbar{display:none} html{scrollbar-width:none}'; document.head.appendChild(s); }); try { localStorage.setItem('flayel:prefs:v1', JSON.stringify({'tour:workspace-v3:done': true})); } catch {}` });
  const page = await ctx.newPage();
  await page.goto(APP + '/privacy');
  await page.evaluate((jwt) => {
    document.cookie = `__Host-fl_at=${jwt}; Path=/; Secure; SameSite=Lax`;
    document.cookie = `__Host-fl_rt=demo; Path=/; Secure; SameSite=Lax`;
  }, JWT);
  await page.close();
  return ctx;
}

const still = (page, name) => page.screenshot({ path: path.join(SHOTS, `${name}.png`) });
const wait = (page, ms) => page.waitForTimeout(ms);
const smoothScroll = async (page, dy, ms = 900) => {
  const steps = Math.max(8, Math.round(ms / 30));
  for (let i = 0; i < steps; i++) {
    await page.mouse.wheel(0, dy / steps);
    await page.waitForTimeout(ms / steps);
  }
};

// ---------------------------------------------------------------- live (flayel.com)

const TAKES = {
  /** "Speak your project": the mic, the words, the notes filling, "Use this", the filled form. */
  'live-voice': async (browser) => {
    const ctx = await liveContext(browser);
    const page = await ctx.newPage();
    await page.goto(LIVE + '/', { waitUntil: 'networkidle' });
    await wait(page, 1200);
    await still(page, 'live-home');
    const rec = await startRec(page, 'live-voice', OUT);
    await wait(page, 900);
    await rec.click(page.getByText('Rather talk? Speak your project.'), { label: 'mic' });
    rec.mark('listening');
    await wait(page, 17500);
    await still(page, 'live-voice-listening');
    await rec.click(page.getByRole('button', { name: "I'm done" }), { label: 'done' });
    rec.mark('writing');
    await page.getByRole('button', { name: 'Use this' }).waitFor({ timeout: 30000 });
    rec.mark('got-it');
    await wait(page, 1600);
    await still(page, 'live-voice-gotit');
    await rec.click(page.getByRole('button', { name: 'Use this' }), { label: 'use' });
    rec.mark('filled');
    await wait(page, 2600);
    await still(page, 'live-voice-filled');
    await rec.stop();

    // the five steps, straight on from the voice take (same page, so the brain is Beam's)
    const r2 = await startRec(page, 'live-steps', OUT);
    await wait(page, 600);
    await r2.click(page.getByRole('button', { name: 'SaaS', exact: true }), { label: 'saas' });
    await wait(page, 500);
    await r2.click(page.getByRole('button', { name: /^Continue/ }).first(), { label: 'continue' });
    r2.mark('memory');
    await wait(page, 2200);
    await still(page, 'live-step-memory');
    await smoothScroll(page, 420, 1400);
    await wait(page, 900);
    await smoothScroll(page, -420, 700);
    await r2.click(page.getByRole('button', { name: /^Continue/ }).first(), { label: 'continue' });
    r2.mark('personality');
    await wait(page, 2200);
    await still(page, 'live-step-personality');
    await r2.click(page.getByText('The Launcher', { exact: true }).first(), { label: 'launcher' });
    await wait(page, 1200);
    await r2.click(page.getByRole('button', { name: /^Continue/ }).first(), { label: 'continue' });
    r2.mark('momentum');
    const week = page.getByText('This week', { exact: true }).first();
    await week.waitFor({ timeout: 40000 });
    await wait(page, 1800);
    await still(page, 'live-step-momentum');
    await r2.click(week, { label: 'week' });
    await wait(page, 1400);
    await r2.click(page.getByRole('button', { name: /^Continue/ }).first(), { label: 'continue' });
    r2.mark('brain');
    await wait(page, 2400);
    await still(page, 'live-step-brain');
    await smoothScroll(page, 500, 1800);
    await wait(page, 1500);
    await r2.stop();
    await ctx.close();
  },

  /** Draft cards: every idea is a card; a second idea joins the stack. */
  'live-cards': async (browser) => {
    const ctx = await liveContext(browser);
    const page = await ctx.newPage();
    await page.goto(LIVE + '/', { waitUntil: 'networkidle' });
    await wait(page, 1000);
    // the first idea is spoken (not recorded here): the stack shows once there is a spoken card
    await page.getByText('Rather talk? Speak your project.').click();
    await wait(page, 17500);
    await page.getByRole('button', { name: "I'm done" }).click();
    await page.getByRole('button', { name: 'Use this' }).click({ timeout: 30000 });
    await wait(page, 2000);
    const rec = await startRec(page, 'live-cards', OUT);
    await wait(page, 1200);
    rec.mark('card1');
    const newIdea = page.getByRole('button', { name: /New idea/ }).first();
    await newIdea.waitFor({ timeout: 15000 });
    await rec.click(newIdea, { label: 'new-idea' });
    await wait(page, 900);
    await rec.click(page.getByPlaceholder(/Beam, OneAI/), { label: 'name' });
    await rec.type('Northstar', 80);
    await rec.click(page.getByRole('button', { name: /^Building/ }).first(), { label: 'building' });
    await wait(page, 1600);
    rec.mark('card2');
    await rec.click(page.getByRole('button', { name: /New idea/ }).first(), { label: 'new-idea' });
    await wait(page, 900);
    await rec.click(page.getByPlaceholder(/Beam, OneAI/), { label: 'name' });
    await rec.type('Indie Tribe Hub', 70);
    await rec.click(page.getByRole('button', { name: /^Idea/ }).first(), { label: 'idea' });
    await wait(page, 2200);
    rec.mark('card3');
    await still(page, 'live-cards');
    await rec.stop();
    await ctx.close();
  },

  /** The landing page: hero, the screens, "Try it. Right now." and the five formats. */
  'live-landing': async (browser) => {
    const ctx = await liveContext(browser);
    const page = await ctx.newPage();
    await page.goto(LIVE + '/landing', { waitUntil: 'networkidle' });
    await wait(page, 1500);
    await still(page, 'live-landing-hero');
    const rec = await startRec(page, 'live-landing', OUT);
    await wait(page, 1500);
    await smoothScroll(page, 900, 2600);
    rec.mark('screens');
    await wait(page, 1500);
    await still(page, 'live-landing-screens');
    await smoothScroll(page, 700, 2000);
    await wait(page, 1200);
    await rec.stop();

    // "Try it. Right now." — the live context builder
    const tryIt = page.getByText('Try it. Right now.').first();
    await tryIt.scrollIntoViewIfNeeded();
    await page.evaluate(() => window.scrollBy(0, -60));
    await wait(page, 800);
    await still(page, 'live-tryit');
    const r2 = await startRec(page, 'live-formats', OUT);
    await wait(page, 800);
    const vision = page.locator('textarea').first();
    await r2.click(vision, { label: 'vision' });
    await page.keyboard.press('Control+A');
    await r2.type('Invoices that chase themselves. For freelancers who hate chasing late payments.', 28);
    await wait(page, 700);
    for (const f of ['Claude (XML)', 'ChatGPT', 'Cursor', 'Gemini', 'Universal']) {
      const b = page.getByRole('button', { name: f, exact: true }).first();
      await r2.click(b, { label: f });
      r2.mark(`format:${f}`);
      await wait(page, 1500);
      if (f === 'Claude (XML)') await still(page, 'live-format-claude');
    }
    const copy = page.getByRole('button', { name: /^Copy$/ }).first();
    if (await copy.isVisible().catch(() => false)) await r2.click(copy, { label: 'copy' });
    await wait(page, 1500);
    await r2.stop();
    await ctx.close();
  },

  /** Plain stills of the public pages. */
  'live-stills': async (browser) => {
    const ctx = await liveContext(browser);
    const page = await ctx.newPage();
    await page.goto(LIVE + '/auth', { waitUntil: 'networkidle' });
    await wait(page, 1200);
    await still(page, 'live-auth');
    await ctx.close();
  },

  // ---------------------------------------------------------------- app (local, demo account)

  'app-dash': async (browser) => {
    const ctx = await appContext(browser);
    const page = await ctx.newPage();
    await page.goto(APP + '/dashboard', { waitUntil: 'networkidle' });
    await wait(page, 1500);
    await still(page, 'app-dashboard');
    const rec = await startRec(page, 'app-dash', OUT);
    await wait(page, 800);
    await rec.hover(page.getByText('Going cold:').first());
    await wait(page, 900);
    await rec.hover(page.getByText('Invoices that chase themselves.').first());
    await wait(page, 1200);
    await rec.hover(page.getByText('A founder OS for weekly reviews.').first());
    await wait(page, 900);
    await smoothScroll(page, 420, 1500);
    await wait(page, 1200);
    await smoothScroll(page, -420, 900);
    await wait(page, 600);
    await rec.hover(page.getByText('Invoices that chase themselves.').first());
    rec.mark('beam');
    await wait(page, 1800);
    await rec.stop();
    await ctx.close();
  },

  'app-overview': async (browser) => {
    const ctx = await appContext(browser);
    const page = await ctx.newPage();
    await page.goto(`${APP}/dashboard/projects/${BEAM}#overview`, { waitUntil: 'networkidle' });
    await wait(page, 1800);
    await still(page, 'app-overview');
    const rec = await startRec(page, 'app-overview', OUT);
    await wait(page, 900);
    await rec.hover(page.getByText('Pick up here', { exact: false }).first());
    await wait(page, 900);
    await rec.click(page.getByRole('button', { name: /Copy context/ }).first(), { label: 'copy-context' });
    rec.mark('copied');
    await wait(page, 1800);
    await smoothScroll(page, 360, 1400);
    await wait(page, 1500);
    await rec.stop();
    await ctx.close();
  },

  'app-crown': async (browser) => {
    const ctx = await appContext(browser);
    const page = await ctx.newPage();
    await page.goto(`${APP}/dashboard/projects/${BEAM}#overview`, { waitUntil: 'networkidle' });
    await wait(page, 1500);
    const crown = page.getByText("Flayel's read on Beam").first();
    await crown.scrollIntoViewIfNeeded().catch(() => {});
    await page.evaluate(() => window.scrollBy(0, -90));
    await wait(page, 900);
    await still(page, 'app-crown');
    const rec = await startRec(page, 'app-crown', OUT);
    await wait(page, 700);
    const again = page.getByRole('button', { name: /Read again/ }).first();
    if (await again.isVisible().catch(() => false)) {
      await rec.click(again, { label: 'read-again' });
      rec.mark('reading');
      await wait(page, 2600);
    }
    await smoothScroll(page, 300, 1500);
    await wait(page, 800);
    const add = page.getByRole('button', { name: /Add todo/ }).first();
    if (await add.isVisible().catch(() => false)) {
      await rec.click(add, { label: 'add-todo' });
      rec.mark('added');
    }
    await wait(page, 1800);
    await rec.stop();
    await ctx.close();
  },

  'app-brain': async (browser) => {
    const ctx = await appContext(browser);
    const page = await ctx.newPage();
    await page.goto(`${APP}/dashboard/projects/${BEAM}#brain`, { waitUntil: 'networkidle' });
    await wait(page, 1800);
    await still(page, 'app-brain');
    const rec = await startRec(page, 'app-brain', OUT);
    await wait(page, 900);
    for (const b of ['Architecture', 'Progress', 'Decisions', 'User Feedback', 'Monetization', 'Vision']) {
      const tab = page.getByRole('button', { name: new RegExp(`^${b}`) }).first();
      if (await tab.isVisible().catch(() => false)) {
        await rec.click(tab, { label: b });
        rec.mark(`bucket:${b}`);
        await wait(page, 1300);
        if (b === 'Decisions') await still(page, 'app-brain-decisions');
      }
    }
    await rec.stop();
    await ctx.close();
  },

  'app-captures': async (browser) => {
    const ctx = await appContext(browser);
    const page = await ctx.newPage();
    await page.goto(`${APP}/dashboard/projects/${BEAM}#captures`, { waitUntil: 'networkidle' });
    await wait(page, 1600);
    await still(page, 'app-captures');
    const rec = await startRec(page, 'app-captures', OUT);
    await wait(page, 800);
    await rec.click(page.getByRole('button', { name: /Paper ship/ }).first(), { label: 'paper-ship' });
    await wait(page, 500);
    await rec.click(page.locator('textarea').first(), { label: 'textarea' });
    await rec.type('Let agencies send reminders from their own Gmail', 42);
    await wait(page, 500);
    await rec.click(page.getByRole('button', { name: /^Capture/ }).first(), { label: 'capture' });
    rec.mark('captured');
    await wait(page, 1800);
    const fold = page.getByRole('button', { name: /Fold into memory/ }).first();
    if (await fold.isVisible().catch(() => false)) {
      await rec.click(fold, { label: 'fold' });
      rec.mark('fold-open');
      await wait(page, 1800);
      await still(page, 'app-captures-fold');
    }
    await wait(page, 800);
    await rec.stop();
    await ctx.close();
  },

  'app-tasks': async (browser) => {
    const ctx = await appContext(browser);
    const page = await ctx.newPage();
    await page.goto(`${APP}/dashboard/projects/${BEAM}#tasks`, { waitUntil: 'networkidle' });
    await wait(page, 1600);
    await still(page, 'app-tasks');
    const rec = await startRec(page, 'app-tasks', OUT);
    await wait(page, 900);
    for (const title of ['Ship the 3-step auto-schedule', 'Skip weekends: reminders only on business days']) {
      await rec.click(page.getByRole('button', { name: `Mark "${title}" done` }), { label: `tick:${title}` });
      rec.mark(`ticked:${title}`);
      await wait(page, 1600);
    }
    const plan = page.getByRole('button', { name: /Plan my week with AI/ }).first();
    if (await plan.isVisible().catch(() => false)) {
      await rec.click(plan, { label: 'plan' });
      rec.mark('planned');
      await wait(page, 2400);
    }
    await still(page, 'app-tasks-after');
    await rec.stop();
    await ctx.close();
  },

  'app-week': async (browser) => {
    const ctx = await appContext(browser);
    const page = await ctx.newPage();
    await page.goto(`${APP}/dashboard/todos/week`, { waitUntil: 'networkidle' });
    await wait(page, 1600);
    await still(page, 'app-week-before');
    const rec = await startRec(page, 'app-week', OUT);
    await wait(page, 900);
    await rec.click(page.getByRole('button', { name: /with AI/ }).first(), { label: 'plan' });
    rec.mark('planning');
    await wait(page, 3200);
    await still(page, 'app-week-after');
    await rec.stop();
    await ctx.close();
  },

  'app-bell': async (browser) => {
    const ctx = await appContext(browser);
    const page = await ctx.newPage();
    await page.goto(`${APP}/dashboard`, { waitUntil: 'networkidle' });
    await wait(page, 1400);
    const rec = await startRec(page, 'app-bell', OUT);
    await wait(page, 700);
    await rec.click(page.locator('button:has(svg.lucide-bell)').first(), { label: 'bell' });
    rec.mark('open');
    await wait(page, 2400);
    await still(page, 'app-bell');
    await rec.stop();
    await ctx.close();
  },

  'app-saved': async (browser) => {
    const ctx = await appContext(browser);
    const page = await ctx.newPage();
    await page.goto(`${APP}/dashboard/projects/${BEAM}#saved`, { waitUntil: 'networkidle' });
    await wait(page, 1600);
    await still(page, 'app-saved');
    const rec = await startRec(page, 'app-saved', OUT);
    await wait(page, 900);
    await smoothScroll(page, 380, 2200);
    await wait(page, 1200);
    await rec.stop();
    await ctx.close();
  },

  'app-progress': async (browser) => {
    const ctx = await appContext(browser);
    const page = await ctx.newPage();
    await page.goto(`${APP}/dashboard/projects/${BEAM}#progress`, { waitUntil: 'networkidle' });
    await wait(page, 1600);
    await still(page, 'app-progress');
    const rec = await startRec(page, 'app-progress', OUT);
    await wait(page, 900);
    await smoothScroll(page, 520, 2400);
    await wait(page, 1000);
    await still(page, 'app-progress-2');
    await smoothScroll(page, 520, 2000);
    await wait(page, 1000);
    await rec.stop();
    await ctx.close();
  },

  'app-milestones': async (browser) => {
    const ctx = await appContext(browser);
    const page = await ctx.newPage();
    await page.goto(`${APP}/dashboard/projects/${BEAM}#milestones`, { waitUntil: 'networkidle' });
    await wait(page, 1600);
    await still(page, 'app-milestones');
    const rec = await startRec(page, 'app-milestones', OUT);
    await wait(page, 800);
    await rec.click(page.getByPlaceholder(/What did you ship or hit/).first(), { label: 'title' });
    await rec.type('20 paying customers', 55);
    await wait(page, 400);
    await rec.click(page.getByRole('button', { name: /Record milestone/ }).first(), { label: 'record' });
    rec.mark('recorded');
    await wait(page, 3200);
    await still(page, 'app-milestones-after');
    await rec.stop();
    await ctx.close();
  }
};

// ---------------------------------------------------------------- the bird (the real extension, latest origin/main)
// The bird lives in a closed shadow root, so it is driven with real mouse clicks at its on-screen spots.
const EXT = process.env.FLAYEL_EXT || 'C:/Users/nitis/AppData/Local/Temp/claude/1455adcb6a4993cf/006523c7-5ba3-4559-9a25-0ae13feb70a5/scratchpad/flayel-latest/web/extension';
const BIRD = { x: 1398, y: 826 };
const INSIGHT = { x: 1226, y: 862 };
const INJECT = { x: 1352, y: 862 };

async function birdContext() {
  const udd = path.join(__dirname, '_bird-profile');
  fs.rmSync(udd, { recursive: true, force: true });
  const ctx = await chromium.launchPersistentContext(udd, {
    channel: 'chromium', headless: true, viewport: { width: W, height: H }, deviceScaleFactor: 2,
    args: [`--disable-extensions-except=${EXT}`, `--load-extension=${EXT}`]
  });
  const page = ctx.pages()[0] ?? (await ctx.newPage());
  await page.goto(APP + '/privacy');
  await page.evaluate((jwt) => {
    document.cookie = `__Host-fl_at=${jwt}; Path=/; Secure; SameSite=Lax`;
    document.cookie = `__Host-fl_rt=demo; Path=/; Secure; SameSite=Lax`;
  }, JWT);
  // connect the bird, then open Beam so it becomes the bird's active project
  await page.goto(APP + '/extension/connect', { waitUntil: 'networkidle' });
  await wait(page, 3500);
  await still(page, 'bird-connect');
  await page.goto(`${APP}/dashboard/projects/${BEAM}#overview`, { waitUntil: 'networkidle' });
  await wait(page, 2500);
  return { ctx, page };
}

async function birdClick(rec, page, at, label) {
  rec.mark(`move:${label}`);
  await page.mouse.move(at.x, at.y, { steps: 18 });
  await wait(page, 250);
  await rec.click(page.locator('body'), { fx: at.x / W, fy: at.y / H, steps: 1, hover: 60, label });
}

TAKES['bird-insight'] = async () => {
  const { ctx, page } = await birdContext();
  await page.goto('https://docs.stripe.com/billing/revenue-recovery/smart-retries', { waitUntil: 'domcontentloaded' });
  await wait(page, 5500);
  await still(page, 'bird-page');
  const rec = await startRec(page, 'bird-insight', OUT);
  await wait(page, 1200);
  await page.mouse.move(900, 500, { steps: 1 });
  await birdClick(rec, page, BIRD, 'bird');
  rec.mark('panel');
  await wait(page, 1500);
  await birdClick(rec, page, INSIGHT, 'insight');
  rec.mark('insight');
  await wait(page, 5000);
  await still(page, 'bird-insight');
  await rec.stop();
  await ctx.close();
};

TAKES['bird-inject'] = async () => {
  const { ctx, page } = await birdContext();
  await page.goto('https://www.perplexity.ai/', { waitUntil: 'domcontentloaded' });
  await wait(page, 7000);
  await page.getByRole('button', { name: 'Got it' }).click({ timeout: 4000 }).catch(() => {});
  await wait(page, 600);
  await page.mouse.click(1398, 438); // close the sign-in popup
  await wait(page, 1200);
  await still(page, 'bird-ai-empty');
  const rec = await startRec(page, 'bird-inject', OUT);
  await wait(page, 1200);
  await page.mouse.move(700, 500, { steps: 1 });
  await birdClick(rec, page, BIRD, 'bird');
  rec.mark('panel');
  await wait(page, 1300);
  await birdClick(rec, page, INJECT, 'inject');
  rec.mark('injected');
  await wait(page, 3500);
  await still(page, 'bird-injected');
  await rec.stop();
  await ctx.close();
};

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  fs.mkdirSync(SHOTS, { recursive: true });
  const only = process.argv.slice(2);
  const browser = await chromium.launch({ args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'] });
  for (const [name, fn] of Object.entries(TAKES)) {
    if (only.length && !only.includes(name)) continue;
    const t0 = Date.now();
    try {
      await fn(browser);
      console.log(`ok   ${name} (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
    } catch (e) {
      console.log(`FAIL ${name}: ${String(e).split('\n')[0].slice(0, 200)}`);
      // what was on screen when it failed
      for (const c of browser.contexts()) {
        for (const p of c.pages()) {
          await p.screenshot({ path: path.join(__dirname, `_fail-${name}.png`) }).catch(() => {});
          const btns = await p.$$eval('button', (bs) => bs.filter((b) => b.offsetParent).map((b) => b.innerText.trim().replace(/\s+/g, ' ').slice(0, 40)).filter(Boolean)).catch(() => []);
          console.log('  buttons:', JSON.stringify(btns).slice(0, 700));
        }
        await c.close().catch(() => {});
      }
    }
  }
  await browser.close();
})();
