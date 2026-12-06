// A stand-in for flayel-api, serving the demo account (demo.json) so the real flayel-web
// renders its signed-in screens locally. Nothing here touches Flayel's database.
//   node mock-api.cjs            (port 8787; flayel-web's FLAYEL_API_URL points here)
// Unknown GETs answer 404 (the app shows its empty state); writes echo back 200.
const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = Number(process.env.PORT || 8787);
// re-read on every request, so a regenerated demo.json is live without a restart
let D = null;
const load = () => (D = JSON.parse(fs.readFileSync(path.join(__dirname, 'demo.json'), 'utf8')));
const PERSONALITIES = (() => {
  try {
    return JSON.parse(fs.readFileSync(path.join(__dirname, 'personalities.json'), 'utf8'));
  } catch {
    return [];
  }
})();
const seen = new Set();
const b64 = (o) => Buffer.from(JSON.stringify(o)).toString('base64url');
const birdSession = () => {
  const exp = Math.floor(Date.now() / 1000) + 86400 * 7;
  return { access_token: `${b64({ alg: 'HS256', typ: 'JWT' })}.${b64({ sub: 'demo-bird', exp })}.demo`, refresh_token: 'demo-bird-refresh', expires_in: 86400 * 7, expires_at: exp, token_type: 'bearer', user: { id: D.me.id, email: D.me.email } };
};

