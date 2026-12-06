// Type for the beat-films. Plans name faces by key; each film pairs a display face with a text face + a mono.
import { loadFont as anton } from '@remotion/google-fonts/Anton';
import { loadFont as archivo } from '@remotion/google-fonts/Archivo';
import { loadFont as archivoBlack } from '@remotion/google-fonts/ArchivoBlack';
import { loadFont as bangers } from '@remotion/google-fonts/Bangers';
import { loadFont as bebas } from '@remotion/google-fonts/BebasNeue';
import { loadFont as bigshoulders } from '@remotion/google-fonts/BigShoulders';
import { loadFont as cinzel } from '@remotion/google-fonts/Cinzel';
import { loadFont as dmserif } from '@remotion/google-fonts/DMSerifDisplay';
import { loadFont as fraunces } from '@remotion/google-fonts/Fraunces';
import { loadFont as instrument } from '@remotion/google-fonts/InstrumentSerif';
import { loadFont as inter } from '@remotion/google-fonts/Inter';
import { loadFont as khand } from '@remotion/google-fonts/Khand';
import { loadFont as marker } from '@remotion/google-fonts/PermanentMarker';
import { loadFont as michroma } from '@remotion/google-fonts/Michroma';
import { loadFont as mont } from '@remotion/google-fonts/Montserrat';
import { loadFont as oswald } from '@remotion/google-fonts/Oswald';
import { loadFont as playfair } from '@remotion/google-fonts/PlayfairDisplay';
import { loadFont as plexMono } from '@remotion/google-fonts/IBMPlexMono';
import { loadFont as rajdhani } from '@remotion/google-fonts/Rajdhani';
import { loadFont as rubikmono } from '@remotion/google-fonts/RubikMonoOne';
import { loadFont as space } from '@remotion/google-fonts/SpaceGrotesk';
import { loadFont as syne } from '@remotion/google-fonts/Syne';
import { loadFont as teko } from '@remotion/google-fonts/Teko';
import { loadFont as tiro } from '@remotion/google-fonts/TiroDevanagariHindi';
import { loadFont as unbounded } from '@remotion/google-fonts/Unbounded';

const o = { subsets: ['latin'] as ['latin'] };
const LOADED = {
  anton: anton('normal', { ...o, weights: ['400'] }),
  archivo: archivo('normal', { ...o, weights: ['500', '800', '900'] }),
  archivoBlack: archivoBlack('normal', { ...o, weights: ['400'] }),
  bangers: bangers('normal', { ...o, weights: ['400'] }),
  bebas: bebas('normal', { ...o, weights: ['400'] }),
  bigshoulders: bigshoulders('normal', { ...o, weights: ['800', '900'] }),
  cinzel: cinzel('normal', { ...o, weights: ['700', '900'] }),
  dmserif: dmserif('normal', { ...o, weights: ['400'] }),
  fraunces: fraunces('normal', { ...o, weights: ['400', '900'] }),
  instrument: instrument('normal', { ...o, weights: ['400'] }),
  inter: inter('normal', { ...o, weights: ['500', '700', '800'] }),
  khand: khand('normal', { subsets: ['latin', 'devanagari'] as unknown as ['latin'], weights: ['600', '700'] }),
  marker: marker('normal', { ...o, weights: ['400'] }),
  michroma: michroma('normal', { ...o, weights: ['400'] }),
  mont: mont('normal', { ...o, weights: ['700', '900'] }),
  oswald: oswald('normal', { ...o, weights: ['500', '700'] }),
  playfair: playfair('normal', { ...o, weights: ['700', '900'] }),
  mono: plexMono('normal', { ...o, weights: ['500', '700'] }),
  rajdhani: rajdhani('normal', { ...o, weights: ['600', '700'] }),
  rubikmono: rubikmono('normal', { ...o, weights: ['400'] }),
  space: space('normal', { ...o, weights: ['500', '700'] }),
  syne: syne('normal', { ...o, weights: ['700', '800'] }),
  teko: teko('normal', { ...o, weights: ['600', '700'] }),
  tiro: tiro('normal', { subsets: ['latin', 'devanagari'] as unknown as ['latin'], weights: ['400'] }),
  unbounded: unbounded('normal', { ...o, weights: ['700', '900'] }),
};
export const FONTS: Record<string, string> = Object.fromEntries(Object.entries(LOADED).map(([k, v]) => [k, v.fontFamily]));
/** resolves once every face is loaded (sizes are measured, so the frame must re-render after this) */
export const fontsLoaded: Promise<unknown> = Promise.all(Object.values(LOADED).map((v) => v.waitUntilDone()));
export const font = (k: string) => FONTS[k] ?? FONTS.inter;
