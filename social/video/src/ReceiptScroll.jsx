// "The groceries are home. Dinner is not decided." 13 seconds. One long receipt.
// Structure: a single continuous scroll down one piece of paper. The receipt is the whole film:
// its header is the hook, its lines are the story, the dinners are coupons printed on it and the
// sign-off is its footer. No scene, no cards, no end card.
import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame, interpolate, Easing } from 'remotion';
import { C, F, clamp, ramp, rng, Grain, Vignette, Mark } from './kit.jsx';

export const RS_TOTAL = 390;
export const ITEM_AT = [22, 31, 40, 49, 58, 67, 76];
export const STAMP = 116, BAND = 166, CHIP_AT = [172, 179, 186, 193, 200, 207, 214], COUPON_AT = [244, 264, 284], TEAR = 322;
const ITEMS = [['EGGS', '1 DOZ'], ['BABY SPINACH', '1 BAG'], ['TOMATOES', '4'], ['TORTILLAS', '1 PK'], ['FETA', '1'], ['CHEDDAR', '1'], ['BELL PEPPERS', '4']];
const CHIPS = ['Eggs', 'Baby spinach', 'Tomatoes', 'Tortillas', 'Feta', 'Cheddar', 'Bell peppers'];
const COUPONS = [
  ['app-recipe-spinach-quesadilla.jpg', 'Cheesy Spinach and Tomato Quesadilla', '20 min · about 410 cal'],
  ['app-recipe-garden-omelette.jpg', 'Garden Omelette with Feta and Tomato', '15 min · about 320 cal'],
  ['app-recipe-stuffed-bell-peppers.jpg', 'Spinach & Cheese Stuffed Bell Peppers', '35 min · about 320 cal'],
];
const INK = '#141A16';
const PAPER_H = 4230, TOP = 250;
const ease = Easing.bezier(0.65, 0, 0.35, 1);

const Rule = ({ y }) => <div style={{ position: 'absolute', left: 50, right: 50, top: y, borderTop: '4px dashed #C6CAC4' }} />;
const In = ({ frame, at, children, y, style, dur = 8 }) => {
  const p = ramp(frame, at, at + dur);
  return <div style={{ position: 'absolute', left: 50, right: 50, top: y, opacity: p, transform: `translateY(${(1 - p) * -14}px)`, ...style }}>{children}</div>;
};

