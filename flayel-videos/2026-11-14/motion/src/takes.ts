/* Every recorded take: its length and its logged moves, clicks and marks (capture/record.cjs). */
import t0 from '../public/rec/app-bell.json';
import t1 from '../public/rec/app-brain.json';
import t2 from '../public/rec/app-captures.json';
import t3 from '../public/rec/app-crown.json';
import t4 from '../public/rec/app-dash.json';
import t5 from '../public/rec/app-milestones.json';
import t6 from '../public/rec/app-overview.json';
import t7 from '../public/rec/app-progress.json';
import t8 from '../public/rec/app-saved.json';
import t9 from '../public/rec/app-tasks.json';
import t10 from '../public/rec/app-week.json';
import t11 from '../public/rec/bird-inject.json';
import t12 from '../public/rec/bird-insight.json';
import t13 from '../public/rec/live-cards.json';
import t14 from '../public/rec/live-formats.json';
import t15 from '../public/rec/live-landing.json';
import t16 from '../public/rec/live-steps.json';
import t17 from '../public/rec/live-voice.json';

type Take = { name: string; seconds: number; events: { t: number; type: string; x?: number; y?: number; label?: string; text?: string }[] };
export const TAKES: Record<string, Take> = {
  'app-bell': t0 as Take,
  'app-brain': t1 as Take,
  'app-captures': t2 as Take,
  'app-crown': t3 as Take,
  'app-dash': t4 as Take,
  'app-milestones': t5 as Take,
  'app-overview': t6 as Take,
  'app-progress': t7 as Take,
  'app-saved': t8 as Take,
  'app-tasks': t9 as Take,
  'app-week': t10 as Take,
  'bird-inject': t11 as Take,
  'bird-insight': t12 as Take,
  'live-cards': t13 as Take,
  'live-formats': t14 as Take,
  'live-landing': t15 as Take,
  'live-steps': t16 as Take,
  'live-voice': t17 as Take,
};

/** When a mark (or a click with that label) happens in a take, in take seconds. */
export const markAt = (take: string, label: string) => TAKES[take].events.find((e) => e.label === label)?.t ?? 0;
