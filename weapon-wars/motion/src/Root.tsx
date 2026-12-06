import React from 'react';
import { CalculateMetadataFunction, Composition, staticFile } from 'remotion';
import { WarShort } from './WarShort';
import { RosterStory } from './RosterStory';

type Props = { id: string };

const meta: CalculateMetadataFunction<Props> = async ({ props }) => {
  const r = await fetch(staticFile(`data/${props.id}.json`));
  const d = await r.json();
  return { durationInFrames: d.frames, props };
};

export const Root: React.FC = () => (
  <>
    <Composition id="Wars" component={WarShort} width={1080} height={1920} fps={60} durationInFrames={600} defaultProps={{ id: 'w01-wars-d1' }} calculateMetadata={meta} />
    <Composition id="Roster" component={RosterStory} width={1080} height={1920} fps={30} durationInFrames={1} defaultProps={{ page: 1 }} />
  </>
);
