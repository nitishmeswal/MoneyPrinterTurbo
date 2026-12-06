// Type for the style library: each style picks a pairing that a real designer would (no default system fonts).
import { loadFont as anton } from '@remotion/google-fonts/Anton';
import { loadFont as archivo } from '@remotion/google-fonts/Archivo';
import { loadFont as bebas } from '@remotion/google-fonts/BebasNeue';
import { loadFont as caveat } from '@remotion/google-fonts/Caveat';
import { loadFont as dmserif } from '@remotion/google-fonts/DMSerifDisplay';
import { loadFont as fraunces } from '@remotion/google-fonts/Fraunces';
import { loadFont as plexMono } from '@remotion/google-fonts/IBMPlexMono';
import { loadFont as plexSans } from '@remotion/google-fonts/IBMPlexSans';
import { loadFont as inter } from '@remotion/google-fonts/Inter';
import { loadFont as interTight } from '@remotion/google-fonts/InterTight';
import { loadFont as manrope } from '@remotion/google-fonts/Manrope';
import { loadFont as montserrat } from '@remotion/google-fonts/Montserrat';
import { loadFont as space } from '@remotion/google-fonts/SpaceGrotesk';
import { loadFont as syne } from '@remotion/google-fonts/Syne';

const o = { subsets: ['latin'] as ['latin'] };
export const F = {
  anton: anton('normal', { ...o, weights: ['400'] }).fontFamily,
  archivo: archivo('normal', { ...o, weights: ['400', '600', '800', '900'] }).fontFamily,
  bebas: bebas('normal', { ...o, weights: ['400'] }).fontFamily,
  caveat: caveat('normal', { ...o, weights: ['500', '700'] }).fontFamily,
  dmserif: dmserif('normal', { ...o, weights: ['400'] }).fontFamily,
  dmserifI: dmserif('italic', { ...o, weights: ['400'] }).fontFamily,
  fraunces: fraunces('normal', { ...o, weights: ['400', '600', '900'] }).fontFamily,
  frauncesI: fraunces('italic', { ...o, weights: ['400'] }).fontFamily,
  mono: plexMono('normal', { ...o, weights: ['400', '500', '700'] }).fontFamily,
  plex: plexSans('normal', { ...o, weights: ['400', '500', '700'] }).fontFamily,
  inter: inter('normal', { ...o, weights: ['400', '500', '600', '700', '800'] }).fontFamily,
  tight: interTight('normal', { ...o, weights: ['500', '700', '800', '900'] }).fontFamily,
  manrope: manrope('normal', { ...o, weights: ['400', '600', '800'] }).fontFamily,
  mont: montserrat('normal', { ...o, weights: ['700', '800', '900'] }).fontFamily,
  space: space('normal', { ...o, weights: ['400', '500', '700'] }).fontFamily,
  syne: syne('normal', { ...o, weights: ['700', '800'] }).fontFamily,
};
