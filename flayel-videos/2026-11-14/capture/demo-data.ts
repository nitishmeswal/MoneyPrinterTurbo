/**
 * Demo account for recording Flayel's signed-in screens: one realistic indie project
 * ("Beam — invoices that chase themselves") plus two others on the dashboard.
 * Context blocks and Ship Scores come from Flayel's own code (lib/context-generator,
 * lib/ship-score), so what the films show is exactly what the app would compute.
 *
 *   vite-node --root <flayel-web> --config <flayel-web>/vitest.config.ts demo-data.ts <out.json>
 */
import { writeFileSync } from 'node:fs';

import { generateContextBlock, type ContextFormat } from '@/lib/context-generator';
import { computeShipScore } from '@/lib/ship-score';
import type { MemoryType } from '@/lib/types';

const now = Date.now();
const ago = (h: number) => new Date(now - h * 3600_000).toISOString();
const ahead = (d: number) => new Date(now + d * 86400_000).toISOString().slice(0, 10);
const USER = '7a1c2f30-0000-4000-8000-00000000a1a1';
const BEAM = '0b3e6f10-1111-4111-8111-0000000000b1';
const NORTH = '0b3e6f10-2222-4222-8222-0000000000b2';
const TRIBE = '0b3e6f10-3333-4333-8333-0000000000b3';

const lines = (o: Record<string, string>) => Object.entries(o).map(([k, v]) => `${k}: ${v}`).join('\n');

const BEAM_MEM: Record<MemoryType, string> = {
  vision: lines({
    'One-liner': 'Invoices that chase themselves.',
    For: 'Freelancers and 2–10 person agencies who hate chasing late payments.',
    Problem: '1 in 3 invoices is paid late, and asking again feels awkward.',
    Insight: 'People pay faster when the reminder sounds like a person, not a system.',
    'Not doing': 'Accounting, payroll or tax filing.'
  }),
  architecture: lines({
    Stack: 'Next.js 14, Supabase, Stripe, Resend, Claude',
    'Data & auth': 'Supabase Postgres with RLS, magic-link sign-in',
    'AI rules': 'Claude writes reminders in the sender’s tone. Never threatens, never invents amounts.',
    Hosting: 'Vercel + Supabase (Mumbai)',
    'Key services': 'Stripe Payment Links, Resend, Inngest schedules'
  }),
  progress: lines({
    'Works today': 'Stripe invoice import, reminder drafts, payment links in every email',
    'In progress': 'Tone matching from 3 sent emails',
    Next: 'Auto-schedule the 3-step chase (day 1, 4, 9)',
    'Broken or mocked': 'WhatsApp reminders are mocked'
  }),
  decisions: lines({
    Decided: 'Email first. WhatsApp after 100 paying users.',
    Because: '80% of beta clients pay from the email link.',
    'Ruled out': 'Building our own payment rails',
    'Open loops': 'Price per seat or per invoice?'
  }),
  user_feedback: lines({
    Quotes: '“Got paid in 2 days and I never wrote the email.” — Riya, designer',
    Complaints: 'A reminder went out on a Sunday',
    Delights: 'The tone sounds like me',
    Requests: 'Slack alert when an invoice is paid'
  }),
  monetization: lines({
    Pricing: '₹799/month solo · ₹2,499 agency',
    'Revenue now': '₹18,400 MRR · 23 paying',
    Target: '₹1L MRR by March',
    Costs: '₹6,200/month (Supabase, Vercel, Claude)',
    Channel: 'Indie Hackers and freelancer communities on X'
  })
};

