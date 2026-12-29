// "The spinach had a deadline." 12 seconds, drawn and animated in code. No camera footage.
// One location: the inside of a fridge. The door closing and opening is the cut, and each cut jumps
// a few days. The only photographs are the three recipe photos, which are the iEatz app's own.
import React, { useMemo } from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame, spring } from 'remotion';
import { C, F, clamp, lerp, ramp, easeIn, easeInOut, rng, mix, Grain, Vignette, Mark, Headline } from './kit.jsx';

export const FPS = 30;
export const TOTAL = 390;
const PANEL = 660;            // the freezer door: the surface the type sits on
const CUT1 = 56, CUT2 = 118;  // door cuts: Jan 1 -> Jan 4 -> Jan 9
const REWIND = 186, RECEIPT = 202, PAYOFF = 244, CLOSE = 324;

// ---------- props on the shelf ----------
const Shelf = ({ y }) => (
  <g>
    <rect x="34" y={y} width="1012" height="16" rx="4" fill="#BFE0EA" opacity="0.92" />
    <rect x="34" y={y} width="1012" height="4" rx="2" fill="#FFFFFF" opacity="0.9" />
    <rect x="34" y={y + 16} width="1012" height="26" fill="url(#shelfShadow)" />
  </g>
);

const Milk = () => (
  <g transform="translate(92,1030)">
    <path d="M0 80 L96 0 L192 80 L192 410 L0 410 Z" fill="#FBFCFD" />
    <path d="M96 0 L192 80 L192 410 L150 410 L150 96 Z" fill="#DCE6EC" />
    <path d="M0 80 L96 0 L120 0 L24 80 Z" fill="#EEF3F6" />
    <rect x="0" y="200" width="150" height="110" fill="#2E6FB8" />
    <rect x="150" y="200" width="42" height="110" fill="#245A96" />
    <text x="75" y="268" textAnchor="middle" fontFamily={F.sans} fontWeight="600" fontSize="44" fill="#fff">MILK</text>
    <rect x="62" y="8" width="52" height="20" rx="6" fill="#2E6FB8" />
  </g>
);

const Jar = () => (
  <g transform="translate(806,1150)">
    <rect x="14" y="0" width="132" height="40" rx="8" fill="#D8B24A" />
    <rect x="14" y="26" width="132" height="14" fill="#B8933A" />
    <rect x="0" y="36" width="160" height="254" rx="26" fill="#DDEFD9" opacity="0.92" />
    <rect x="0" y="36" width="160" height="254" rx="26" fill="#7DAF5A" opacity="0.35" />
    {[[40, 110, 12], [92, 150, -8], [58, 215, 6], [116, 230, -14], [118, 96, 10]].map(([x, y, r], i) => (
      <ellipse key={i} cx={x} cy={y} rx="20" ry="44" fill="#5E8F3D" transform={`rotate(${r} ${x} ${y})`} />
    ))}
    <rect x="16" y="56" width="18" height="200" rx="9" fill="#fff" opacity="0.5" />
  </g>
);

const Lemon = () => (
  <g transform="translate(742,1396)">
    <ellipse cx="0" cy="0" rx="48" ry="40" fill="#F2CD3C" />
    <ellipse cx="-12" cy="-12" rx="18" ry="10" fill="#FBE480" opacity="0.8" />
    <ellipse cx="46" cy="2" rx="8" ry="7" fill="#E0B92F" />
  </g>
);

// Things on the upper shelf: small, a little soft, there for depth.
const UpperShelf = () => (
  <g filter="url(#soft)">
    <g transform="translate(120,812)"><rect width="190" height="92" rx="16" fill="#F3E9C8" /><rect y="58" width="190" height="34" rx="10" fill="#E3D29A" /></g>
    {[352, 452].map((x) => (<g key={x} transform={`translate(${x},806)`}><path d="M6 0 L84 0 L74 98 L16 98 Z" fill="#FFFFFF" /><rect x="0" y="-8" width="90" height="14" rx="6" fill="#E46A6A" /></g>))}
    <g transform="translate(700,770)"><rect x="12" y="0" width="86" height="26" rx="6" fill="#9A2B2B" /><rect x="0" y="22" width="110" height="112" rx="18" fill="#C8343A" /><rect x="22" y="56" width="66" height="46" rx="8" fill="#F6EFE2" /></g>
    <g transform="translate(872,716)"><rect x="24" y="0" width="34" height="44" rx="8" fill="#F1F1EC" /><path d="M10 44 L72 44 L82 188 L0 188 Z" fill="#B3261E" /><rect x="14" y="92" width="54" height="58" rx="8" fill="#F8F2DE" /></g>
  </g>
);

