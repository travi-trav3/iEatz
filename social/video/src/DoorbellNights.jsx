// "Day 8 of 'cooking more.'" 13 seconds. A front door at night, one held shot.
// Structure: the film is scored like sheet music. Every delivery is the same note on a staff.
// The eighth night is a rest. The app's answer is one dish, seen through the window, and the
// sign-off is the doormat.
import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame, spring } from 'remotion';
import { C, F, clamp, lerp, ramp, easeIn, easeInOut, Grain, Vignette, Mark, Headline } from './kit.jsx';
import { Bag } from './Storyboards.jsx';

export const DB_TOTAL = 390;
export const RINGS = [4, 50, 82, 108, 130, 148, 164];   // seven nights, getting faster
export const BLINK = 176, REST = 196, WARM = 214, VIEW = 250, SIGN = 340;
const FPS = 30;
const GROUND = 1540;
const PILE = [[540, 0, 1, 0], [420, 4, 1, -4], [660, 6, 0.98, 5], [480, -96, 0.92, -7], [610, -92, 0.9, 6], [545, -186, 0.86, 2], [700, -150, 0.8, 12]];
const SLOT = (i) => 190 + i * 104;

export const DoorbellNights = () => {
  const frame = useCurrentFrame();
  const nights = RINGS.filter((r) => frame >= r).length;
  const lastRing = nights ? RINGS[nights - 1] : -100;
  const ringing = frame - lastRing < 14 && frame < BLINK ? 1 - (frame - lastRing) / 14 : 0;
  const dark = frame >= BLINK && frame < BLINK + 10 ? Math.sin(((frame - BLINK) / 10) * Math.PI) : 0;   // the porch light blinks: a night passes
  const cleared = frame >= BLINK + 5;
  const warm = ramp(frame, WARM, WARM + 18, easeInOut);
  const view = spring({ frame: frame - VIEW, fps: FPS, config: { damping: 16, stiffness: 90 } });
  const sign = spring({ frame: frame - SIGN, fps: FPS, config: { damping: 15, stiffness: 120 } });
  const off = ramp(frame, 384, 388);
  // the window grows into a view of the table inside
  const wx = lerp(64, 96, view), wy = lerp(900, 726, view), ww = lerp(232, 888, view), wh = lerp(360, 480, view);

  return (
    <AbsoluteFill style={{ background: '#081210' }}>
      <svg width="1080" height="1920" style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <radialGradient id="dlamp" cx="850" cy="880" r="640" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#FFE7A8" stopOpacity="0.8" /><stop offset="0.5" stopColor="#FFD27A" stopOpacity="0.16" /><stop offset="1" stopColor="#FFD27A" stopOpacity="0" /></radialGradient>
          <radialGradient id="dwin" cx="180" cy="1080" r="460" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#FFD98A" stopOpacity="0.7" /><stop offset="1" stopColor="#000" stopOpacity="0" /></radialGradient>
        </defs>
        <rect width="1080" height="1920" fill="#15302A" />
        {Array.from({ length: 13 }, (_, i) => <rect key={i} x="0" y={700 + i * 72} width="1080" height="4" fill="#0E221D" />)}
        <rect x="0" y={GROUND} width="1080" height={1920 - GROUND} fill="#0B1512" /><rect x="0" y={GROUND - 10} width="1080" height="16" fill="#23463C" />
        {/* the window, before it opens up */}
        <g opacity={1 - clamp(view * 2.5)}>
        <rect x="64" y="900" width="232" height="360" rx="8" fill="#EDE7D6" />
        <rect x="82" y="918" width="196" height="324" fill={`rgb(${Math.round(lerp(51, 246, warm))},${Math.round(lerp(80, 200, warm))},${Math.round(lerp(110, 96, warm))})`} />
        <rect x="176" y="918" width="8" height="324" fill="#EDE7D6" /><rect x="82" y="1076" width="196" height="8" fill="#EDE7D6" />
        </g>
        {warm > 0.2 && [0, 1, 2].map((i) => { const rise = (frame * 1.6 + i * 26) % 70; return <path key={i} opacity={(1 - rise / 70) * warm * 0.9} d={`M${130 + i * 34} ${1150 - rise} q 14 -20 0 -40 q -14 -20 0 -40`} fill="none" stroke="#FFF6DC" strokeWidth="6" strokeLinecap="round" />; })}
        {/* the door */}
        <rect x="312" y="742" width="456" height={GROUND - 742} rx="10" fill="#EDE7D6" /><rect x="336" y="766" width="408" height={GROUND - 766} fill="#B5532F" />
        {[[362, 800, 356, 260], [362, 1090, 164, 230], [554, 1090, 164, 230], [362, 1350, 356, 170]].map(([x, y, w, h], i) => <rect key={i} x={x} y={y} width={w} height={h} rx="8" fill="none" stroke="#8E3D20" strokeWidth="10" />)}
        <circle cx="704" cy="1230" r="20" fill="#E4A93C" /><circle cx="698" cy="1224" r="7" fill="#F6D98A" />
        {/* porch lamp and the bell */}
        <rect x="826" y="830" width="48" height="96" rx="10" fill="#1C2B26" /><rect x="834" y="842" width="32" height="64" rx="6" fill="#FFE7A8" opacity={1 - dark - off} />
        <rect x="806" y="1190" width="44" height="72" rx="12" fill="#1C2B26" /><circle cx="828" cy="1226" r={12 + ringing * 4} fill={ringing > 0 ? '#FFD27A' : '#5C6A64'} />
        {ringing > 0 && [28, 50, 72].map((r) => <path key={r} d={`M${828 + r * 0.7} ${1226 - r * 0.7} A ${r} ${r} 0 0 1 ${828 + r * 0.7} ${1226 + r * 0.7}`} fill="none" stroke="#FFD27A" strokeWidth="6" strokeLinecap="round" opacity={ringing * (1 - r / 120)} />)}
        <rect width="1080" height="1920" fill="url(#dlamp)" opacity={1 - dark - off} /><rect width="1080" height="1920" fill="url(#dwin)" opacity={warm} />
        {/* the mat */}
        <rect x="250" y={GROUND - 122} width="580" height="118" rx="10" fill="#8A6A3A" />
        {sign < 0.05 && Array.from({ length: 10 }, (_, i) => <rect key={i} x={270 + i * 56} y={GROUND - 114} width="26" height="102" fill="#6E5229" />)}
        {/* bags pile up, one a night */}
        {!cleared && PILE.slice(0, nights).map(([x, dy, s, rot], i) => {
          const p = spring({ frame: frame - RINGS[i] - 9, fps: FPS, config: { damping: 11, stiffness: 190, mass: 0.6 } });
          return <g key={i} opacity={clamp(p * 4)}><Bag x={x} y={GROUND - 122 + dy - (1 - p) * 120} s={s * 0.92} rot={rot} /></g>;
        })}
        <rect width="1080" height="1920" fill="#040807" opacity={dark * 0.9 + off * 0.85} />
      </svg>

      {/* through the window: the dinner that got made */}
      {frame >= VIEW && (
        <div style={{ position: 'absolute', left: wx, top: wy, width: ww, height: wh, borderRadius: 10, background: '#EDE7D6', padding: lerp(18, 22, view), boxShadow: `0 0 ${120 * view}px rgba(255,205,120,${0.55 * view}), 0 30px 60px rgba(0,0,0,${0.5 * view})`, opacity: clamp(view * 3) }}>
          <div style={{ position: 'relative', width: '100%', height: '100%', overflow: 'hidden', background: '#F6C860' }}>
            <Img src={staticFile('app/app-recipe-turkey-wrap.jpg')} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', opacity: ramp(frame, VIEW + 6, VIEW + 22) }} />
            <div style={{ position: 'absolute', left: '50%', top: 0, width: 12, height: '100%', marginLeft: -6, background: '#EDE7D6' }} />
            <div style={{ position: 'absolute', top: '50%', left: 0, height: 12, width: '100%', marginTop: -6, background: '#EDE7D6' }} />
          </div>
        </div>
      )}
      {frame >= VIEW + 14 && (
        <div style={{ position: 'absolute', left: 96, top: 1206, width: 888, padding: '14px 28px', borderRadius: 8, background: 'linear-gradient(180deg,#E9BE5A,#C99632)', boxShadow: '0 14px 30px rgba(0,0,0,0.45), inset 0 2px 0 rgba(255,255,255,0.45)', opacity: ramp(frame, VIEW + 14, VIEW + 24), transform: `translateY(${(1 - ramp(frame, VIEW + 14, VIEW + 26)) * 24}px)` }}>
          <div style={{ fontFamily: F.serif, fontSize: 46, lineHeight: 1.05, color: '#2A1D06', whiteSpace: 'nowrap' }}>Spinach and Turkey Wrap with Yogurt Dressing</div>
          <div style={{ fontFamily: F.mono, fontWeight: 500, fontSize: 30, color: '#4A3408', marginTop: 4 }}>20 min · about 320 cal per serving</div>
          <div style={{ fontFamily: F.sans, fontWeight: 500, fontSize: 29, color: '#4A3408', marginTop: 2 }}>An iEatz recipe. Calories are estimates.</div>
        </div>
      )}
      {/* the mat signs off */}
      {frame >= SIGN && (
        <div style={{ position: 'absolute', left: 250, top: GROUND - 122, width: 580, height: 118, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 20, opacity: clamp(sign * 2) * (1 - off * 0.6), transform: `scale(${0.9 + 0.1 * sign})` }}>
          <Mark width={46} body="#F5F2EA" handle="#8A6A3A" />
          <div>
            <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 46, color: C.paper, lineHeight: 1 }}>iEatz Healthy</div>
            <div style={{ fontFamily: F.sans, fontWeight: 500, fontSize: 28, color: '#F2E6C8', marginTop: 6 }}>Free on iOS and Android.</div>
          </div>
        </div>
      )}

      {/* the score: one note per delivery, then a rest */}
      <div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 690, background: 'linear-gradient(180deg,#061010 0%,#0C201B 74%,rgba(12,32,27,0) 100%)' }} />
      <svg width="1080" height="700" style={{ position: 'absolute', left: 0, top: 0 }}>
        {[0, 1, 2, 3, 4].map((i) => <rect key={i} x="84" y={296 + i * 22} width="912" height="3" fill="rgba(245,242,234,0.42)" />)}
        <g transform="translate(118 340)" fill="none" stroke={C.saffron} strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"><path d="M-16 14 Q-16 -22 0 -24 Q16 -22 16 14 Z" fill={C.saffron} /><path d="M-22 14 L22 14" /><circle cx="0" cy="24" r="4" fill={C.saffron} /></g>
        {RINGS.map((r, i) => {
          if (frame < r) return null;
          const p = spring({ frame: frame - r, fps: FPS, config: { damping: 9, stiffness: 230, mass: 0.5 } });
          return (
            <g key={i} transform={`translate(${SLOT(i)} ${340 - (1 - p) * 40})`} opacity={clamp(p * 3)}>
              <ellipse cx="0" cy="0" rx="19" ry="14" fill={C.paper} transform="rotate(-18)" /><rect x="15" y="-78" width="5" height="78" fill={C.paper} />
            </g>
          );
        })}
        {frame >= REST && (
          <g transform={`translate(${SLOT(7)} 340)`} opacity={ramp(frame, REST, REST + 6)} fill="none" stroke={C.mint} strokeWidth="7" strokeLinecap="round" strokeLinejoin="round">
            <path d="M-10 -34 L10 -12 L-8 6 L10 26 Q-12 22 -6 40" />
          </g>
        )}
      </svg>
      <div style={{ position: 'absolute', left: 84, top: 448, width: 930 }}>
        {frame < 60 && <Headline frame={frame} at={-30} out={54} lines={[[{ text: 'Day 8 of' }], [{ text: '“cooking more.”', em: true }]]} />}
        {frame >= 60 && frame < BLINK + 4 && <Headline frame={frame} at={60} out={BLINK - 4} lines={[[{ text: 'The doorbell cooked' }], [{ text: 'every dinner so far.', em: true }]]} style={{ fontSize: 86 }} />}
        {frame >= REST && frame < VIEW && <Headline frame={frame} at={REST} out={VIEW - 6} lines={[[{ text: 'Tonight the doorbell' }], [{ text: 'stays quiet.', em: true }]]} style={{ fontSize: 86 }} />}
        {frame >= VIEW && frame < SIGN && <Headline frame={frame} at={VIEW + 2} out={SIGN - 6} lines={[[{ text: 'iEatz wrote this from' }], [{ text: 'the food already inside.', em: true }]]} style={{ fontSize: 80 }} />}
        {frame >= SIGN && <Headline frame={frame} at={SIGN} lines={[[{ text: 'Type in your groceries,' }], [{ text: 'or scan the grocery receipt.', em: true }]]} style={{ fontSize: 78 }} />}
      </div>

      <Vignette strength={0.45} />
      <Grain frame={frame} />
    </AbsoluteFill>
  );
};