const beamProject = {
  id: BEAM,
  user_id: USER,
  name: 'Beam',
  description: 'Invoices that chase themselves.',
  status: 'active' as const,
  visibility: 'private' as const,
  stage: 'beta' as const,
  category: 'SaaS',
  stack_tags: ['Next.js', 'Supabase', 'Stripe', 'Claude'],
  ship_score: 0,
  rating: 5,
  revenue_mrr: 18400,
  user_count: 23,
  target_milestone: '100 paying agencies',
  target_date: ahead(60),
  is_draft: false,
  context_copies_count: 47,
  competitors: [{ name: 'Chaser' }, { name: 'Upflow' }],
  buckets: ['vision', 'architecture', 'progress', 'decisions', 'user_feedback', 'monetization'] as MemoryType[],
  personality: 'indie',
  created_at: ago(24 * 52),
  updated_at: ago(2)
};

const sessions = [
  {
    id: 's1', project_id: BEAM, ai_tool_used: 'Claude', source: 'extension_auto' as const, created_at: ago(2), hours_spent: 2.5, progress_delta: 8,
    summary: 'Built tone matching: Claude reads 3 sent emails and writes reminders in the same voice.',
    decisions_made: ['Store tone as a short style card, not raw emails'], blockers: ['Inngest free plan limits cron jobs'],
    next_action: 'Auto-schedule the 3-step chase (day 1, 4, 9)'
  },
  {
    id: 's2', project_id: BEAM, ai_tool_used: 'Cursor', source: 'extension_auto' as const, created_at: ago(26), hours_spent: 1.5, progress_delta: 5,
    summary: 'Stripe webhook now marks invoices paid and stops the chase.', decisions_made: ['Stop every reminder the second Stripe says paid'], blockers: [],
    next_action: 'Tone matching from sent emails'
  },
  {
    id: 's3', project_id: BEAM, ai_tool_used: 'ChatGPT', source: 'manual' as const, created_at: ago(74), hours_spent: 1, progress_delta: 3,
    summary: 'Drafted the pricing page and compared per-seat vs per-invoice.', decisions_made: [], blockers: ['Unsure how agencies want to be billed'],
    next_action: 'Ask 3 agencies how they want to pay'
  },
  {
    id: 's4', project_id: BEAM, ai_tool_used: 'Claude', source: 'extension_auto' as const, created_at: ago(122), hours_spent: 2, progress_delta: 6,
    summary: 'Reminder preview with the payment link inside.', decisions_made: ['One payment link per invoice, never per client'], blockers: [],
    next_action: 'Stripe webhook for paid invoices'
  }
];

// older sessions (the log a builder accumulates in seven weeks)
const OLDER: [string, string, number][] = [
  ['Claude', 'Resend domain verified, first reminder email sent to a real client.', 170],
  ['Cursor', 'Stripe invoice import with pagination and currency handling.', 240],
  ['Claude', 'Magic-link sign-in and the invoices table with RLS.', 330],
  ['ChatGPT', 'Landing page copy: “Invoices that chase themselves.”', 420],
  ['Claude', 'Schema for invoices, clients and reminders.', 510],
  ['Gemini', 'Researched how freelancers chase payments today (12 interviews summarised).', 600]
];
for (const [i, [tool, summary, h]] of OLDER.entries())
  sessions.push({ id: `s${5 + i}`, project_id: BEAM, ai_tool_used: tool, source: 'extension_auto' as const, created_at: ago(h), hours_spent: 1.5, progress_delta: 4, summary, decisions_made: [], blockers: [], next_action: null as unknown as string });

const progressLog = [
  ['extension', 'Tone matching v1 shipped: reminders now sound like the sender.', 2],
  ['ai-session', 'Paid invoices stop the chase automatically (Stripe webhook).', 26],
  ['manual', 'Crossed ₹18k MRR — 23 paying.', 50],
  ['extension', 'Payment link inside every reminder.', 122],
  ['manual', 'First agency signed up (4 seats).', 200],
  ['ai-session', 'Reminder drafts written by Claude, approved in one click.', 300]
].map(([mode, text, h], i) => ({ id: `p${i}`, mode, text, createdAt: ago(h as number) }));

