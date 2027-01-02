// "You only know one way to cook an egg." 13.25 seconds at 24 fps. Picture: blender/c2_egg_carton.py.
// Structure: a countdown. One carton empties two eggs at a time while the camera sinks from above to lid level.
// The type is printed on the carton itself: it follows the lid, then the front (positions from Blender in c2track.json).
// The dishes, cards and food pictures are made for this film (F-036).
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { C, F, ramp, easeIn } from './kit.jsx';
import { Plate } from './photoreal.jsx';
import track from './c2track.json';

export const EC_TOTAL = 318;
const P2 = 34, TYPE = 87, P4 = 130, C1 = 142, P5 = 192, C2 = 205, END = 276;
const INK = '#17160F';

// the matrix that lays a w x h box onto four points in the frame
const onto = (w, h, q) => {
  const s = [[0, 0], [w, 0], [w, h], [0, h]], A = [];
  s.forEach(([x, y], i) => { const [u, v] = q[i]; A.push([x, y, 1, 0, 0, 0, -u * x, -u * y, u], [0, 0, 0, x, y, 1, -v * x, -v * y, v]); });
  for (let c = 0; c < 8; c++) {
    let p = c; for (let r = c; r < 8; r++) if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r;
    [A[c], A[p]] = [A[p], A[c]];
    for (let r = 0; r < 8; r++) if (r !== c) { const k = A[r][c] / A[c][c]; for (let j = c; j < 9; j++) A[r][j] -= k * A[c][j]; }
  }
  const [a, b, c, d, e, f, g, i] = A.map((r, n) => r[8] / r[n]);
  return `matrix3d(${[a, d, 0, g, b, e, 0, i, 0, 0, 1, 0, c, f, 0, 1].join(',')})`;
};
const Printed = ({ on, f, w, h, opacity, children }) => (
  <div style={{ position: 'absolute', left: 0, top: 0, width: w, height: h, transformOrigin: '0 0', transform: onto(w, h, track[on][f]), opacity, mixBlendMode: 'multiply', color: INK }}>{children}</div>
);
const Over = ({ f, at, out, children }) => {
  const p = ramp(f, at, at + 8), q = out ? ramp(f, out, out + 6, easeIn) : 0;
  return f < at || q >= 1 ? null : <div style={{ position: 'absolute', left: 72, top: 340, fontFamily: F.serif, fontSize: 92, lineHeight: 0.98, letterSpacing: '-0.015em', whiteSpace: 'nowrap', color: C.white, textShadow: '0 2px 26px rgba(6,24,16,0.55)', opacity: p * (1 - q), transform: `translateY(${(1 - p) * 24}px)` }}>{children}</div>;
};
const WORDS = 'eggs, canned tomatoes,\nonion, potatoes, parsley';
export const typed = (f) => Math.max(0, Math.min(WORDS.length, Math.floor((f - TYPE - 8) * 2.1)));

export const EggCarton = () => {
  const f = useCurrentFrame();
  const src = f < P2 - 1 ? 0 : f;
  const gone = ramp(f, TYPE - 9, TYPE - 2, easeIn), here = ramp(f, TYPE, TYPE + 6), bye = ramp(f, P4 + 1, P4 + 7, easeIn);
  return (
    <Plate film="c2" src={src} frame={f} grain={0.11} vignette={0.2}>
      {gone < 1 && <Printed on="lid" f={src} w={1100} h={825} opacity={(1 - gone) * 0.93}>
        <div style={{ fontFamily: F.serif, fontSize: 208, lineHeight: 0.98, letterSpacing: '-0.02em', whiteSpace: 'nowrap', paddingTop: 130 }}>You only know<br /><span style={{ fontStyle: 'italic', color: C.greenDark }}>one way</span> to cook<br />an egg.</div>
      </Printed>}
      {f >= TYPE && bye < 1 && <Printed on="lid" f={f} w={1100} h={825} opacity={here * (1 - bye) * 0.93}>
        <div style={{ fontFamily: F.serif, fontSize: 176, lineHeight: 0.96, letterSpacing: '-0.02em', whiteSpace: 'nowrap', paddingTop: 90 }}>Type what you have<br />into <span style={{ fontStyle: 'italic', color: C.greenDark }}>iEatz Healthy.</span></div>
        <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 92, lineHeight: 1.14, whiteSpace: 'pre', marginTop: 44 }}>{WORDS.slice(0, typed(f))}{f % 12 < 7 || typed(f) < WORDS.length ? '|' : ''}</div>
      </Printed>}
      <Over f={f} at={C1 - 2} out={P5 + 1}>iEatz Healthy writes the recipe.</Over>
      <Over f={f} at={C2 - 2} out={254}>Then it writes another one.</Over>
      {f >= END - 4 && <Printed on="front" f={f} w={1400} h={186} opacity={ramp(f, END - 4, END + 5) * 0.95}>
        <div style={{ position: 'absolute', right: 8, top: 8, width: 812, textAlign: 'center', whiteSpace: 'nowrap' }}>
          <div style={{ fontFamily: F.serif, fontSize: 94, lineHeight: 1, letterSpacing: '-0.015em' }}>You still have <span style={{ fontStyle: 'italic', color: C.greenDark }}>two eggs.</span></div>
          <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 50, lineHeight: 1.1, marginTop: 14 }}>Free on iOS and Android</div>
        </div>
      </Printed>}
    </Plate>
  );
};
