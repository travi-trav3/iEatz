// "You own nine sauces and no dinner." 13 seconds at 24 fps. Picture: blender/p1_sauce_shelf.py.
// Structure: one dolly down a row of jars with the focus landing on each, then past the last one to the
// real food. The door shuts once and the answer is a print on the outside of it.
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { C, F, ramp, easeIn, easeInOut } from './kit.jsx';
import { Plate } from './photoreal.jsx';

export const SS_TOTAL = 312;
export const JARS = Array.from({ length: 9 }, (_, i) => 8 + 13 * i);
const NAMES = ['mustard', 'hot sauce', 'smoky BBQ', 'chili crisp', 'soy sauce', 'mayo', 'ketchup', 'ranch dressing', 'salsa'];
const EXTRA = 14;                                   // the still frame on the food is held this much longer than it was animated
const BACK = 186 + EXTRA, SHUT = 202 + EXTRA;       // step back, door lands (on the beat)
const ASK = 122, TYPE = 138;
const TYPED = 'eggs, tortillas, cheddar,\nspinach, tomatoes';
const source = (f) => (f <= 138 ? f : f < BACK ? 138 : Math.min(215, f - EXTRA));

export const SauceShelf = () => {
  const f = useCurrentFrame();
  const n = Math.max(1, JARS.filter((j) => f >= j - 4).length);           // the count is already on 1 at frame 0
  const pop = n > 1 ? ramp(f, JARS[n - 1] - 4, JARS[n - 1] + 1) : 1;
  const hookOut = ramp(f, ASK - 9, ASK - 2, easeIn);
  const ask = ramp(f, ASK, ASK + 9), askOut = ramp(f, BACK - 5, BACK, easeIn);
  const typed = TYPED.slice(0, Math.max(0, Math.floor((f - TYPE) * 1.15)));
  const scale = 1 + 0.018 * ramp(f, 138, BACK, (t) => t) * (1 - ramp(f, BACK, BACK + 10, easeInOut)) + 0.03 * ramp(f, SHUT + 4, SS_TOTAL, (t) => t);
  return (
    <Plate film="p1" src={source(f)} frame={f} scale={scale} origin="50% 44%">
      {f < ASK && (
        <div style={{ position: 'absolute', left: 72, top: 262, opacity: 1 - hookOut }}>
          <div style={{ fontFamily: F.serif, fontSize: 124, lineHeight: 0.95, letterSpacing: '-0.015em', color: C.ink, whiteSpace: 'nowrap' }}>You own nine sauces<br /><span style={{ fontStyle: 'italic', color: C.greenDark }}>and no dinner.</span></div>
          {n > 0 && (
            <div style={{ display: 'flex', alignItems: 'baseline', gap: 20, marginTop: 34, fontFamily: F.sans, fontWeight: 600, color: C.ink, whiteSpace: 'nowrap', transform: `translateY(${(1 - pop) * 10}px)`, opacity: 0.35 + 0.65 * pop }}>
              <span style={{ fontSize: 76, color: C.green, fontVariantNumeric: 'tabular-nums' }}>{n}</span><span style={{ fontSize: 56 }}>{NAMES[n - 1]}</span>
            </div>
          )}
        </div>
      )}
      {f >= ASK && f < BACK && (
        <div style={{ position: 'absolute', left: 72, top: 262, opacity: ask * (1 - askOut), transform: `translateY(${(1 - ask) * 26}px)` }}>
          <div style={{ fontFamily: F.serif, fontSize: 112, lineHeight: 0.96, letterSpacing: '-0.015em', color: C.ink, whiteSpace: 'nowrap' }}>Type what’s past<br />the jars <span style={{ fontStyle: 'italic', color: C.greenDark }}>into iEatz.</span></div>
          <div style={{ marginTop: 32, fontFamily: F.sans, fontWeight: 600, fontSize: 58, lineHeight: 1.18, color: C.ink, whiteSpace: 'pre' }}>{typed}{f >= TYPE - 6 && <span style={{ display: 'inline-block', width: 5, height: 56, background: C.green, marginLeft: 5, verticalAlign: '-10px', opacity: typed.length < TYPED.length || Math.floor(f / 7) % 2 ? 1 : 0 }} />}</div>
        </div>
      )}
    </Plate>
  );
};
