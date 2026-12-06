// The registry: composition id -> component + film. Ids match the output files (out/<id>-<slug>.mp4).
import React from 'react';
import type { FilmDef } from '../kit';
import s01, { S01WordSlam } from './S01WordSlam';
import s02, { S02ZoomThrough } from './S02ZoomThrough';
import s03, { S03Redacted } from './S03Redacted';
import s04, { S04Odometer } from './S04Odometer';
import s05, { S05Notifications } from './S05Notifications';
import s06, { S06Swiss } from './S06Swiss';
import s07, { S07Liquid } from './S07Liquid';
import s08, { S08CardStack } from './S08CardStack';
import s09, { S09LineDraw } from './S09LineDraw';
import s10, { S10Isometric } from './S10Isometric';
import s11, { S11Particles } from './S11Particles';
import s12, { S12Documentary } from './S12Documentary';
import s13, { S13ScreenZoom } from './S13ScreenZoom';
import s14, { S14MapRoute } from './S14MapRoute';
import s15, { S15Chart } from './S15Chart';
import s16, { S16TypeMask } from './S16TypeMask';
import s17, { S17WhipPan } from './S17WhipPan';
import s18, { S18ShapeMatch } from './S18ShapeMatch';
import s19, { S19Montage } from './S19Montage';
import s20, { S20Captions } from './S20Captions';
import s21, { S21ShapeShift } from './S21ShapeShift';
import s22, { S22Mitosis } from './S22Mitosis';
import s23, { S23Strings } from './S23Strings';
import s24, { S24Ripple } from './S24Ripple';
import s25, { S25JellyType } from './S25JellyType';
import s26, { S26Ferrofluid } from './S26Ferrofluid';
import s27, { S27PendulumWave } from './S27PendulumWave';
import s28, { S28Growth } from './S28Growth';
import s29, { S29Halftone } from './S29Halftone';
import s30, { S30PaperFold } from './S30PaperFold';

export const STYLES: [string, React.FC, FilmDef][] = [
  ['S01', S01WordSlam, s01],
  ['S02', S02ZoomThrough, s02],
  ['S03', S03Redacted, s03],
  ['S04', S04Odometer, s04],
  ['S05', S05Notifications, s05],
  ['S06', S06Swiss, s06],
  ['S07', S07Liquid, s07],
  ['S08', S08CardStack, s08],
  ['S09', S09LineDraw, s09],
  ['S10', S10Isometric, s10],
  ['S11', S11Particles, s11],
  ['S12', S12Documentary, s12],
  ['S13', S13ScreenZoom, s13],
  ['S14', S14MapRoute, s14],
  ['S15', S15Chart, s15],
  ['S16', S16TypeMask, s16],
  ['S17', S17WhipPan, s17],
  ['S18', S18ShapeMatch, s18],
  ['S19', S19Montage, s19],
  ['S20', S20Captions, s20],
  ['S21', S21ShapeShift, s21],
  ['S22', S22Mitosis, s22],
  ['S23', S23Strings, s23],
  ['S24', S24Ripple, s24],
  ['S25', S25JellyType, s25],
  ['S26', S26Ferrofluid, s26],
  ['S27', S27PendulumWave, s27],
  ['S28', S28Growth, s28],
  ['S29', S29Halftone, s29],
  ['S30', S30PaperFold, s30],
];