const T = (id: string, title: string, priority: 'urgent' | 'high' | 'medium' | 'low', status: 'todo' | 'in_progress' | 'done', h: number, day: string | null = null, project_id: string | null = BEAM) => ({
  id, user_id: USER, project_id, title, description: null, priority, status, due_date: null, estimated_hours: 2, ai_optimized: day !== null,
  // every todo starts unplaced, so "Plan my week" visibly lays them out (the mock answers POST /todos/plan)
  week_plan_day: null, position: 0, created_at: ago(h), completed_at: status === 'done' ? ago(h - 1) : null
});
const todos = [
  T('t1', 'Ship the 3-step auto-schedule', 'high', 'in_progress', 30, 'monday'),
  T('t2', 'Skip weekends: reminders only on business days', 'urgent', 'todo', 20, 'monday'),
  T('t3', 'Add an agency plan to the pricing page', 'medium', 'todo', 50, 'wednesday'),
  T('t4', 'Interview 3 agencies about the sender name', 'medium', 'todo', 52, 'thursday'),
  T('t5', 'Slack alert when an invoice is paid', 'low', 'todo', 60, 'friday'),
  T('t6', 'Stripe webhook marks invoices paid', 'high', 'done', 27),
  T('t7', 'Tone matching v1', 'high', 'done', 3),
  T('t8', 'Payment link inside every reminder', 'medium', 'done', 125)
];

const milestones = [
  { id: 'm1', project_id: BEAM, title: 'First paying user', milestone_type: 'first_revenue', value_achieved: '₹799', days_to_achieve: 12, stack_used: ['Stripe'], is_public: true, public_slug: 'beam-first-paying-user', note: 'Riya paid on day 12.', generated_linkedin_post: null, generated_tweet_thread: null, celebration_style: 'confetti', celebration_template_id: null, attachment_kind: null, attachment_url: null, created_at: ago(24 * 40) },
  { id: 'm2', project_id: BEAM, title: '₹10k MRR', milestone_type: 'mrr', value_achieved: '₹10,000', days_to_achieve: 41, stack_used: ['Stripe', 'Resend'], is_public: true, public_slug: 'beam-10k-mrr', note: null, generated_linkedin_post: null, generated_tweet_thread: null, celebration_style: 'glow', celebration_template_id: null, attachment_kind: null, attachment_url: null, created_at: ago(24 * 11) }
];

const done = todos.filter((t) => t.status === 'done').length;
const score = computeShipScore({
  filledMemorySlots: 6, sessionsCount: sessions.length, daysSinceLastSession: 0, todosTotal: todos.length, todosDone: done,
  milestonesHit: milestones.length, progressUpdates: progressLog.length, stage: 'beta', revenueMrr: 18400, userCount: 23, memorySlotsTotal: 6
});
beamProject.ship_score = score.score;

const formats = Object.fromEntries(
  (['universal', 'claude', 'gpt', 'cursor', 'gemini'] as ContextFormat[]).map((f) => [f, generateContextBlock(beamProject, BEAM_MEM, sessions[0], f, undefined, score.score)])
);

const captures = [
  { id: 'c1', project_id: BEAM, kind: 'paper_ship', body: 'A Monday “who still owes you” digest email', source: 'bird', folded_into: null, folded_at: null, created_at: ago(1) },
  { id: 'c2', project_id: BEAM, kind: 'thought', body: 'Agencies want reminders to come from the account manager, not from Beam', source: 'web', folded_into: null, folded_at: null, created_at: ago(3) },
  { id: 'c3', project_id: BEAM, kind: 'paper_ship', body: 'Slack alert the moment an invoice is paid', source: 'web', folded_into: null, folded_at: null, created_at: ago(30) },
  { id: 'c4', project_id: BEAM, kind: 'thought', body: 'Late payers answer best on day 4. Move the second nudge.', source: 'bird', folded_into: 'user_feedback', folded_at: ago(20), created_at: ago(28) }
];

