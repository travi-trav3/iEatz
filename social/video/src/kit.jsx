// Shared pieces for every short: brand tokens, fonts, easing helpers, grain, the brand mark.
import React from 'react';
import { continueRender, delayRender, staticFile, Easing, interpolate } from 'remotion';

export const C = {
  green: '#1F8B4C', greenDark: '#0E4A2A', greenDeep: '#08311B', mint: '#9FE4B3', pale: '#BBE3C8',
  ink: '#0A0F0C', paper: '#F5F2EA', tomato: '#C9412B', saffron: '#E4A93C', white: '#FFFFFF',
};
export const F = {
  serif: '"Instrument Serif", Georgia, serif', sans: '"Inter Tight", system-ui, sans-serif',
  mono: '"JetBrains Mono", ui-monospace, monospace', marker: '"Permanent Marker", cursive',
};

// Self-hosted faces, the same files the static renderer uses. A fallback-font render is a broken render,
// so the render waits for every face.
const FACES = [
  ['Instrument Serif', 'InstrumentSerif-normal-400-1.woff2', 'normal', '400'],
  ['Instrument Serif', 'InstrumentSerif-italic-400-0.woff2', 'italic', '400'],
  ['Inter Tight', 'InterTight-normal-500-5.woff2', 'normal', '500'],
  ['Inter Tight', 'InterTight-normal-600-6.woff2', 'normal', '600'],
  ['JetBrains Mono', 'JetBrainsMono-normal-500-10.woff2', 'normal', '500'],
  ['Permanent Marker', 'PermanentMarker-normal-400-11.woff2', 'normal', '400'],
];
if (typeof document !== 'undefined') {
  const h = delayRender('brand fonts');
  Promise.all(FACES.map(([family, file, style, weight]) =>
    new FontFace(family, `url(${staticFile('fonts/' + file)})`, { style, weight }).load().then((f) => document.fonts.add(f))
  )).then(() => continueRender(h));
}

export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ramp = (frame, from, to, ease = Easing.bezier(0.22, 1, 0.36, 1)) =>
  interpolate(frame, [from, to], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease });
export const easeIn = Easing.bezier(0.6, 0, 0.9, 0.4);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

// Deterministic random numbers: every render of a frame is identical.
export const rng = (seed) => () => {
  seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
export const mix = (a, b, t) => {
  const A = hex(a), B = hex(b);
  return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], clamp(t)))).join(',')})`;
};

// Film grain: fine noise that changes every frame, plus a soft vignette.
export const Grain = ({ frame, opacity = 0.16 }) => (
  <svg width="1080" height="1920" style={{ position: 'absolute', inset: 0, mixBlendMode: 'overlay', opacity, pointerEvents: 'none' }}>
    <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={frame % 97} /><feColorMatrix type="saturate" values="0" /></filter>
    <rect width="1080" height="1920" filter="url(#grain)" />
  </svg>
);
export const Vignette = ({ strength = 0.55 }) => (
  <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none', background: `radial-gradient(ellipse 78% 62% at 50% 56%, rgba(0,0,0,0) 55%, rgba(4,8,6,${strength}) 100%)` }} />
);

export const Mark = ({ width = 60, body = C.mint, handle = C.greenDark }) => (
  <svg width={width} viewBox="0 0 38.25 58.486" style={{ display: 'block' }}>
    <path d="M 0 5.03 C 0 2.252 2.252 0 5.03 0 L 33.22 0 C 35.998 0 38.25 2.252 38.25 5.03 L 38.25 20.119 L 0 20.119 Z" fill={body} />
    <path d="M 0 49.83 C 0 52.608 2.252 54.86 5.03 54.86 L 33.22 54.86 C 35.998 54.86 38.25 52.608 38.25 49.83 L 38.25 22.81 L 0 22.81 Z" fill={body} />
    <rect x="6.08" y="4.9" width="2.6" height="12.6" rx="1.3" fill={handle} />
    <rect x="6.08" y="25.5" width="2.6" height="12.6" rx="1.3" fill={handle} />
    <path d="M 5.264 54.86 L 10.878 54.86 L 9.892 57.771 C 9.748 58.199 9.347 58.486 8.895 58.486 L 7.2 58.486 C 6.743 58.486 6.338 58.192 6.198 57.757 Z" fill={body} />
    <path d="M 27.489 54.86 L 33.103 54.86 L 32.117 57.771 C 31.972 58.199 31.571 58.486 31.12 58.486 L 29.425 58.486 C 28.968 58.486 28.563 58.192 28.423 57.757 Z" fill={body} />
  </svg>
);

// A headline whose words rise in one after another. `html` may hold <br> and <em>.
export const Headline = ({ frame, at, out, lines, style }) => {
  const gone = out != null ? ramp(frame, out, out + 6, easeIn) : 0;
  let w = 0;
  return (
    <div style={{ fontFamily: F.serif, fontSize: 92, lineHeight: 0.98, letterSpacing: '-0.015em', color: C.paper, opacity: 1 - gone, ...style }}>
      {lines.map((line, li) => (
        <div key={li} style={{ whiteSpace: 'nowrap' }}>
          {line.map((seg, si) => seg.text.split(' ').map((word, wi) => {
            const p = ramp(frame, at + w * 2.2, at + w * 2.2 + 12); w++;
            return (
              <span key={`${si}-${wi}`} style={{ display: 'inline-block', marginRight: '0.24em', transform: `translateY(${(1 - p) * 34}px)`, opacity: p, fontStyle: seg.em ? 'italic' : 'normal', color: seg.em ? C.mint : C.paper }}>{word}</span>
            );
          }))}
        </div>
      ))}
    </div>
  );
};
