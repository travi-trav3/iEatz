// "You both said there is nothing to eat." 24 fps. Pictures: blender/c3_couch.py (the couch), blender/c3_counter.py (the counter).
// Structure: a rally across a couch, then somebody looks. Revised Jan 2 2027 (F-037, F-038): six raw things land as they are
// typed, one recipe sheet from iEatz Healthy stays up while each of its steps happens to them, and the couch gets that exact food.
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { C, F, ramp, easeIn, Mark } from './kit.jsx';
import { Plate } from './photoreal.jsx';
import tv from './c3tv.json';

const L2 = 37, L3 = 60, L4 = 79, LIT = 101, CUT = 125, LAST = 317;
export const CO_TOTAL = 377;
// The rally was rendered at a slower pace. Five still frames go before each of the last three lines.
const rally = (f) => f + (f >= 36 ? 5 : 0) + (f >= 59 ? 5 : 0) + (f >= 78 ? 5 : 0);
const LAND = [3, 11, 19, 27, 35, 43], SHEET = 60, STEP = [80, 97, 114, 131, 148, 165]; // the same numbers as c3_counter.py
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

export const WORDS = ['tortillas, ', 'butter, ', 'cinnamon,\n', 'apples, ', 'honey, ', 'yogurt'];
const typed = (k) => WORDS.map((w, i) => w.slice(0, Math.max(0, Math.floor((k - LAND[i] + 3) * 1.6)))).join('');

const STEPS = [['The crisps', [[0, 'Cut the tortillas'], [2, 'Add butter, cinnamon'], [4, 'Bake until crisp']]], ['The dip', [[1, 'Dice the apples'], [3, 'Cook in honey butter'], [5, 'Spoon over yogurt']]]];
const Step = ({ k, n, i, text }) => {
  const on = k >= STEP[i] - 2, p = ramp(k, STEP[i] - 2, STEP[i] + 3), now = on && (i === 5 || k < STEP[i + 1] - 2);
  return (
    <div style={{ display: 'flex', alignItems: 'center', height: 64, whiteSpace: 'nowrap', fontFamily: F.sans, fontWeight: now ? 700 : 600, fontSize: 41, letterSpacing: '-0.02em', color: '#1B1E1A' }}>
      <div style={{ width: 46, height: 46, borderRadius: 23, marginRight: 13, flex: 'none', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 30, fontWeight: 700, color: on ? '#fff' : '#1E8A48', background: on ? '#1E8A48' : 'transparent', border: '3px solid #1E8A48', boxSizing: 'border-box', transform: `scale(${now ? 1 + 0.22 * (1 - p) : 1})` }}>{n}</div>
      <span>{text}</span>
    </div>
  );
};
const Sheet = ({ k }) => {
  const p = ramp(k, SHEET - 7, SHEET, easeIn), b = k >= SHEET ? Math.exp(-(k - SHEET) / 3) * Math.sin((k - SHEET) * 1.3) * 0.008 : 0;
  return k < SHEET - 7 ? null : (
    <div style={{ position: 'absolute', left: 50, top: 196, width: 980, height: 566, boxSizing: 'border-box', background: 'linear-gradient(155deg, #FFFCF4, #F3ECDD)', borderRadius: 6, overflow: 'hidden', boxShadow: `${10 + 50 * (1 - p)}px ${14 + 70 * (1 - p)}px ${26 + 60 * (1 - p)}px rgba(0,0,0,${0.55 - 0.3 * (1 - p)})`, transform: `scale(${1 + 0.34 * (1 - p) + b}) rotate(${-0.7 - 3 * (1 - p)}deg)`, opacity: Math.min(1, p * 3) }}>
      <div style={{ height: 78, background: '#1E8A48', display: 'flex', alignItems: 'center', padding: '0 32px', fontFamily: F.sans, fontWeight: 700, fontSize: 42, letterSpacing: '-0.015em', color: '#fff' }}><Mark width={34} body="#fff" handle="#1E8A48" /><span style={{ marginLeft: 20 }}>iEatz Healthy wrote you a recipe</span></div>
      <div style={{ padding: '20px 32px 0' }}>
        <div style={{ fontFamily: F.serif, fontSize: 80, lineHeight: 0.95, letterSpacing: '-0.02em', color: '#1B1E1A', whiteSpace: 'nowrap' }}>Cinnamon Crisps<br />with Apple Pie Dip</div>
        <div style={{ position: 'absolute', right: 34, top: 104, textAlign: 'right', fontFamily: F.sans, fontWeight: 700, fontSize: 36, lineHeight: 1.18, color: '#1E8A48' }}>25 min<br />serves 2</div>
        <div style={{ display: 'flex', marginTop: 26 }}>{STEPS.map(([t, rows], c) => (
          <div key={t} style={{ width: c ? 440 : 476 }}>
            <div style={{ fontFamily: F.serif, fontStyle: 'italic', fontSize: 42, lineHeight: 1.05, color: '#B4301F' }}>{t}</div>
            {rows.map(([i, text], n) => <Step key={i} k={k} n={n + 1} i={i} text={text} />)}
          </div>))}
        </div>
      </div>
    </div>
  );
};

