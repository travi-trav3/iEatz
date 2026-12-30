// "Night four of chicken and rice." 13 seconds. A table seen from above.
// Structure: a drum loop. The same plate lands four times, then one plate spins and the app's
// three chicken dinners arrive on the plate itself. The sign-off is a label strip on the table.
import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame, spring } from 'remotion';
import { C, F, clamp, ramp, easeIn, Grain, Vignette, Mark, Headline } from './kit.jsx';
import { Plate } from './Storyboards.jsx';

export const CN_FPS = 30;
export const CN_TOTAL = 390;
export const LAND = [-40, -30, -20, 6];        // three plates are already down; the fourth lands as the film starts
export const TAPS = [66, 84, 102, 120];        // the fork counts the nights again: four taps, one note
export const TYPE = 132, SWEEP = 200;          // the list gets typed, then the stack leaves
export const DISH = [212, 252, 292];           // three dinners arrive on one plate
export const SIGN = 334;
const ITEMS = 'chicken · rice · bacon · potatoes · spinach · tomatoes · quinoa';
const DISHES = [
  ['app-recipe-lemon-herb-chicken-quinoa.jpg', 'Lemon Herb Grilled Chicken with Quinoa and Spinach Salad', '30 min · about 480 cal'],
  ['app-recipe-chicken-potato-skillet.jpg', 'Spicy Chicken and Potato Skillet', '35 min · about 500 cal'],
  ['app-recipe-bacon-wrapped-chicken.jpg', 'Bacon-Wrapped Chicken with Spinach & Tomato Salad', '30 min · about 420 cal'],
];
const CX = 540, CY = 1090;

