import React from 'react';
import {Composition} from 'remotion';
import {Reel, Guion} from './Reel';
// El guion lo escribe pipeline/carrusel_a_reel.py: acá no se inventa ningún dato.
const vacio: Guion = {escenas: []};
export const Root: React.FC = () => (
  <Composition id="Reel" component={Reel} fps={24} width={1080} height={1920} durationInFrames={24} defaultProps={vacio}
    calculateMetadata={({props}) => ({durationInFrames: Math.max(24, props.escenas.reduce((a, e) => a + e.cuadros, 0))})} />
);
