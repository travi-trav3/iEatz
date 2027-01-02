// "You train hard, then eat cereal for dinner." 12.6 seconds at 24 fps. Picture: blender/c5_gym.py.
// Structure: a sentence of objects. Things land on a kitchen floor one at a time, heavy and even like reps, and the last word is the joke.
// The frame takes each landing like a floor does: a small jolt, as heavy as the thing. The dinner, its card and its picture are made for this film (F-036).
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { C, F, ramp, easeIn } from './kit.jsx';
import { Plate } from './photoreal.jsx';
import held from './c5held.json';

export const GB_TOTAL = 302;
const PHONE = 100, WAIT = 14, CRANE = 126 + WAIT, CARD = 148 + WAIT, LAST = 236 + WAIT;   // WAIT: extra held frames on the phone, added in the edit so the goal line can be read
const HITS = [[13, 9], [26, 5], [39, 1.5], [64, 7], [PHONE, 4], [CARD, 2]];
const INK = '#17160F';

const Head = ({ f, at = -20, out, top = 258, size = 104, children }) => {
  const p = ramp(f, at, at + 8), q = out ? ramp(f, out, out + 6, easeIn) : 0;
  return f < at || q >= 1 ? null : <div style={{ position: 'absolute', left: 72, top, fontFamily: F.serif, fontSize: size, lineHeight: 0.98, letterSpacing: '-0.015em', whiteSpace: 'nowrap', color: INK, opacity: p * (1 - q), transform: `translateY(${(1 - p) * 22}px)` }}>{children}</div>;
};
const GOAL = 'gain muscle';
export const typed = (f) => Math.max(0, Math.min(GOAL.length, Math.floor((f - PHONE - 10) * 1.1)));

export const GymBag = () => {
  const f = useCurrentFrame();
  const jolt = HITS.reduce((s, [at, w]) => (f < at || f > at + 14 ? s : s + w * Math.exp(-(f - at) / 2.4) * Math.cos((f - at) * 2.3)), 0);
  const push = f >= LAST ? 1.012 * 1.0006 ** (f - LAST) : f >= CARD + 10 ? 1.012 * 1.0004 ** (f - CARD - 10) : 1.012;
  return (
    <Plate film="c5" src={held[f < 126 ? f : Math.max(125, f - WAIT)]} frame={f} grain={0.10} vignette={0.08} scale={push} origin={f >= LAST ? '40% 50%' : '50% 55%'} shift={{ x: 0, y: jolt }}>
      <Head f={f} out={PHONE - 4}>You train hard,<br />then eat <span style={{ fontStyle: 'italic', color: '#B3261B' }}>cereal</span> for dinner.</Head>
      <Head f={f} at={PHONE + 3} out={CRANE} size={92}>Tell <span style={{ fontStyle: 'italic', color: C.greenDark }}>iEatz Healthy</span> your goal.</Head>
      {f >= PHONE + 8 && f < CRANE + 6 && <div style={{ position: 'absolute', left: 74, top: 366, width: 520, paddingBottom: 10, borderBottom: `6px solid ${INK}`, fontFamily: F.sans, fontWeight: 600, fontSize: 74, lineHeight: 1, whiteSpace: 'pre', color: '#14713B', opacity: ramp(f, PHONE + 8, PHONE + 13) * (1 - ramp(f, CRANE, CRANE + 6, easeIn)) }}>{GOAL.slice(0, typed(f))}{f % 12 < 7 || typed(f) < GOAL.length ? '|' : ' '}</div>}
      <Head f={f} at={CARD + 1} out={LAST - 5} top={318} size={112}>It adjusts your meals.</Head>
      {f >= LAST && <Head f={f} at={LAST + 1} top={264} size={108}>Cereal can go back<br />to being breakfast.</Head>}
      {f >= LAST && <div style={{ position: 'absolute', left: 76, top: 490, fontFamily: F.sans, fontWeight: 600, fontSize: 47, color: INK, opacity: ramp(f, LAST + 12, LAST + 20) }}>iEatz Healthy is free on iOS and Android</div>}
    </Plate>
  );
};