const crown = {
  id: 'cr1', created_at: ago(1),
  headline: 'Beam is one automation away from selling itself.',
  remarks: [
    'Tone matching is your moat. Put it above the fold, not in the FAQ.',
    '23 paying users came from email alone. The WhatsApp detour can wait.',
    'Your “Next” and your open loop are the same problem: agencies.'
  ],
  enhancements: [{ bucket: 'vision', member: 'Insight', suggestion: 'People pay faster when the reminder sounds like them and comes from their own name.' }],
  missed_potential: ['Agencies pay 3× more and you have 4 in beta, but there is no agency plan to buy.'],
  todos: [
    { title: 'Ship the 3-step auto-schedule', why: 'It is the Next in Progress and it unlocks the agency plan.', priority: 'high' },
    { title: 'Send reminders from the account manager’s name', why: 'Your newest thought, and it matches the Delights quote.', priority: 'medium' },
    { title: 'Add an agency plan at ₹2,499', why: 'Missed potential: agencies are already asking.', priority: 'medium' }
  ],
  ship_better: ['Ship the chase schedule to 5 users behind a flag first.', 'Log a session after every Claude chat: 4 this week is your best run.'],
  paper_ships: ['Monday “who owes you” digest → reuse the reminder query and send it with Resend on a weekly cron.']
};

const health = [0, 7, 14, 21].map((d, i) => ({
  id: `h${i}`, project_id: BEAM, velocity_score: 82 - i * 6, revenue_fit_score: 74 - i * 3, user_signal_score: 70 - i * 4, focus_score: 77 - i * 2, founder_energy_score: 80 - i * 3, market_timing_score: 68,
  overall_score: 76 - i * 4, will_hit_milestone: i < 2 ? 'yes' : 'at_risk', top_bottleneck: 'No agency plan yet', top_actions: ['Ship the auto-schedule', 'Add an agency plan'], red_flag: null,
  week_date: ago(24 * d).slice(0, 10), created_at: ago(24 * d)
}));

const memoryRows = (Object.keys(BEAM_MEM) as MemoryType[]).map((t, i) => ({ id: `mem-${t}`, project_id: BEAM, memory_type: t, content: BEAM_MEM[t], version: 3 + i, updated_at: ago([30, 50, 2, 26, 20, 74][i]) }));

const workspace = {
  project: beamProject,
  memories: BEAM_MEM,
  memory_rows: memoryRows,
  filled_slots: 6,
  ship_score: score,
  sessions,
  health_history: health,
  todos,
  milestones,
  files: [],
  storage: { used_bytes: 4_200_000, limit_bytes: 1_073_741_824 },
  state: {
    progress: progressLog,
    'saved-resources': [
      { id: 'r1', url: 'https://docs.stripe.com/billing/revenue-recovery/smart-retries', title: 'Stripe Billing: Smart Retries', excerpt: 'Stripe retries failed payments at the times they are most likely to succeed.', why: 'Your chase schedule (day 1, 4, 9) can follow the same idea. Retry the reminder when clients actually pay, not on a fixed clock.', source: 'bird', savedAt: ago(4) },
      { id: 'r2', url: 'https://www.indiehackers.com/post/late-invoices', title: 'How I stopped chasing late invoices (Indie Hackers)', excerpt: 'A freelancer on 40 clients and the three emails that get paid.', why: 'Three agencies here want reminders from their own name. That is your newest thought, so fold it into Decisions.', source: 'bird', savedAt: ago(28) },
      { id: 'r3', url: 'https://resend.com/docs/dashboard/emails/schedule-email', title: 'Resend: scheduling emails', excerpt: 'Send emails at a set time with scheduled_at.', why: 'This removes the Inngest cron limit you logged as a blocker in your last session.', source: 'bird', savedAt: ago(50) }
    ]
  },
  tickets: [],
  captures,
  insights: {
    crown,
    stage: { stage_label: 'Beta → Launch', confidence: 0.82, gaps_for_next_stage: ['Agency plan', 'Self-serve onboarding'], stage_specific_action: 'Open the agency plan to the 4 beta agencies', stage_description: 'Real users pay. Now make it sell without you.' },
    gaps: null,
    investor: null,
    competitors: [{ competitor_name: 'Chaser', summary: 'Built for finance teams, not freelancers. No tone matching.', risk_level: 'low' }],
    affiliates: []
  },
  context: { default_format: 'claude', formats, signed_url: 'https://flayel.com/api/v1/context/0b3e6f10?exp=1797000000&sig=9f2c…' },
  cold_start: { days_since_last_session: 0, threshold_days: 7, is_cold: false },
  vault: { version: 1, data: { source: 'voice', project: { name: 'Beam', stage: 'beta', category: 'SaaS' }, personality: { id: 'indie', name: 'The Launcher' }, spoke: true }, created_at: ago(24 * 52), updated_at: ago(2) }
};