const Drawer = () => (
  <g>
    <rect x="34" y="1486" width="1012" height="450" rx="18" fill="#DCEBF0" opacity="0.55" />
    <g filter="url(#softer)" opacity="0.8">
      <ellipse cx="270" cy="1700" rx="150" ry="110" fill="#8FC46B" />
      <ellipse cx="430" cy="1740" rx="110" ry="90" fill="#A9D67E" />
      <rect x="610" y="1660" width="300" height="56" rx="28" fill="#F08A3C" transform="rotate(-8 760 1688)" />
      <rect x="640" y="1730" width="280" height="52" rx="26" fill="#F29A4A" transform="rotate(5 780 1756)" />
    </g>
    <rect x="34" y="1486" width="1012" height="450" rx="18" fill="url(#drawerGlass)" />
    <rect x="330" y="1516" width="420" height="30" rx="15" fill="#F7FBFC" />
    <rect x="330" y="1538" width="420" height="8" rx="4" fill="#B9CCD3" />
  </g>
);

// ---------- the hero: a bag of spinach that can wilt ----------
const LEAF = (s) => `M0 ${-s} C ${s * 0.95} ${-s * 0.62} ${s * 0.82} ${s * 0.72} 0 ${s} C ${-s * 0.82} ${s * 0.72} ${-s * 0.95} ${-s * 0.62} 0 ${-s} Z`;
const FRESH = ['#2F8F46', '#3BA657', '#267A3B', '#4DB868', '#318C4A'];
const DEAD = ['#5E5A22', '#6F6A2C', '#4A4520', '#7A6F33', '#57501F'];

const Spinach = ({ f, frame }) => {
  const leaves = useMemo(() => {
    const r = rng(7);
    // a jittered grid, so the bag is full edge to edge on the first day
    return Array.from({ length: 96 }, (_, i) => ({
      x: 44 + (i % 8) * 49 + (r() - 0.5) * 44, y: 84 + Math.floor(i / 8) * 27 + (r() - 0.5) * 30, rot: r() * 360, s: 40 + r() * 24, c: Math.floor(r() * 5), droop: (r() - 0.5) * 70, sink: 0.25 + r() * 0.75, i,
    })).sort((a, b) => a.s - b.s);
  }, []);
  const sy = 0.72 + 0.28 * f;                 // the bag slumps as it goes
  const breathe = Math.sin(frame / 9) * 0.006 * f;
  return (
    <g transform={`translate(325,1010)`}>
      <ellipse cx="215" cy="432" rx={200 + (1 - f) * 30} ry="16" fill="#27404A" opacity="0.28" />
      <ellipse cx="230" cy="434" rx={150 * (1 - f)} ry={10 * (1 - f)} fill="#5A4A1E" opacity={0.6 * (1 - f)} />
      <g transform={`translate(0 ${430 * (1 - sy)}) scale(${1 + breathe} ${sy}) skewX(${-5 * (1 - f)})`}>
        <path id="bag" d="M40 62 Q215 34 390 62 Q424 216 402 398 Q215 432 28 398 Q6 216 40 62 Z" fill="#F4FAF7" opacity="0.5" />
        <g clipPath="url(#bagClip)">
          {leaves.map((l) => (
            <g key={l.i} transform={`translate(${l.x} ${l.y + (1 - f) * 60 * l.sink}) rotate(${l.rot + (1 - f) * l.droop})`}>
              <path d={LEAF(l.s)} fill={mix(FRESH[l.c], DEAD[l.c], 1 - f)} />
              <path d={`M0 ${-l.s * 0.8} L0 ${l.s * 0.9}`} stroke={mix('#8FD79F', '#8B8442', 1 - f)} strokeWidth="2.4" opacity="0.7" />
            </g>
          ))}
          <rect x="0" y="0" width="430" height="440" fill="#3A3312" opacity={0.22 * (1 - f)} />
        </g>
        <path d="M40 62 Q215 34 390 62 Q424 216 402 398 Q215 432 28 398 Q6 216 40 62 Z" fill="url(#bagSheen)" />
        <path d="M40 62 Q215 34 390 62 Q424 216 402 398 Q215 432 28 398 Q6 216 40 62 Z" fill="none" stroke="#FFFFFF" strokeWidth="3" opacity="0.7" />
        <path d="M70 96 Q52 220 70 360" stroke="#fff" strokeWidth="14" strokeLinecap="round" opacity="0.5" fill="none" />
        <rect x="58" y="22" width="314" height="40" rx="8" fill="#EAF4EF" />
        {Array.from({ length: 15 }, (_, i) => <rect key={i} x={70 + i * 20} y="26" width="4" height="32" fill="#C9DAD2" />)}
        <g transform="translate(217 170) scale(1.38) rotate(-3) translate(-217 -288)">
          <rect x="110" y="232" width="214" height="112" rx="12" fill="#FFFFFF" />
          <rect x="110" y="232" width="214" height="34" rx="12" fill={C.green} /><rect x="110" y="252" width="214" height="14" fill={C.green} />
          <text x="217" y="258" textAnchor="middle" fontFamily={F.mono} fontWeight="500" fontSize="21" fill="#fff" letterSpacing="1">BABY SPINACH</text>
          <text x="217" y="300" textAnchor="middle" fontFamily={F.mono} fontWeight="500" fontSize="19" fill="#5C625E">BEST BY</text>
          <text x="217" y="332" textAnchor="middle" fontFamily={F.mono} fontWeight="500" fontSize="27" fill={f < 0.3 ? C.tomato : C.ink}>JAN 5</text>
        </g>
      </g>
    </g>
  );
};

