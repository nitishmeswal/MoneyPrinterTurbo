// Faces for the v2 worlds: each world owns its own pairing (display / text / mono / extra).
import { loadFont as abril } from '@remotion/google-fonts/AbrilFatface';
import { loadFont as anton } from '@remotion/google-fonts/Anton';
import { loadFont as bangers } from '@remotion/google-fonts/Bangers';
import { loadFont as bigshoulders } from '@remotion/google-fonts/BigShoulders';
import { loadFont as blackops } from '@remotion/google-fonts/BlackOpsOne';
import { loadFont as bodoni } from '@remotion/google-fonts/BodoniModa';
import { loadFont as bungee } from '@remotion/google-fonts/Bungee';
import { loadFont as caveat } from '@remotion/google-fonts/Caveat';
import { loadFont as cinzel } from '@remotion/google-fonts/Cinzel';
import { loadFont as courier } from '@remotion/google-fonts/CourierPrime';
import { loadFont as delagothic } from '@remotion/google-fonts/DelaGothicOne';
import { loadFont as fredoka } from '@remotion/google-fonts/Fredoka';
import { loadFont as gloock } from '@remotion/google-fonts/Gloock';
import { loadFont as instrument } from '@remotion/google-fonts/InstrumentSerif';
import { loadFont as inter } from '@remotion/google-fonts/Inter';
import { loadFont as italiana } from '@remotion/google-fonts/Italiana';
import { loadFont as kalam } from '@remotion/google-fonts/Kalam';
import { loadFont as khand } from '@remotion/google-fonts/Khand';
import { loadFont as luckiest } from '@remotion/google-fonts/LuckiestGuy';
import { loadFont as marker } from '@remotion/google-fonts/PermanentMarker';
import { loadFont as michroma } from '@remotion/google-fonts/Michroma';
import { loadFont as plexMono } from '@remotion/google-fonts/IBMPlexMono';
import { loadFont as rajdhani } from '@remotion/google-fonts/Rajdhani';
import { loadFont as rozha } from '@remotion/google-fonts/RozhaOne';
import { loadFont as rubikmono } from '@remotion/google-fonts/RubikMonoOne';
import { loadFont as rye } from '@remotion/google-fonts/Rye';
import { loadFont as shrikhand } from '@remotion/google-fonts/Shrikhand';
import { loadFont as space } from '@remotion/google-fonts/SpaceGrotesk';
import { loadFont as specialelite } from '@remotion/google-fonts/SpecialElite';
import { loadFont as staatliches } from '@remotion/google-fonts/Staatliches';
import { loadFont as syne } from '@remotion/google-fonts/Syne';
import { loadFont as teko } from '@remotion/google-fonts/Teko';
import { loadFont as unbounded } from '@remotion/google-fonts/Unbounded';
import { loadFont as vt323 } from '@remotion/google-fonts/VT323';
import { loadFont as yatra } from '@remotion/google-fonts/YatraOne';
// Flayel brand layer (badge, sting, captions, end card) + the Vox paper inserts
import { loadFont as outfit } from '@remotion/google-fonts/Outfit';
import { loadFont as jbmono } from '@remotion/google-fonts/JetBrainsMono';
import { loadFont as archivo } from '@remotion/google-fonts/ArchivoBlack';

const o = { subsets: ['latin'] as ['latin'] };
const dev = { subsets: ['latin', 'devanagari'] as unknown as ['latin'] };
const LOADED = {
  abril: abril('normal', { ...o, weights: ['400'] }),
  anton: anton('normal', { ...o, weights: ['400'] }),
  bangers: bangers('normal', { ...o, weights: ['400'] }),
  bigshoulders: bigshoulders('normal', { ...o, weights: ['800', '900'] }),
  blackops: blackops('normal', { ...o, weights: ['400'] }),
  bodoni: bodoni('normal', { ...o, weights: ['500', '900'] }),
  bungee: bungee('normal', { ...o, weights: ['400'] }),
  caveat: caveat('normal', { ...o, weights: ['700'] }),
  cinzel: cinzel('normal', { ...o, weights: ['700', '900'] }),
  courier: courier('normal', { ...o, weights: ['400', '700'] }),
  delagothic: delagothic('normal', { ...o, weights: ['400'] }),
  fredoka: fredoka('normal', { ...o, weights: ['500', '700'] }),
  gloock: gloock('normal', { ...o, weights: ['400'] }),
  instrument: instrument('normal', { ...o, weights: ['400'] }),
  inter: inter('normal', { ...o, weights: ['500', '700', '800'] }),
  italiana: italiana('normal', { ...o, weights: ['400'] }),
  kalam: kalam('normal', { ...dev, weights: ['400', '700'] }),
  khand: khand('normal', { ...dev, weights: ['600', '700'] }),
  luckiest: luckiest('normal', { ...o, weights: ['400'] }),
  marker: marker('normal', { ...o, weights: ['400'] }),
  michroma: michroma('normal', { ...o, weights: ['400'] }),
  mono: plexMono('normal', { ...o, weights: ['500', '700'] }),
  rajdhani: rajdhani('normal', { ...o, weights: ['600', '700'] }),
  rozha: rozha('normal', { ...dev, weights: ['400'] }),
  rubikmono: rubikmono('normal', { ...o, weights: ['400'] }),
  rye: rye('normal', { ...o, weights: ['400'] }),
  shrikhand: shrikhand('normal', { ...o, weights: ['400'] }),
  space: space('normal', { ...o, weights: ['500', '700'] }),
  specialelite: specialelite('normal', { ...o, weights: ['400'] }),
  staatliches: staatliches('normal', { ...o, weights: ['400'] }),
  syne: syne('normal', { ...o, weights: ['700', '800'] }),
  teko: teko('normal', { ...o, weights: ['600', '700'] }),
  unbounded: unbounded('normal', { ...o, weights: ['700', '900'] }),
  vt323: vt323('normal', { ...o, weights: ['400'] }),
  yatra: yatra('normal', { ...dev, weights: ['400'] }),
  outfit: outfit('normal', { ...o, weights: ['400', '600', '800'] }),
  jbmono: jbmono('normal', { ...o, weights: ['500', '700'] }),
  archivo: archivo('normal', { ...o, weights: ['400'] }),
};
export const FONTS: Record<string, string> = Object.fromEntries(Object.entries(LOADED).map(([k, v]) => [k, v.fontFamily]));
/** resolves once every face is loaded (sizes are measured, so the frame must re-render after this) */
export const fontsLoaded: Promise<unknown> = Promise.all(Object.values(LOADED).map((v) => v.waitUntilDone()));
export const font = (k: string) => FONTS[k] ?? FONTS.inter;