// Held pictures: the counter is only rendered where something moves.
export const counter = (k) => {
  const runs = [[0, 52], [79, 88], [96, 106], [113, 126], [130, 145], [147, 162], [164, 176]];
  for (let i = runs.length - 1; i >= 0; i--) if (k >= runs[i][0]) return 1000 + Math.min(k, runs[i][1] - 1);
  return 1000;
};

export const Couch = () => {
  const f = useCurrentFrame(), k = f - CUT, end = f >= LAST, r = rally(f);
  const src = end ? 920 : k >= 0 ? counter(k) : f < 13 ? 900 : r, held = end || f < 13;
  return (
    <Plate film="c3" bright={k < 0 ? 1.28 : 1} src={src} frame={f} grain={0.12} vignette={k >= 0 && !end ? 0.14 : 0.3} scale={end ? 1.0004 ** (f - LAST) : 1} origin="50% 30%" over={held ? { src: src + 1, opacity: tv[end ? f - 60 : f] } : null}>
      <Head f={f} out={L3 + 2}>You both said<br />there is nothing to eat.</Head>
      <Say f={f} at={-20} top={725} tint="#FFF3DC">“What do we have?”</Say>
      <Say f={f} at={L2} top={824} tint="#BFE3F2" right>“Nothing.”</Say>
      <Say f={f} at={L3} top={923} tint="#FFF3DC">“You look.”</Say>
      <Say f={f} at={L4} top={1018} tint="#BFE3F2" right>“You look.”</Say>
      <Head f={f} at={LIT + 4} out={CUT + SHEET - 9}>Type what you’ve got<br />into <span style={{ fontStyle: 'italic', color: C.mint }}>iEatz Healthy.</span></Head>
      {k >= 0 && k < SHEET - 3 && <div style={{ position: 'absolute', left: 74, top: 535, fontFamily: F.sans, fontWeight: 600, fontSize: 66, lineHeight: 1.16, whiteSpace: 'pre', color: C.white, textShadow: SHADOW, opacity: 1 - ramp(k, SHEET - 9, SHEET - 3, easeIn) }}>{typed(k)}{f % 12 < 7 || k < 46 ? '|' : ''}</div>}
      {k >= 0 && !end && <Sheet k={k} />}
      {end && <Head f={f} at={LAST + 1} top={258} size={114}>It was never nothing.</Head>}
      {end && <div style={{ position: 'absolute', left: 76, top: 376, fontFamily: F.sans, fontWeight: 600, fontSize: 46, lineHeight: 1.22, color: C.white, textShadow: SHADOW, opacity: ramp(f, LAST + 8, LAST + 15) }}>The recipe came from iEatz Healthy.<br />Free on iOS and Android.</div>}
    </Plate>
  );
};