const summary = (p: typeof beamProject, extra: Record<string, unknown>) => ({ ...p, highlights: [], memory_filled: p.buckets, tagline: p.description, open_todos: 0, last_session_at: null, last_session_summary: null, last_next_action: null, days_since_last_session: null, ...extra });
const north = { ...beamProject, id: NORTH, name: 'Northstar', description: 'A founder OS for weekly reviews.', stage: 'building' as const, category: 'Dev tool', stack_tags: ['SvelteKit', 'Postgres', 'OpenAI'], ship_score: 64, revenue_mrr: 0, user_count: 140, target_milestone: 'Public beta', personality: 'tinkerer', rating: 4, buckets: ['vision', 'architecture', 'progress', 'decisions'] as MemoryType[], created_at: ago(24 * 30), updated_at: ago(30) };
const tribe = { ...beamProject, id: TRIBE, name: 'Indie Tribe Hub', description: 'A home for indie makers in India.', stage: 'idea' as const, category: 'Consumer', stack_tags: ['Next.js', 'Firebase'], ship_score: 42, revenue_mrr: 0, user_count: 0, target_milestone: '50 waitlist signups', personality: 'tinkerer', rating: 3, buckets: ['vision', 'progress'] as MemoryType[], created_at: ago(24 * 20), updated_at: ago(24 * 9) };

const dashProjects = [
  summary(beamProject, { open_todos: 5, last_session_at: ago(2), last_session_summary: sessions[0].summary, last_next_action: sessions[0].next_action, days_since_last_session: 0, highlights: [{ label: 'Next', text: 'Auto-schedule the 3-step chase' }, { label: 'MRR', text: '₹18,400' }] }),
  summary(north, { open_todos: 3, last_session_at: ago(30), last_session_summary: 'Weekly review template with three prompts.', last_next_action: 'Invite 20 testers', days_since_last_session: 1, memory_filled: ['vision', 'architecture', 'progress'] }),
  summary(tribe, { open_todos: 2, last_session_at: ago(24 * 9), last_session_summary: 'Landing page copy, v1.', last_next_action: 'Post the waitlist on X', days_since_last_session: 9, memory_filled: ['vision'] })
];

const allTodos = [...todos, T('n1', 'Invite 20 testers to Northstar', 'high', 'todo', 40, 'tuesday', NORTH), T('n2', 'Post the Indie Tribe waitlist on X', 'medium', 'todo', 200, null, TRIBE)];