export const ReceiptScroll = () => {
  const frame = useCurrentFrame();
  // the camera only ever moves one way: down the paper
  const cam = interpolate(frame, [0, 94, 118, 150, 168, 222, 242, 252, 300, 318, 390], [0, 0, 956, 956, 1406, 1406, 1988, 1988, 2868, 3150, 3150], { easing: ease, extrapolateRight: 'clamp' });
  const bars = React.useMemo(() => { const r = rng(21); return Array.from({ length: 46 }, () => 4 + Math.floor(r() * 4) * 4); }, []);
  const torn = ramp(frame, TEAR, TEAR + 8);
  let bx = 0;

  return (
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse 90% 70% at 50% 40%, #24332C 0%, #101814 70%, #0A100D 100%)' }}>
      {/* a counter, out of focus */}
      <div style={{ position: 'absolute', left: -60, top: 1180 - cam * 0.08, width: 1200, height: 900, background: 'linear-gradient(180deg,#5B4A30,#3A2F1E)', filter: 'blur(18px)', opacity: 0.5 }} />

      <div style={{ position: 'absolute', left: 130, top: TOP - cam, width: 820, height: PAPER_H, background: '#FBFAF5', boxShadow: '0 30px 80px rgba(0,0,0,0.55)', clipPath: `polygon(0 14px,4% 0,8% 14px,12% 0,16% 14px,20% 0,24% 14px,28% 0,32% 14px,36% 0,40% 14px,44% 0,48% 14px,52% 0,56% 14px,60% 0,64% 14px,68% 0,72% 14px,76% 0,80% 14px,84% 0,88% 14px,92% 0,96% 14px,100% 0,100% ${PAPER_H - 16}px,96% 100%,92% ${PAPER_H - 16}px,88% 100%,84% ${PAPER_H - 16}px,80% 100%,76% ${PAPER_H - 16}px,72% 100%,68% ${PAPER_H - 16}px,64% 100%,60% ${PAPER_H - 16}px,56% 100%,52% ${PAPER_H - 16}px,48% 100%,44% ${PAPER_H - 16}px,40% 100%,36% ${PAPER_H - 16}px,32% 100%,28% ${PAPER_H - 16}px,24% 100%,20% ${PAPER_H - 16}px,16% 100%,12% ${PAPER_H - 16}px,8% 100%,4% ${PAPER_H - 16}px,0 100%)` }}>
        {/* header: the hook, printed */}
        <div style={{ position: 'absolute', left: 0, right: 0, top: 64, textAlign: 'center', fontFamily: F.mono, fontWeight: 500, fontSize: 30, letterSpacing: '0.2em', color: '#5C625E' }}>GROCERY RECEIPT</div>
        <Rule y={122} />
        <div style={{ position: 'absolute', left: 50, right: 50, top: 156, fontFamily: F.serif, fontSize: 100, lineHeight: 0.96, letterSpacing: '-0.015em', color: INK }}>
          The groceries<br />are home.
          <div style={{ fontStyle: 'italic', color: C.green, fontSize: 74, marginTop: 14, whiteSpace: 'nowrap' }}>Dinner is not decided.</div>
        </div>
        <Rule y={470} />
        {ITEMS.map(([name, q], i) => (
          <In key={name} frame={frame} at={ITEM_AT[i]} y={500 + i * 76} dur={5} style={{ display: 'flex', justifyContent: 'space-between', fontFamily: F.mono, fontWeight: 500, fontSize: 42, color: INK }}>
            <span>{name}</span><span style={{ color: '#5C625E' }}>{q}</span>
          </In>
        ))}
        <Rule y={1042} />
        <In frame={frame} at={84} y={1066} style={{ display: 'flex', justifyContent: 'space-between', fontFamily: F.mono, fontWeight: 500, fontSize: 36, color: '#5C625E' }}><span>ITEMS</span><span>7</span></In>
        <In frame={frame} at={90} y={1116} style={{ display: 'flex', justifyContent: 'space-between', fontFamily: F.mono, fontWeight: 500, fontSize: 36, color: '#5C625E' }}><span>PLAN FOR DINNER</span><span>NONE</span></In>

        {/* 6:40 */}
        <div style={{ position: 'absolute', left: 50, top: 1256, fontFamily: F.mono, fontWeight: 500, fontSize: 150, letterSpacing: '-0.03em', color: C.tomato, opacity: ramp(frame, STAMP, STAMP + 3), transform: `scale(${1.25 - 0.25 * ramp(frame, STAMP, STAMP + 5)}) rotate(-2deg)`, transformOrigin: '0 50%' }}>6:40 PM</div>
        <In frame={frame} at={STAMP + 8} y={1446} style={{ fontFamily: F.serif, fontSize: 84, lineHeight: 0.98, color: INK }}>and nobody<br /><span style={{ fontStyle: 'italic', color: C.green }}>has a plan.</span></In>

        {/* the scan */}
        <div style={{ position: 'absolute', left: 0, top: 1678, height: 96, width: `${ramp(frame, BAND, BAND + 8) * 100}%`, background: C.green, overflow: 'hidden' }}>
          <div style={{ width: 820, lineHeight: '96px', textAlign: 'center', fontFamily: F.mono, fontWeight: 500, fontSize: 36, letterSpacing: '0.16em', color: '#fff' }}>SCANNED INTO iEATZ</div>
        </div>
        {CHIPS.map((c, i) => {
          const p = ramp(frame, CHIP_AT[i], CHIP_AT[i] + 6);
          return (
            <div key={c} style={{ position: 'absolute', left: 50 + (i % 2) * 366, top: 1816 + Math.floor(i / 2) * 92, width: 350, height: 76, borderRadius: 38, background: '#E6F4EC', display: 'flex', alignItems: 'center', gap: 14, paddingLeft: 16, opacity: p, transform: `scale(${0.8 + 0.2 * p})` }}>
              <svg width="46" height="46" viewBox="0 0 44 44"><circle cx="22" cy="22" r="22" fill={C.green} /><path d="M11 23 L19 31 L33 15" fill="none" stroke="#fff" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" /></svg>
              <span style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 36, color: INK }}>{c}</span>
            </div>
          );
        })}

        {/* the dinners, printed as coupons */}
        <In frame={frame} at={226} y={2232} style={{ fontFamily: F.serif, fontSize: 84, lineHeight: 0.98, color: INK }}>It turns the receipt<br /><span style={{ fontStyle: 'italic', color: C.green }}>into dinners.</span></In>
        {COUPONS.map((c, i) => {
          const p = ramp(frame, COUPON_AT[i], COUPON_AT[i] + 9);
          return (
            <div key={i} style={{ position: 'absolute', left: 40, right: 40, top: 2448 + i * 404, height: 384, border: '4px dashed #9CA29F', borderRadius: 18, padding: 18, opacity: p, transform: `translateX(${(1 - p) * -40}px)` }}>
              <Img src={staticFile('app/' + c[0])} style={{ width: '100%', height: 190, objectFit: 'cover', borderRadius: 12 }} />
              <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 36, lineHeight: 1.1, color: INK, marginTop: 12, textWrap: 'balance' }}>{c[1]}</div>
              <div style={{ fontFamily: F.mono, fontWeight: 500, fontSize: 28, color: C.green, marginTop: 4 }}>{c[2]}</div>
            </div>
          );
        })}
        <div style={{ position: 'absolute', left: 50, right: 50, top: 3660, fontFamily: F.sans, fontWeight: 500, fontSize: 30, lineHeight: 1.25, color: '#3F4642', textAlign: 'center' }}>Recipes from the iEatz app.<br />Calories are estimates.</div>

        {/* the footer signs off */}
        <Rule y={3760} />
        <div style={{ position: 'absolute', left: 0, right: 0, top: 3796, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 18 }}><Mark width={52} body={C.green} handle="#FBFAF5" /><span style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 48, color: INK }}>iEatz Healthy</span></div>
          <div style={{ fontFamily: F.serif, fontSize: 76, lineHeight: 1.0, color: INK, textAlign: 'center', marginTop: 26 }}>Scan a receipt.<br /><span style={{ fontStyle: 'italic', color: C.green }}>It writes the dinners.</span></div>
          <div style={{ fontFamily: F.mono, fontWeight: 500, fontSize: 28, color: '#5C625E', marginTop: 22, letterSpacing: '0.06em' }}>FREE ON iOS AND ANDROID</div>
          <svg width="560" height="70" style={{ marginTop: 22 }}>{bars.map((w, i) => { const x = bx; bx += w + 4; return i % 2 ? null : <rect key={i} x={x} y="0" width={w} height="70" fill={INK} />; })}</svg>
        </div>
      </div>

      {/* the tear: the paper drops a little when it comes off the roll */}
      <div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 260, background: 'linear-gradient(180deg,rgba(6,10,8,0.82),rgba(6,10,8,0))', opacity: 0.9 - torn * 0.4 }} />
      <div style={{ position: 'absolute', left: 0, bottom: 0, width: 1080, height: 300, background: 'linear-gradient(0deg,rgba(6,10,8,0.85),rgba(6,10,8,0))' }} />
      <Vignette strength={0.4} />
      <Grain frame={frame} opacity={0.12} />
    </AbsoluteFill>
  );
};
