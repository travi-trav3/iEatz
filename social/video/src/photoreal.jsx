// Shared pieces for the Blender films: play a rendered frame sequence with holds, and lay type over it.
// Frames live in public/frames/<film>/ as JPEGs (made by build3d.sh, not in git).
import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { Grain, Vignette } from './kit.jsx';

export const FPS3D = 24;
export const Plate = ({ film, src, frame, scale = 1, origin = '50% 50%', grain = 0.1, vignette = 0.22, shift = { x: 0, y: 0 }, over = null, bright = 1, children }) => (
  <AbsoluteFill style={{ background: '#000' }}>
    <AbsoluteFill style={bright === 1 ? undefined : { filter: `brightness(${bright})` }}>
    <Img src={staticFile(`frames/${film}/${String(src).padStart(4, '0')}.jpg`)} style={{ position: 'absolute', width: 1080, height: 1920, transform: `translate(${shift.x}px, ${shift.y}px) scale(${scale})`, transformOrigin: origin }} />
    {over && <Img src={staticFile(`frames/${film}/${String(over.src).padStart(4, '0')}.jpg`)} style={{ position: 'absolute', width: 1080, height: 1920, transform: `translate(${shift.x}px, ${shift.y}px) scale(${scale})`, transformOrigin: origin, opacity: over.opacity }} />}
    </AbsoluteFill>
    <Vignette strength={vignette} />
    <Grain frame={frame} opacity={grain} />
    {children}
  </AbsoluteFill>
);
