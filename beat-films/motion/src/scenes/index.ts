// Scene registry: plan blocks name a scene by key.
import type React from 'react';
import type { Ctx } from '../core';
import { Comic, Eq, Halftone, Montage, Morph, Orbit, Ripple, Spectrum, Split, Strings, Tape, Tiles, Tunnel } from './field';
import { Cards, Count, Countdown, Endcard, Flap, Phone, Product, Redact, Route, Speedo } from './info';
import { Flip, Glitch, Jelly, Marquee, Quote, Slam, Stack } from './type';

export const SCENES: Record<string, React.FC<{ c: Ctx }>> = {
  slam: Slam, stack: Stack, quote: Quote, jelly: Jelly, flip: Flip, marquee: Marquee, glitch: Glitch,
  count: Count, countdown: Countdown, redact: Redact, flap: Flap, cards: Cards, phone: Phone, product: Product, speedo: Speedo, route: Route, endcard: Endcard,
  morph: Morph, ripple: Ripple, halftone: Halftone, tunnel: Tunnel, spectrum: Spectrum, eq: Eq, tiles: Tiles, split: Split, orbit: Orbit, strings: Strings, comic: Comic, tape: Tape, montage: Montage,
};
