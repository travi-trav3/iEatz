// "You bought groceries at noon." 13.8 seconds at 24 fps. Picture: blender/p3_since_noon.py.
// Structure: one locked-off time-lapse. Nothing on the counter moves, the sun does. In the dark a cabinet
// light clicks on and lands on the receipt. The dinner stands in that light. Label tape signs off.
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { C, F, ramp, easeIn } from './kit.jsx';
import { Plate } from './photoreal.jsx';

export const SN_TOTAL = 331;
export const CLICK = 172, PRINT = 237;
const LATE = 13;                                 // the print arrives this much later than it was animated, so the line before it can be read
const source = (f) => (f <= 146 ? f : f < CLICK ? 146 : f < CLICK + 3 ? f : f < PRINT - 8 ? CLICK + 3 : Math.min(f, PRINT) - LATE);
// noon to a quarter to eight, in five-minute steps
const clock = (f) => { const m = Math.min(465, Math.floor((f / 132) * 84) * 5); return `${Math.floor(m / 60) || 12}:${String(m % 60).padStart(2, '0')}`; };

const Line = ({ f, at, out, color, children, size = 116, style }) => {
  const p = at === 0 ? 1 : ramp(f, at, at + 9), q = out ? ramp(f, out, out + 7, easeIn) : 0;
  if (f < at || q >= 1) return null;
  return <div style={{ position: 'absolute', left: 72, top: 258, fontFamily: F.serif, fontSize: size, lineHeight: 1.0, letterSpacing: '-0.015em', whiteSpace: 'nowrap', color, opacity: p * (1 - q), transform: `translateY(${(1 - p) * 26}px)`, ...style }}>{children}</div>;
};
const glow = { textShadow: '0 2px 30px rgba(20,8,2,0.75), 0 0 8px rgba(20,8,2,0.35)' };

export const SinceNoon = () => {
  const f = useCurrentFrame();
  return (
    <Plate film="p3" src={source(f)} frame={f} grain={0.12} vignette={0.25}>
      <Line f={f} at={0} out={62} color={C.white} style={glow}>You bought groceries<br /><span style={{ fontStyle: 'italic', color: '#FFE08A' }}>at noon.</span></Line>
      <Line f={f} at={84} out={CLICK - 7} color={C.white} style={glow}>You still don’t know<br /><span style={{ fontStyle: 'italic', color: '#FFE08A' }}>what’s for dinner.</span></Line>
      <Line f={f} at={CLICK + 5} out={PRINT - 9} color={C.ink}>Scan the receipt.<br /><span style={{ fontStyle: 'italic', color: C.greenDark }}>iEatz writes the recipe.</span></Line>
      <Line f={f} at={PRINT} color={C.ink} size={80} style={{ top: 252 }}>
        Bacon-Wrapped Chicken with<br />Spinach & Tomato Salad
        <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 50, lineHeight: 1.1, letterSpacing: 0, color: C.greenDark, marginTop: 10 }}>30 min · about 420 cal</div>
        <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 38, lineHeight: 1.15, letterSpacing: 0, marginTop: 4 }}>Calories are estimates.</div>
      </Line>
      {f < CLICK && (
        <div style={{ position: 'absolute', left: 72, top: 1392, fontFamily: F.sans, fontWeight: 600, fontSize: 104, lineHeight: 1, letterSpacing: '-0.02em', fontVariantNumeric: 'tabular-nums', color: C.white, ...glow }}>{clock(f)}<span style={{ fontSize: 52, letterSpacing: 0, marginLeft: 14 }}>pm</span></div>
      )}
    </Plate>
  );
};
