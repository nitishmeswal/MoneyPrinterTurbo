// One world per film (plan.world). Each is its own renderer + modes + persistent layers; see worlds.py for the map.
import type { World } from './types';
import { bauhaus } from './bauhaus';
import { blueprint } from './blueprint';
import { cctv } from './cctv';
import { comic } from './comic';
import { dance } from './dance';
import { doodle } from './doodle';
import { ember } from './ember';
import { fizz } from './fizz';
import { isoW } from './iso';
import { liquid } from './liquid';
import { mint } from './mint';
import { noir } from './noir';
import { opart } from './opart';
import { orbital } from './orbital';
import { particles } from './particles';
import { pulse } from './pulse';
import { scrapbook } from './scrapbook';
import { track } from './track';
import { truck } from './truck';
import { vhs } from './vhs';

export const WORLDS: Record<string, World> = {
  ember, mint, orbital, blueprint, pulse, iso: isoW, vhs, dance, truck, liquid,
  doodle, cctv, fizz, bauhaus, comic, particles, scrapbook, noir, opart, track,
};
