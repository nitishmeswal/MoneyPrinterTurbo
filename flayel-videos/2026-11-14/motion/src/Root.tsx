import React from 'react';
import { Composition } from 'remotion';
import { FPS, Film, FilmDef, H, W, framesOf } from './kit';
import { heroFilm, introFilm, teaserFilm } from './films/launch';
import { cardsFilm, formatsFilm, momentumFilm, personalityFilm, stepsFilm, voiceFilm } from './films/onboard';
import { birdFilm, brainFilm, coldFilm, crownFilm, dashFilm, dumpFilm, milestonesFilm, scoreFilm, sessionsFilm, thoughtsFilm, weekFilm } from './films/app';

// films hold their scenes as functions, so each is its own component (Remotion props must be serialisable)
const make = (film: FilmDef): React.FC => () => <Film film={film} />;
export const FILMS: [string, FilmDef][] = [
  ['Teaser', teaserFilm],
  ['Intro', introFilm],
  ['Hero', heroFilm],
  ['Voice', voiceFilm],
  ['Cards', cardsFilm],
  ['Steps', stepsFilm],
  ['Personality', personalityFilm],
  ['Momentum', momentumFilm],
  ['Formats', formatsFilm],
  ['Brain', brainFilm],
  ['Thoughts', thoughtsFilm],
  ['Crown', crownFilm],
  ['Score', scoreFilm],
  ['Week', weekFilm],
  ['Dash', dashFilm],
  ['Bird', birdFilm],
  ['Sessions', sessionsFilm],
  ['Milestones', milestonesFilm],
  ['Dump', dumpFilm],
  ['Cold', coldFilm]
];
const COMPONENTS = FILMS.map(([id, film]) => [id, film, make(film)] as const);

export const Root: React.FC = () => (
  <>
    {COMPONENTS.map(([id, film, Comp]) => (
      <Composition key={id} id={id} component={Comp} width={W} height={H} fps={FPS} durationInFrames={framesOf(film)} />
    ))}
  </>
);
