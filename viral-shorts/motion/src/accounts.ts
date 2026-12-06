/* The two looks of viral-shorts (one channel, @daily.sensory):
 *   play: the Reflex Lab look that went viral (Stop Green), a little brighter
 *   mech: a lit workshop for the physics mechanisms (steel, wood, glass, rubber) */
import { loadFont as anton } from '@remotion/google-fonts/Anton';
import { loadFont as inter } from '@remotion/google-fonts/Inter';
import { loadFont as grotesk } from '@remotion/google-fonts/SpaceGrotesk';
import { loadFont as mono } from '@remotion/google-fonts/JetBrainsMono';

export const F = {
  anton: anton('normal', { weights: ['400'], subsets: ['latin'] }).fontFamily,
  inter: inter('normal', { weights: ['400', '600', '800'], subsets: ['latin'] }).fontFamily,
  grotesk: grotesk('normal', { weights: ['500', '700'], subsets: ['latin'] }).fontFamily,
  mono: mono('normal', { weights: ['500', '700'], subsets: ['latin'] }).fontFamily,
};

export type Look = {
  name: string;
  handle: string;
  bg: string;
  bg2: string;
  glow: string;
  ink: string;
  sub: string;
  accent: string;
  ring: string;
  title: { font: string; size: number; weight: number; tracking: string; upper: boolean; italic?: boolean };
  body: string;
  palette: string[];
};

export const LOOKS: Record<string, Look> = {
  play: {
    name: 'Daily Sensory: Play',
    handle: '@daily.sensory',
    bg: '#07131F',
    bg2: '#0C2233',
    glow: 'rgba(56,239,125,0.10)',
    ink: '#EAFBF2',
    sub: 'rgba(234,251,242,0.66)',
    accent: '#38EF7D',
    ring: '#EAFBF2',
    title: { font: F.grotesk, size: 96, weight: 700, tracking: '-0.03em', upper: false },
    body: F.grotesk,
    palette: ['#38EF7D', '#FF4D6D', '#4CC9F0', '#FFD166', '#B892FF', '#FF9F1C'],
  },
  mech: {
    name: 'Daily Sensory: Machines',
    handle: '@daily.sensory',
    bg: '#0E0F12',
    bg2: '#1C1E23',
    glow: 'rgba(255,196,120,0.12)',
    ink: '#F4F1EA',
    sub: 'rgba(244,241,234,0.66)',
    accent: '#FFB547',
    ring: '#E9E4D8',
    title: { font: F.anton, size: 100, weight: 400, tracking: '0.01em', upper: true },
    body: F.inter,
    palette: ['#E63946', '#1D7CF2', '#2ECC71', '#FFD166', '#9B5DE5', '#FF8C42', '#00C2C7', '#F7F5EE'],
  },
};