const me = {
  id: USER, full_name: 'Aarav Mehta', email: 'aarav@beam.app', tier: 'max', is_admin: false, onboarded: true, working_hours_week: 30, city: 'Bengaluru', cold_start_threshold_days: 7,
  context_format_overrides: null, return_date: null, last_active_at: ago(2), tour_preferences: { 'tour:workspace-v3:done': true, 'tour:dashboard:done': true }, notification_prefs: {}, context_format: 'claude',
  subscription_status: 'active', created_at: ago(24 * 60), away_days: null,
  entitlements: {
    tier: 'max', is_admin: false, competition_mode: true, features: new Proxy({}, { get: () => true }) as Record<string, boolean>,
    limits: { projects: 50, storage_mb: 1024, context_copies_month: 10000, buckets: 6, personalities: ['indie', 'tinkerer', 'bootstrapper', 'venture', 'craftsperson', 'operator'] },
    usage: { window_5h: { used: 14, limit: 120, resets_at: new Date(now + 2.5 * 3600_000 + 30_000).toISOString() }, week: { used: 210, limit: 1200, resets_at: new Date(now + 4 * 86400_000).toISOString() }, costs: { memory: 1, capture: 0.5, ai_light: 2, ai_heavy: 6, crown: 8 }, credits: 0, bird_multiplier: 2 }
  }
};
// a Proxy does not survive JSON: list the features explicitly
(me.entitlements as { features: Record<string, boolean> }).features = Object.fromEntries(
  // flayel-api app/domain/tier_gates.py GatedFeature (all on: competition mode puts everyone on Max)
  ['pipeline_health', 'todo_optimize', 'cold_start', 'stage_detect', 'gap_analyze', 'investor_readiness', 'social_post', 'progress_analyzer', 'competitor_check', 'affiliate_recs', 'weekly_digest', 'consultant', 'file_upload', 'share_milestone', 'prompt_compiler', 'copilot', 'crown'].map((k) => [k, true])
);

const notifications = [
  { id: 'n1', kind: 'bird_capture', title: 'The bird caught a paper ship for Beam', body: 'A Monday “who still owes you” digest email', link: `/dashboard/projects/${BEAM}?section=captures`, is_read: false, created_at: ago(1) },
  { id: 'n2', kind: 'bird_saved', title: 'Saved for later in Beam', body: 'Stripe Billing: smart retries', link: `/dashboard/projects/${BEAM}?section=saved`, is_read: false, created_at: ago(4) },
  { id: 'n3', kind: 'milestone', title: 'Beam crossed Ship Score 65', body: 'Good momentum. Keep the streak.', link: `/dashboard/projects/${BEAM}`, is_read: true, created_at: ago(30) }
];

const weekPlan = {
  week_start: new Date(now - ((new Date().getDay() + 6) % 7) * 86400_000).toISOString().slice(0, 10),
  focus_theme: 'Ship the chase',
  reasoning: 'Auto-scheduling is the Next in Progress and it unlocks the agency plan.',
  daily_plan: { mon: ['t2', 't1'], tue: ['n1'], wed: ['t3'], thu: ['t4'], fri: ['t5', 'n2'], sat: [] },
  unscheduled: []
};

const welcome = { headline: 'Welcome back, Aarav. Beam moved while you were away.', recap: 'Last time you shipped tone matching in Claude. Next up: auto-schedule the 3-step chase.', next_action: 'Auto-schedule the 3-step chase (day 1, 4, 9)' };

// what the bird says about the Stripe Smart Retries page, read against Beam's brain
const birdInsight = {
  summary: 'Stripe retries failed payments at the moments a card is most likely to succeed, instead of on a fixed clock.',
  relevance: 'Beam chases invoices on a fixed day 1, 4, 9 schedule. Your own data says late payers answer best on day 4: the same idea, for people instead of cards.',
  ideas: [
    'Time each nudge from when this client paid last time, not from the due date.',
    'Stop the chase the moment Stripe marks the invoice paid (you already do: say it on the landing page).',
    'Fold “smart timing” into Decisions as the reason for the 3-step schedule.'
  ],
  ai: true
};

const out = {
  birdInsight,
  me,
  dashboard: { projects: dashProjects, todos_open: allTodos.filter((t) => t.status !== 'done').length, todos_top: allTodos.filter((t) => t.status !== 'done').slice(0, 5), notifications_unread: 2, cold_start: [dashProjects[2]] },
  projects: [beamProject, north, tribe],
  workspaces: { [BEAM]: workspace },
  todos: allTodos,
  weekPlan,
  notifications,
  crown,
  welcome,
  ids: { BEAM, NORTH, TRIBE }
};

writeFileSync(process.argv[2], JSON.stringify(out, null, 1));
console.log(`demo data -> ${process.argv[2]}  (Beam ship score ${score.score})`);