// A smell you can see, for the last day.
const Stink = ({ frame, on }) => on <= 0 ? null : (
  <g opacity={0.85 * on} fill="none" stroke="#6E7F1F" strokeWidth="10" strokeLinecap="round">
    {[0, 1, 2].map((i) => {
      const x = 440 + i * 100, rise = ((frame * 2.2 + i * 40) % 150);
      const y0 = 1070 - rise, w = Math.sin((frame + i * 20) / 7) * 14;
      return <path key={i} opacity={1 - rise / 150} d={`M${x} ${y0} q ${16 + w} -22 0 -44 q ${-16 - w} -22 0 -44`} />;
    })}
  </g>
);
const Fly = ({ frame, on }) => {
  if (on <= 0) return null;
  const a = frame / 5.2, x = 560 + Math.cos(a) * 190 + Math.sin(a * 2.3) * 40, y = 1120 + Math.sin(a * 1.4) * 90;
  const flap = Math.abs(Math.sin(frame * 2.4));
  return (
    <g transform={`translate(${x} ${y}) scale(2)`} opacity={on}>
      <ellipse cx="-7" cy="-7" rx={10 * flap + 3} ry="6" fill="#DDE7EA" opacity="0.8" />
      <ellipse cx="7" cy="-7" rx={10 * flap + 3} ry="6" fill="#DDE7EA" opacity="0.8" />
      <ellipse cx="0" cy="0" rx="8" ry="6" fill="#1B1F1D" />
    </g>
  );
};

