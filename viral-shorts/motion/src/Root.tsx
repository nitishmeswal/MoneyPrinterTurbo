import React from 'react';
import { CalculateMetadataFunction, Composition, staticFile } from 'remotion';
import { PlayShort } from './PlayShort';
import { MechShort } from './MechShort';
import { BreakerShort } from './BreakerShort';
import { CupsShort } from './CupsShort';
import { SpinShort } from './SpinShort';
import { PixelShort } from './PixelShort';
import { RingsShort } from './RingsShort';

type Props = { id: string };

// duration comes from the built data file
const meta: CalculateMetadataFunction<Props> = async ({ props }) => {
  const r = await fetch(staticFile(`data/${props.id}.json`));
  const d = await r.json();
  return { durationInFrames: d.frames, props };
};

const comp = (id: string, component: React.FC<Props>, def: string) => (
  <Composition id={id} component={component} width={1080} height={1920} fps={60} durationInFrames={600} defaultProps={{ id: def }} calculateMetadata={meta} />
);

export const Root: React.FC = () => (
  <>
    {comp('Play', PlayShort, 'i01-levels-d1')}
    {comp('Mech', MechShort, 'p01-multiplier-d1')}
    {comp('Breaker', BreakerShort, 'b01-vault-d1')}
    {comp('Cups', CupsShort, 'c01-cups-d1')}
    {comp('Spin', SpinShort, 's01-spin-d1')}
    {comp('Pixel', PixelShort, 'x01-pixel-d1')}
    {comp('Rings', RingsShort, 'r01-meme-rings-d1')}
  </>
);
