import type React from 'react';
import type { Ctx } from '../core';

export type M = React.FC<{ c: Ctx }>;
/** a world = its own modes (one per block), optional persistent layers under/over them, and how hard the edit hits */
export type World = { modes: Record<string, M>; Back?: M; Front?: M; punch?: number; shake?: number; flash?: string };
