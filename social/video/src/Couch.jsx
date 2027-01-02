// "You both said there is nothing to eat." 14 seconds at 24 fps. Picture: blender/c3_couch.py.
// Structure: a rally. Two lines of dialogue go left, right, left, right across a couch and an empty bowl slides with them.
// The type sits where each person sits. The snack, its card and its picture are made for this film (F-036).
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { C, F, ramp, easeIn } from './kit.jsx';
import { Plate } from './photoreal.jsx';
import tv from './c3tv.json';

export const CO_TOTAL = 336;
const L1 = 14, /* the bowl's first slide; the first line is on screen from frame 0, for the cover */ L2 = 42, L3 = 70, L4 = 94, LIT = 116, CARD = 186, LAST = 282;
const SHADOW = '0 2px 24px rgba(8,10,12,0.65), 0 1px 4px rgba(8,10,12,0.45)';

const Say = ({ f, at, top, right, tint, children }) => {
  const p = ramp(f, at, at + 7), q = ramp(f, LIT, LIT + 6, easeIn);
  return f < at || q >= 1 ? null : (
    <div style={{ position: 'absolute', top, ...(right ? { right: 150 } : { left: 72 }), fontFamily: F.serif, fontStyle: 'italic', fontSize: 104, lineHeight: 1, letterSpacing: '-0.01em', whiteSpace: 'nowrap', color: tint, textShadow: SHADOW, opacity: p * (1 - q), transform: `translateX(${(1 - p) * (right ? 46 : -46)}px)` }}>{children}</div>
  );
};
const Head = ({ f, at = -20, out, top = 290, size = 108, children }) => {
  const p = ramp(f, at, at + 8), q = out ? ramp(f, out, out + 6, easeIn) : 0;
  return f < at || q >= 1 ? null : <div style={{ position: 'absolute', left: 72, top, fontFamily: F.serif, fontSize: size, lineHeight: 0.98, letterSpacing: '-0.015em', whiteSpace: 'nowrap', color: C.white, textShadow: SHADOW, opacity: p * (1 - q), transform: `translateY(${(1 - p) * 22}px)` }}>{children}</div>;
};
const WORDS = 'tortillas, butter, honey,\ncinnamon, yogurt';
const typed = (f) => Math.max(0, Math.min(WORDS.length, Math.floor((f - LIT - 14) * 1.9)));
const LEFT = '#FFF3DC', RIGHT = '#BFE3F2';

// Three held shots: two renders, television dim and bright, blended by what is on. A slow push stands in for the camera.
const shot = (f) => (f < L1 - 1 ? [900, 0, 1, '50% 50%'] : f >= LAST ? [920, LAST, 1.00045, '46% 0%', 1.03] : f >= CARD + 14 ? [910, CARD + 14, 1.0005, '50% 50%'] : null);

export const Couch = () => {
  const f = useCurrentFrame(), s = shot(f);
  const push = s ? (s[4] || 1) * s[2] ** (f - s[1]) : 1;
  return (
    <Plate film="c3" src={s ? s[0] : f} frame={f} grain={0.12} vignette={0.3} scale={push} origin={s ? s[3] : '50% 50%'} over={s ? { src: s[0] + 1, opacity: tv[f] } : null}>
      <Head f={f} out={L3 + 2}>You both said<br />there is nothing to eat.</Head>
      <Say f={f} at={-20} top={725} tint={LEFT}>“What do we have?”</Say>
      <Say f={f} at={L2} top={824} tint={RIGHT} right>“Nothing.”</Say>
      <Say f={f} at={L3} top={923} tint={LEFT}>“You look.”</Say>
      <Say f={f} at={L4} top={1018} tint={RIGHT} right>“You look.”</Say>
      <Head f={f} at={LIT + 5} out={CARD - 15}>Type what you’ve got<br />into <span style={{ fontStyle: 'italic', color: C.mint }}>iEatz Healthy.</span></Head>
      {f >= LIT + 14 && f < CARD - 9 && <div style={{ position: 'absolute', left: 74, top: 535, fontFamily: F.sans, fontWeight: 600, fontSize: 66, lineHeight: 1.16, whiteSpace: 'pre', color: C.white, textShadow: SHADOW, opacity: 1 - ramp(f, CARD - 15, CARD - 9, easeIn) }}>{WORDS.slice(0, typed(f))}{f % 12 < 7 || typed(f) < WORDS.length ? '|' : ''}</div>}
      <Head f={f} at={CARD - 1} out={LAST - 6} top={262} size={96}>You can make it right now<br />from what’s already there.</Head>
      {f >= LAST && <Head f={f} at={LAST + 2} top={272} size={114}>It was never nothing.</Head>}
      {f >= LAST && <div style={{ position: 'absolute', left: 76, top: 387, fontFamily: F.sans, fontWeight: 600, fontSize: 47, color: C.white, textShadow: SHADOW, opacity: ramp(f, LAST + 12, LAST + 20) }}>Free on iOS and Android</div>}
    </Plate>
  );
};