const routes = [
  ['GET', /^\/v1\/me$/, () => D.me],
  ['GET', /^\/v1\/dashboard$/, () => D.dashboard],
  ['GET', /^\/v1\/projects$/, () => ({ projects: D.projects })],
  // the bird's handshake: every project's context, pre-rendered (before /projects/:id, which would swallow it)
  ['GET', /^\/v1\/projects\/context-bundle$/, () => ({
    bundles: Object.values(D.workspaces).map((w) => ({ project_id: w.project.id, project_name: w.project.name, signed_url: w.context.signed_url, context_formats: w.context.formats }))
  })],
  ['GET', /^\/v1\/projects\/([^/]+)\/workspace$/, (m) => D.workspaces[m[1]] ?? null],
  ['GET', /^\/v1\/projects\/([^/]+)$/, (m) => D.projects.find((p) => p.id === m[1]) ?? null],
  ['GET', /^\/v1\/todos$/, (_m, q) => ({ todos: D.todos.filter((t) => (!q.get('project_id') || t.project_id === q.get('project_id')) && (q.get('open_only') !== 'true' || t.status !== 'done')) })],
  // no plan until "Plan my week" asks for one
  ['GET', /^\/v1\/todos\/plan$/, () => (process.env.PLANNED ? D.weekPlan : null)],
  ['POST', /^\/v1\/todos\/plan$/, () => ({ ...D.weekPlan, ai: true })],
  ['GET', /^\/v1\/notifications$/, () => ({ notifications: D.notifications, unread: D.notifications.filter((n) => !n.is_read).length })],
  ['GET', /^\/v1\/onboarding\/drafts$/, () => []],
  ['GET', /^\/v1\/public\/personalities$/, () => PERSONALITIES],
  ['GET', /^\/v1\/public\/config$/, () => ({ competition_mode: true })],
  // the bird's own session (its own token pair, so it never spends the web session's refresh token)
  ['POST', /^\/v1\/ext\/session$/, () => birdSession()],
  ['POST', /^\/v1\/ext\/refresh-token$/, () => birdSession()],
  // the bird (extension): page insight, save for later, captures, session logging
  ['POST', /^\/v1\/ext\/insight$/, () => D.birdInsight],
  ['POST', /^\/v1\/ext\/resources$/, () => ({ ok: true, count: 4, project_name: 'Beam' })],
  ['POST', /^\/v1\/ext\/captures$/, (_m, _q, body) => ({ id: `c${Date.now()}`, kind: body?.kind ?? 'thought', body: body?.body ?? '', source: 'bird' })],
  ['POST', /^\/v1\/sessions\/auto-log$/, () => ({ ok: true, session_id: `s${Date.now()}`, project_name: 'Beam' })],
  ['GET', /^\/v1\/usage$/, () => D.me.entitlements.usage],
  ['POST', /^\/v1\/projects\/([^/]+)\/insights\/crown$/, () => ({ kind: 'crown', data: D.crown, ai: true, cached: false })],
  ['POST', /^\/v1\/projects\/([^/]+)\/insights\/welcome$/, () => ({ kind: 'welcome', data: D.welcome, ai: true, cached: false })],
  ['POST', /^\/v1\/projects\/([^/]+)\/captures$/, (m, _q, body) => ({ id: `c${Date.now()}`, project_id: m[1], kind: body?.kind ?? 'thought', body: body?.body ?? '', source: 'web', folded_into: null, folded_at: null, created_at: new Date().toISOString() })],
  ['POST', /^\/v1\/projects\/([^/]+)\/context\/copy$/, () => ({ ok: true })],
  // ticking and adding todos answer with the whole todo, as flayel-api does
  ['PATCH', /^\/v1\/todos\/([^/]+)$/, (m, _q, body) => {
    const t = D.todos.find((x) => x.id === m[1]) ?? { id: m[1] };
    return { ...t, ...body, completed_at: body?.status === 'done' ? new Date().toISOString() : t.completed_at ?? null };
  }],
  ['POST', /^\/v1\/todos$/, (_m, _q, body) => ({
    id: `t${Date.now()}`, user_id: D.me.id, project_id: body?.project_id ?? null, title: body?.title ?? '', description: null, priority: body?.priority ?? 'medium',
    status: 'todo', due_date: null, estimated_hours: null, ai_optimized: false, week_plan_day: body?.week_plan_day ?? null, position: 0, created_at: new Date().toISOString(), completed_at: null
  })],
  // folding a capture writes it into the bucket member, and the capture closes
  ['POST', /^\/v1\/projects\/([^/]+)\/captures\/([^/]+)\/fold$/, (m, _q, body) => {
    const ws = D.workspaces[m[1]];
    const cap = { ...(ws?.captures.find((c) => c.id === m[2]) ?? { id: m[2], project_id: m[1], kind: 'thought', body: body?.text ?? '', source: 'web', created_at: new Date().toISOString() }), folded_into: body?.bucket, folded_at: new Date().toISOString() };
    const bucket = body?.bucket ?? 'decisions';
    const before = ws?.memories?.[bucket] ?? '';
    const line = `${body?.member || 'Note'}: ${body?.text || cap.body}`;
    const row = { id: `mem-${bucket}`, project_id: m[1], memory_type: bucket, content: before ? `${before}\n${line}` : line, version: 9, updated_at: new Date().toISOString() };
    return { capture: cap, changed: [row], ship_score: null };
  }],
  ['POST', /^\/v1\/projects\/([^/]+)\/milestones$/, (m, _q, body) => ({
    id: `m${Date.now()}`, project_id: m[1], title: body?.title ?? 'Milestone', milestone_type: body?.milestone_type ?? 'feature', value_achieved: body?.value_achieved ?? null,
    days_to_achieve: body?.days_to_achieve ?? null, stack_used: [], is_public: false, public_slug: null, note: body?.note ?? null, generated_linkedin_post: null, generated_tweet_thread: null,
    celebration_style: body?.celebration_style ?? 'confetti', celebration_template_id: null, attachment_kind: null, attachment_url: null, created_at: new Date().toISOString()
  })]
];

http
  .createServer((req, res) => {
    const url = new URL(req.url, `http://localhost:${PORT}`);
    let raw = '';
    req.on('data', (c) => (raw += c));
    req.on('end', () => {
      load();
      let body = null;
      try {
        body = raw ? JSON.parse(raw) : null;
      } catch {
        body = null;
      }
      const hit = routes.find(([m, re]) => m === req.method && re.test(url.pathname));
      let status = 200;
      let out;
      if (hit) {
        out = hit[2](url.pathname.match(hit[1]), url.searchParams, body);
        if (out === null) {
          status = 404;
          out = { code: 'NOT_FOUND', message: 'Not found' };
        }
      } else if (req.method === 'GET') {
        status = 404;
        out = { code: 'NOT_FOUND', message: 'Not in the demo' };
      } else {
        out = body && typeof body === 'object' ? { ok: true, ...body } : { ok: true };
      }
      const key = `${req.method} ${url.pathname} ${status}`;
      if (!seen.has(key)) {
        seen.add(key);
        console.log(key);
      }
      res.writeHead(status, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify(out));
    });
  })
  .listen(PORT, '127.0.0.1', () => console.log(`mock flayel-api on http://127.0.0.1:${PORT}`));