const ForkTop = ({ x, y, rot }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`}>
    <rect x="-9" y="-30" width="18" height="330" rx="9" fill="#C9CED1" />
    {[-27, -9, 9, 27].map((t) => <rect key={t} x={t - 5} y="-190" width="10" height="130" rx="5" fill="#D6DBDE" />)}
    <rect x="-34" y="-74" width="68" height="56" rx="20" fill="#C9CED1" />
  </g>
);

export const ChickenNights = () => {
  const frame = useCurrentFrame();
  const gone = ramp(frame, SWEEP, SWEEP + 12, easeIn);                 // the stack is swept off the table
  const tapAt = TAPS;
  const tap = Math.max(...tapAt.map((t) => (frame >= t && frame < t + 6 ? Math.sin(((frame - t) / 6) * Math.PI) : 0)));
  const forkBack = spring({ frame: frame - SIGN - 2, fps: CN_FPS, config: { damping: 14, stiffness: 120 } });
  const typed = Math.floor(clamp((frame - TYPE - 6) / 52) * ITEMS.length);
  const dish = frame < DISH[1] ? 0 : frame < DISH[2] ? 1 : 2;
  const stripMode = frame < TYPE ? 'none' : frame < DISH[0] - 4 ? 'type' : frame < SIGN ? 'dish' : 'sign';
  const stripIn = spring({ frame: frame - (stripMode === 'type' ? TYPE : stripMode === 'dish' ? DISH[dish] : SIGN), fps: CN_FPS, config: { damping: 16, stiffness: 160 } });

  return (
    <AbsoluteFill style={{ background: '#1A0F08' }}>
      <svg width="1080" height="1920" style={{ position: 'absolute', inset: 0 }}>
        <defs><linearGradient id="cnwood" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#5C3A20" /><stop offset="0.5" stopColor="#74492A" /><stop offset="1" stopColor="#55351D" /></linearGradient></defs>
        <rect width="1080" height="1920" fill="url(#cnwood)" />
        {[150, 420, 700, 930].map((x) => <rect key={x} x={x} y="0" width="4" height="1920" fill="#3A2311" opacity="0.5" />)}
        <rect x="90" y="690" width="900" height="1000" rx="28" fill="#D9D2BE" />
        <rect x="114" y="714" width="852" height="952" rx="14" fill="none" stroke="#C3BBA3" strokeWidth="5" strokeDasharray="14 12" />

        {/* four identical plates, stacking */}
        <g transform={`translate(${-1300 * gone} ${-80 * gone}) rotate(${-12 * gone} ${CX} ${CY})`} opacity={1 - gone * 0.3}>
          {LAND.map((at, i) => {
            if (frame < at) return null;
            const p = at < 0 ? 1 : spring({ frame: frame - at, fps: CN_FPS, config: { damping: 9, stiffness: 210, mass: 0.6 } });
            return <g key={i} opacity={clamp(p * 3)}><Plate cx={CX + i * 16} cy={CY - i * 18} s={0.98 * (1.35 - 0.35 * p)} tired={1} /></g>;
          })}
        </g>

        {/* the fork taps, waiting */}
        {frame < SWEEP + 12 && <ForkTop x={940 + 400 * gone} y={1150 - tap * 26} rot={8 + tap * -7} />}
        {frame >= SIGN && <ForkTop x={1320 - 380 * forkBack} y={1150} rot={8 - (1 - forkBack) * 20} />}

        {/* one clean plate for the answers */}
        {frame >= DISH[0] - 4 && (
          <g opacity={ramp(frame, DISH[0] - 4, DISH[0] + 4)}>
            <ellipse cx={CX + 14} cy={CY + 26} rx="318" ry="312" fill="#2A1A0E" opacity="0.35" />
            <circle cx={CX} cy={CY} r="310" fill="#F8F7F2" /><circle cx={CX} cy={CY} r="252" fill="#FDFCF9" stroke="#E4E0D4" strokeWidth="4" />
          </g>
        )}
        {/* a count you can see: one pip per night */}
        {LAND.map((at, i) => { const hit = frame >= TAPS[i] && frame < TAPS[i] + 8 ? Math.sin(((frame - TAPS[i]) / 8) * Math.PI) : 0; return <circle key={i} cx={104 + i * 48} cy={636} r={13 + hit * 9} fill={frame >= at ? (hit > 0 ? '#F6D56A' : C.saffron) : 'rgba(245,242,234,0.25)'} opacity={1 - ramp(frame, SWEEP, SWEEP + 10)} />; })}
      </svg>

      {/* the dinners, on the plate */}
      {DISHES.map((d, i) => {
        if (frame < DISH[i] || (i < 2 && frame > DISH[i + 1] + 8)) return null;
        const p = spring({ frame: frame - DISH[i], fps: CN_FPS, config: { damping: 12, stiffness: 150, mass: 0.7 } });
        const out = i < 2 ? ramp(frame, DISH[i + 1], DISH[i + 1] + 8, easeIn) : 0;
        return (
          <div key={i} style={{ position: 'absolute', left: CX - 236, top: CY - 236, width: 472, height: 472, borderRadius: '50%', overflow: 'hidden', transform: `rotate(${(1 - p) * -120 + out * 100}deg) scale(${0.55 + 0.45 * p - out * 0.3})`, opacity: clamp(p * 2.5) * (1 - out), boxShadow: 'inset 0 0 0 6px rgba(255,255,255,0.9), 0 8px 22px rgba(40,24,10,0.35)' }}>
            <Img src={staticFile('app/' + d[0])} style={{ width: '100%', height: '100%', objectFit: 'cover', transform: 'scale(1.18)' }} />
          </div>
        );
      })}

      {/* the strip under the plate: a label maker, then the dish, then the sign-off */}
      {stripMode !== 'none' && (
        <div style={{ position: 'absolute', left: 110, top: 1412, width: 860, minHeight: 150, borderRadius: 18, padding: '20px 30px', display: 'flex', flexDirection: 'column', justifyContent: 'center', background: stripMode === 'dish' ? '#FFFFFF' : '#0A0F0C', boxShadow: '0 18px 36px rgba(30,16,6,0.45)', transform: `translateY(${(1 - stripIn) * 60}px) rotate(${stripMode === 'type' ? -1 : 0}deg)`, opacity: clamp(stripIn * 2.5) }}>
          {stripMode === 'type' && (<>
            <div style={{ fontFamily: F.mono, fontWeight: 500, fontSize: 24, letterSpacing: '0.14em', color: C.mint }}>TYPED INTO iEATZ</div>
            <div style={{ fontFamily: F.mono, fontWeight: 500, fontSize: 30, lineHeight: 1.3, color: C.paper, marginTop: 8 }}>{ITEMS.slice(0, typed)}<span style={{ opacity: frame % 10 < 5 ? 1 : 0 }}>▌</span></div>
          </>)}
          {stripMode === 'dish' && (<>
            <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 38, lineHeight: 1.12, color: C.ink, textWrap: 'balance' }}>{DISHES[dish][1]}</div>
            <div style={{ fontFamily: F.mono, fontWeight: 500, fontSize: 30, color: C.green, marginTop: 8 }}>{DISHES[dish][2]}</div>
            <div style={{ fontFamily: F.sans, fontWeight: 500, fontSize: 27, color: '#3F4642', marginTop: 4 }}>An iEatz recipe. Calories are estimates.</div>
          </>)}
          {stripMode === 'sign' && (
            <div style={{ display: 'flex', alignItems: 'center', gap: 22 }}>
              <Mark width={50} />
              <div>
                <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 44, color: C.paper }}>iEatz Healthy</div>
                <div style={{ fontFamily: F.sans, fontWeight: 500, fontSize: 30, color: C.pale, marginTop: 4 }}>Type in what you have. Free on iOS and Android.</div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* the words, straight on the table */}
      <div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 700, background: 'linear-gradient(180deg,rgba(14,8,4,0.86) 0%,rgba(14,8,4,0.7) 62%,rgba(14,8,4,0) 100%)' }} />
      <div style={{ position: 'absolute', left: 84, top: 290, width: 930 }}>
        {frame < 60 && <Headline frame={frame} at={-30} out={55} lines={[[{ text: 'Night four of' }], [{ text: 'chicken and rice.', em: true }]]} />}
        {frame >= 59 && frame < TYPE && <Headline frame={frame} at={58} out={TYPE - 6} lines={[[{ text: 'Every night' }], [{ text: 'looks like this.', em: true }]]} />}
        {frame >= TYPE && frame < SWEEP + 4 && <Headline frame={frame} at={TYPE} out={SWEEP - 2} lines={[[{ text: 'So you type in' }], [{ text: 'what you have.', em: true }]]} />}
        {frame >= SWEEP + 4 && frame < SIGN && <Headline frame={frame} at={SWEEP + 6} out={SIGN - 6} lines={[[{ text: 'The same chicken' }], [{ text: 'makes three dinners.', em: true }]]} style={{ fontSize: 88 }} />}
        {frame >= SIGN && <Headline frame={frame} at={SIGN} lines={[[{ text: 'iEatz writes' }], [{ text: 'the dinners.', em: true }]]} />}
      </div>

      <Vignette strength={0.5} />
      <Grain frame={frame} />
    </AbsoluteFill>
  );
};