// Takeout arrives and takes the front of the shelf.
const PizzaBox = ({ x, y, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`}>
    <rect x="0" y="0" width="372" height="66" rx="6" fill="#C99F63" />
    <rect x="0" y="0" width="372" height="12" rx="6" fill="#DDB57A" />
    <rect x="0" y="52" width="372" height="14" rx="6" fill="#A8824D" />
    <ellipse cx="300" cy="36" rx="30" ry="12" fill="#A77B3F" opacity="0.6" />
    <text x="36" y="45" fontFamily={F.sans} fontWeight="600" fontSize="27" fill="#7A2A1E" letterSpacing="3">HOT PIZZA</text>
  </g>
);
const Pail = ({ x, y }) => (
  <g transform={`translate(${x} ${y})`}>
    <path d="M30 4 Q95 -60 160 4" fill="none" stroke="#8B9499" strokeWidth="5" />
    <path d="M0 0 L190 0 L162 214 L28 214 Z" fill="#FBFAF6" />
    <path d="M150 0 L190 0 L162 214 L140 214 Z" fill="#E4E2DA" />
    <path d="M-8 0 L198 0 L190 22 L0 22 Z" fill="#F1EFE8" />
    <text x="92" y="128" textAnchor="middle" fontFamily={F.serif} fontStyle="italic" fontSize="36" fill={C.tomato}>thank you</text>
    <path d="M58 148 L126 148" stroke={C.tomato} strokeWidth="3" />
  </g>
);

// ---------- the note on the freezer door ----------
const Note = ({ text, frame, at, flip = 0, late = false }) => {
  const p = spring({ frame: frame - at, fps: FPS, config: { damping: 11, stiffness: 190, mass: 0.7 } });
  return (
    <div style={{ position: 'absolute', left: 84, top: 268, width: 236, height: 150, transform: `rotate(${-5 + (1 - p) * 14}deg) scale(${0.6 + 0.4 * p}) scaleY(${Math.abs(Math.cos(flip * Math.PI))})`, transformOrigin: '50% 0%', opacity: clamp(p * 3) }}>
      <div style={{ position: 'absolute', inset: 0, background: late ? '#F0C96A' : '#F6D56A', boxShadow: '0 14px 26px rgba(0,0,0,0.45)', borderRadius: 3 }} />
      <div style={{ position: 'absolute', left: 78, top: -16, width: 84, height: 34, background: 'rgba(245,242,234,0.72)', transform: 'rotate(3deg)' }} />
      <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: F.marker, fontSize: 68, whiteSpace: 'nowrap', color: late ? C.tomato : C.ink, letterSpacing: '0.01em' }}>{text}</div>
    </div>
  );
};

// The one thing the person does differently: the grocery receipt goes into iEatz.
const ITEMS = ['BABY SPINACH', 'WHOLE MILK', 'DILL PICKLES', 'LEMONS'];
const Receipt = ({ frame }) => {
  const p = spring({ frame: frame - RECEIPT, fps: FPS, config: { damping: 15, stiffness: 130 } });
  const gone = ramp(frame, PAYOFF - 8, PAYOFF + 2, easeIn);
  const tick = ramp(frame, RECEIPT + 14, RECEIPT + 22);
  return (
    <div style={{ position: 'absolute', left: 250, top: 700, width: 580, transform: `translateY(${(1 - p) * -640 - gone * 700}px) rotate(${-2 + (1 - p) * 4}deg)`, filter: 'drop-shadow(0 30px 40px rgba(6,20,12,0.45))' }}>
      <div style={{ background: '#FDFCF8', padding: '44px 46px 56px', clipPath: 'polygon(0 0,100% 0,100% 96%,95% 100%,90% 96%,85% 100%,80% 96%,75% 100%,70% 96%,65% 100%,60% 96%,55% 100%,50% 96%,45% 100%,40% 96%,35% 100%,30% 96%,25% 100%,20% 96%,15% 100%,10% 96%,5% 100%,0 96%)' }}>
        <div style={{ fontFamily: F.mono, fontWeight: 500, fontSize: 30, letterSpacing: '0.12em', color: '#5C625E', textAlign: 'center' }}>GROCERY RECEIPT</div>
        <div style={{ borderTop: '3px dashed #C8CDCA', margin: '26px 0 14px' }} />
        {ITEMS.map((it, i) => (
          <div key={it} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontFamily: F.mono, fontWeight: 500, fontSize: 38, color: C.ink, padding: '14px 14px', margin: '6px -14px', borderRadius: 12, background: i === 0 ? `rgba(159,228,179,${0.75 * tick})` : 'transparent' }}>
            <span>{it}</span>
            {i === 0 && <svg width="44" height="44" viewBox="0 0 44 44" style={{ opacity: tick, transform: `scale(${0.4 + 0.6 * tick})` }}><circle cx="22" cy="22" r="22" fill={C.green} /><path d="M11 23 L19 31 L33 15" fill="none" stroke="#fff" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" /></svg>}
          </div>
        ))}
      </div>
    </div>
  );
};

const RECIPES = [
  { photo: 'app/app-recipe-spinach-quesadilla.jpg', name: 'Cheesy Spinach and Tomato Quesadilla', meta: '20 min · about 410 cal' },
  { photo: 'app/app-recipe-turkey-wrap.jpg', name: 'Spinach and Turkey Wrap with Yogurt Dressing', meta: '20 min · about 320 cal' },
  { photo: 'app/app-recipe-stuffed-bell-peppers.jpg', name: 'Spinach & Cheese Stuffed Bell Peppers', meta: '35 min · about 320 cal' },
];
const Card = ({ r, i, frame, narrow }) => {
  const p = spring({ frame: frame - (PAYOFF + 4 + i * 7), fps: FPS, config: { damping: 13, stiffness: 150, mass: 0.8 } });
  return (
    <div style={{ position: 'absolute', left: 64, top: 742 + i * 232, width: narrow ? 868 : 952, height: 208, borderRadius: 30, background: '#FFFFFF', boxShadow: '0 26px 60px rgba(6,20,12,0.38)', display: 'flex', alignItems: 'center', gap: 34, padding: 22, transform: `translateY(${(1 - p) * 190}px) rotate(${(1 - p) * (i % 2 ? 3 : -3)}deg)`, opacity: clamp(p * 2.2) }}>
      <Img src={staticFile(r.photo)} style={{ width: 268, height: 164, objectFit: 'cover', borderRadius: 20, flex: 'none' }} />
      <div>
        <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 40, lineHeight: 1.1, letterSpacing: '-0.01em', color: C.ink, textWrap: 'balance' }}>{r.name}</div>
        <div style={{ fontFamily: F.mono, fontWeight: 500, fontSize: 30, color: C.green, marginTop: 12 }}>{r.meta}</div>
      </div>
    </div>
  );
};

// ---------- the film ----------
// tiktok: keeps the recipe cards clear of the right 140 px, where TikTok's buttons sit.
export const SpinachDeadline = ({ tiktok = false }) => {
  const frame = useCurrentFrame();

  // Which day the fridge is on. The state changes while the door is shut.
  const day = frame < CUT1 ? 0 : frame < CUT2 ? 1 : frame < REWIND ? 2 : 3;
  const rewind = ramp(frame, REWIND, RECEIPT - 2, easeInOut);     // 0 -> 1: January runs backwards
  const fresh = day === 0 ? 1 : day === 1 ? lerp(0.66, 0.56, ramp(frame, CUT1, CUT2)) : day === 2 ? lerp(0.16, 0.04, ramp(frame, CUT2, REWIND)) : lerp(0.04, 1, rewind);

  // The door: 1 is shut. It shuts on each cut and for good at the end.
  const doorAt = (b) => (frame < b ? ramp(frame, b - 6, b, easeIn) : 1 - ramp(frame, b, b + 8));
  let door = frame < 8 ? 0.28 * (1 - ramp(frame, 0, 8)) : 0;
  if (frame > CUT1 - 7 && frame < CUT1 + 9) door = doorAt(CUT1);
  if (frame > CUT2 - 7 && frame < CUT2 + 9) door = doorAt(CUT2);
  if (frame >= CLOSE - 1) door = ramp(frame, CLOSE, CLOSE + 9, easeInOut);
  const ended = frame >= CLOSE + 9;

  // The bulb stutters on after every opening and never quite recovers on the last day.
  const since = frame < CUT1 ? frame : frame < CUT2 ? frame - CUT1 : frame - CUT2;
  const stutter = frame < CUT1 ? 1 : since < 9 ? [0.25, 0.9, 0.45, 1.12, 0.8, 1.06, 1, 1, 1][since] : 1;
  const sick = day === 2 ? 0.84 + Math.sin(frame / 2.3) * 0.05 : 1;
  const light = stutter * sick * (day === 3 ? lerp(sick, 1.04, rewind) : 1);

  // Camera: a slow push toward the spinach in every shot, and a shudder while time rewinds.
  const shotStart = [0, CUT1, CUT2, REWIND][day], shotEnd = [CUT1, CUT2, REWIND, CLOSE][day];
  const push = 1 + 0.05 * ramp(frame, shotStart, shotEnd, (t) => t);
  const shake = day === 3 && rewind > 0 && rewind < 1 ? Math.sin(frame * 2.7) * 9 * Math.sin(rewind * Math.PI) : 0;
  const cam = (k) => `translate(${540 + shake} 1210) scale(${1 + (push - 1) * k}) translate(-540 -1210)`;

  // Takeout: slides in on Jan 4, stacks up by Jan 9, leaves when January rewinds.
  const tIn = day === 1 ? spring({ frame: frame - CUT1 - 6, fps: FPS, config: { damping: 14, stiffness: 120 } }) : day >= 2 ? 1 : 0;
  const tOut = day === 3 ? rewind : 0;
  const showTakeout = day >= 1 && tOut < 1;
  const pushedBack = day === 0 ? 0 : day === 3 ? 1 - rewind : 1;

  const payoff = ramp(frame, PAYOFF, PAYOFF + 14);
  const notes = ['JAN 1', 'JAN 4', 'JAN 9', 'JAN 1'];
  const noteFlip = day === 3 ? clamp(rewind * 2) : 0;          // the note flips over as time runs back
  const noteText = day === 3 ? (rewind < 0.25 ? 'JAN 9' : 'JAN 1') : notes[day];
  const noteAt = [-30, CUT1 + 3, CUT2 + 3, -100][day];

  const dim = 1 - payoff * 0.5;
  const receiptIn = day === 3 ? ramp(frame, RECEIPT, RECEIPT + 10) * (1 - payoff) : 0;

  return (
    <AbsoluteFill style={{ background: '#05090A' }}>
      {/* the open compartment */}
      <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{ position: 'absolute', inset: 0, filter: payoff > 0 || receiptIn > 0 ? `blur(${payoff * 9 + receiptIn * 6}px) brightness(${dim - receiptIn * 0.22})` : undefined }}>
        <defs>
          <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={mix('#F6FAFB', '#EEF2DE', day === 2 ? 1 : 0)} /><stop offset="1" stopColor="#C2D2D9" /></linearGradient>
          <linearGradient id="side" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#8FA5AE" /><stop offset="1" stopColor="#C9D8DE" /></linearGradient>
          <radialGradient id="bulb" cx="540" cy="700" r="820" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor={day === 2 ? '#F4FFD8' : '#FFFBEA'} stopOpacity="0.95" /><stop offset="0.45" stopColor="#FFFFFF" stopOpacity="0.28" /><stop offset="1" stopColor="#FFFFFF" stopOpacity="0" /></radialGradient>
          <linearGradient id="shelfShadow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3E5560" stopOpacity="0.28" /><stop offset="1" stopColor="#3E5560" stopOpacity="0" /></linearGradient>
          <linearGradient id="drawerGlass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#FFFFFF" stopOpacity="0.55" /><stop offset="0.4" stopColor="#FFFFFF" stopOpacity="0.12" /><stop offset="1" stopColor="#9FB6BF" stopOpacity="0.3" /></linearGradient>
          <linearGradient id="bagSheen" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#FFFFFF" stopOpacity="0.42" /><stop offset="0.35" stopColor="#FFFFFF" stopOpacity="0.04" /><stop offset="0.8" stopColor="#FFFFFF" stopOpacity="0.14" /><stop offset="1" stopColor="#B9D6C6" stopOpacity="0.3" /></linearGradient>
          <linearGradient id="falloff" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#0B2530" stopOpacity="0" /><stop offset="0.55" stopColor="#0B2530" stopOpacity="0.06" /><stop offset="1" stopColor="#0B2530" stopOpacity="0.5" /></linearGradient>
          <clipPath id="bagClip"><path d="M40 62 Q215 34 390 62 Q424 216 402 398 Q215 432 28 398 Q6 216 40 62 Z" /></clipPath>
          <filter id="soft"><feGaussianBlur stdDeviation="1.4" /></filter>
          <filter id="softer"><feGaussianBlur stdDeviation="9" /></filter>
          <filter id="front"><feGaussianBlur stdDeviation="5" /></filter>
          <linearGradient id="doorSteel" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#165A36" /><stop offset="0.5" stopColor="#0E4A2A" /><stop offset="1" stopColor="#0A3A21" /></linearGradient>
        </defs>

        <g transform={cam(0.5)}>
          <rect x="-40" y="600" width="1160" height="1400" fill="url(#wall)" />
          {Array.from({ length: 9 }, (_, i) => <rect key={i} x={110 + i * 108} y="640" width="3" height="1300" fill="#AFC2CA" opacity="0.35" />)}
          <path d="M-40 600 L60 660 L60 1960 L-40 1960 Z" fill="url(#side)" />
          <path d="M1120 600 L1020 660 L1020 1960 L1120 1960 Z" fill="url(#side)" opacity="0.9" />
          <rect x="430" y="668" width="220" height="26" rx="10" fill="#FFFDF2" />
        </g>
        <g transform={cam(0.75)}>
          <UpperShelf /><Shelf y={905} />
        </g>
        <g transform={cam(1)}>
          <Shelf y={1440} />
          <ellipse cx="190" cy="1442" rx="120" ry="12" fill="#27404A" opacity="0.3" /><ellipse cx="886" cy="1442" rx="100" ry="11" fill="#27404A" opacity="0.3" />
          <Milk /><Jar /><Lemon />
          <g transform={`translate(${30 * pushedBack} ${-12 * pushedBack}) translate(540 1440) scale(${1 - 0.07 * pushedBack}) translate(-540 -1440)`}>
            <Spinach f={fresh} frame={frame} />
          </g>
          <Stink frame={frame} on={day === 2 ? ramp(frame, CUT2 + 10, CUT2 + 30) : day === 3 ? 1 - clamp(rewind * 3) : 0} />
          {showTakeout && (
            <g>
              <g transform={`translate(${-640 * (1 - tIn) - 700 * tOut} 0)`}>
                <PizzaBox x={22} y={1374} rot={-1} />
                {day >= 2 && <PizzaBox x={38} y={1308} rot={1.5} />}
              </g>
              <g transform={`translate(${520 * (1 - tIn) + 640 * tOut} 0)`}>
                <Pail x={668} y={1226} />
              </g>
            </g>
          )}
          <Fly frame={frame} on={day === 2 ? ramp(frame, CUT2 + 14, CUT2 + 24) : 0} />
          <Drawer />
        </g>
        {/* door shelf in the foreground: out of focus, moves most */}
        <g transform={cam(2.2)} filter="url(#front)">
          <rect x="1000" y="1040" width="140" height="420" rx="20" fill="#E9F1F4" />
          <rect x="1016" y="900" width="70" height="200" rx="22" fill="#3C8A52" /><rect x="1036" y="850" width="30" height="64" rx="8" fill="#2B6B3E" />
          <rect x="-70" y="1180" width="130" height="330" rx="20" fill="#E9F1F4" />
          <rect x="-34" y="1050" width="64" height="180" rx="20" fill="#C9412B" />
        </g>

        {/* light, then dark */}
        <rect x="0" y="600" width="1080" height="1320" fill="url(#bulb)" opacity={clamp(light, 0, 1.2) * 0.55} style={{ mixBlendMode: 'screen' }} />
        <rect x="0" y="600" width="1080" height="1320" fill="url(#falloff)" />
        <rect x="0" y="600" width="1080" height="1320" fill="#06100C" opacity={clamp(1 - light, 0, 1) * 0.78 + (day === 2 ? 0.1 : 0)} />
      </svg>

      {day === 3 && frame >= RECEIPT && frame < PAYOFF + 4 && <Receipt frame={frame} />}

      {/* the three recipes, with the app's own photos */}
      {payoff > 0 && !ended && (
        <AbsoluteFill style={{ opacity: 1 - ramp(frame, CLOSE - 2, CLOSE + 4) }}>
          {RECIPES.map((r, i) => <Card key={i} r={r} i={i} frame={frame} narrow={tiktok} />)}
          <div style={{ position: 'absolute', left: 64, top: 1452, padding: '12px 22px', borderRadius: 999, background: 'rgba(6,20,12,0.72)', fontFamily: F.sans, fontWeight: 500, fontSize: 27, color: C.paper, opacity: ramp(frame, PAYOFF + 26, PAYOFF + 36) }}>
            Recipes from the iEatz app. Calories are estimates.
          </div>
        </AbsoluteFill>
      )}

      {/* the door swings shut from the hinge on the right */}
      {door > 0 && (
        <svg width="1080" height="1920" style={{ position: 'absolute', inset: 0 }}>
          <defs>
            <linearGradient id="doorG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#1B6B41" /><stop offset="0.55" stopColor="#0E4A2A" /><stop offset="1" stopColor="#08311B" /></linearGradient>
            <linearGradient id="edge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#000" stopOpacity="0" /><stop offset="1" stopColor="#000" stopOpacity="0.55" /></linearGradient>
          </defs>
          <rect x={1080 - 1080 * door - 90} y={PANEL} width="90" height={1920 - PANEL} fill="url(#edge)" />
          <rect x={1080 - 1080 * door} y={PANEL} width={1080 * door + 2} height={1920 - PANEL} fill="url(#doorG)" />
          <rect x={1080 - 1080 * door} y={PANEL} width="10" height={1920 - PANEL} fill="#2C8A57" />
          {door > 0.98 && <rect x="70" y="1050" width="26" height="420" rx="13" fill="#0A3A21" />}
          {door > 0.98 && <rect x="76" y="1056" width="8" height="408" rx="4" fill="#2C8A57" opacity="0.8" />}
        </svg>
      )}

      {/* the freezer door: where the words live */}
      <div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: PANEL, background: 'linear-gradient(180deg,#0B1711 0%,#11241A 70%,#0D1C14 100%)' }}>
        <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: 16, background: 'linear-gradient(180deg,#050B08,#1C2E24)' }} />
        <div style={{ position: 'absolute', right: 70, top: 300, width: 26, height: 280, borderRadius: 13, background: 'linear-gradient(90deg,#2E4A3B,#16281E)' }} />
      </div>
      {!ended && <Note text={noteText} frame={frame} at={noteAt} flip={noteFlip} late={noteText === 'JAN 9'} />}
      <div style={{ position: 'absolute', left: 84, top: 448, width: 920 }}>
        {day === 0 && <Headline frame={frame} at={-30} out={CUT1 - 7} lines={[[{ text: '“Eat healthier,”' }], [{ text: 'you said.', em: true }]]} />}
        {day === 1 && <Headline frame={frame} at={CUT1 + 8} out={CUT2 - 7} lines={[[{ text: 'Takeout got' }], [{ text: 'there first.', em: true }]]} />}
        {day === 2 && <Headline frame={frame} at={CUT2 + 8} out={REWIND - 4} lines={[[{ text: 'The spinach had' }], [{ text: 'a deadline.', em: true }]]} />}
        {day === 3 && frame < PAYOFF - 2 && <Headline frame={frame} at={RECEIPT - 2} out={PAYOFF - 9} lines={[[{ text: 'This time, the receipt' }], [{ text: 'goes into iEatz.', em: true }]]} style={{ fontSize: 86 }} />}
        {day === 3 && frame >= PAYOFF - 2 && !ended && <Headline frame={frame} at={PAYOFF} out={CLOSE - 4} lines={[[{ text: 'iEatz has three recipes' }], [{ text: 'for that spinach.', em: true }]]} style={{ fontSize: 86 }} />}
      </div>

      {/* end card: the closed door */}
      {frame >= CLOSE + 4 && (
        <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'flex-start' }}>
          <div style={{ position: 'absolute', top: 860, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: ramp(frame, CLOSE + 6, CLOSE + 16), transform: `translateY(${(1 - ramp(frame, CLOSE + 6, CLOSE + 18)) * 30}px)` }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 22 }}>
              <Mark width={64} />
              <span style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 52, letterSpacing: '-0.01em', color: C.paper }}>iEatz Healthy</span>
            </div>
            <div style={{ fontFamily: F.serif, fontSize: 84, lineHeight: 1.0, letterSpacing: '-0.015em', color: C.paper, textAlign: 'center', marginTop: 56 }}>
              Add what you bought.<br /><span style={{ fontStyle: 'italic', color: C.mint }}>It writes the dinners.</span>
            </div>
            <div style={{ fontFamily: F.sans, fontWeight: 500, fontSize: 34, color: C.pale, marginTop: 44 }}>Free on iOS and Android.</div>
          </div>
        </AbsoluteFill>
      )}

      <Vignette strength={0.5} />
      <Grain frame={frame} />
    </AbsoluteFill>
  );
};
