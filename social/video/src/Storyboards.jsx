// Storyboards for the week of Jan 3 2027: key frames only, no motion and no sound yet.
// Each board is a list of beats; frame n of the "Boards" composition draws beat n.
// Render:  npx remotion render src/index.jsx Boards out/boards --sequence --image-format=png
import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from 'remotion';
import { C, F, rng, Grain, Vignette, Mark } from './kit.jsx';

const PANEL = 660;

// ---------- shared furniture ----------
const Tag = ({ text, red }) => (
  <div style={{ position: 'absolute', left: 84, top: 268, width: 250, height: 150, transform: 'rotate(-5deg)' }}>
    <div style={{ position: 'absolute', inset: 0, background: red ? '#F0C96A' : '#F6D56A', boxShadow: '0 14px 26px rgba(0,0,0,0.45)', borderRadius: 3 }} />
    <div style={{ position: 'absolute', left: 84, top: -16, width: 84, height: 34, background: 'rgba(245,242,234,0.72)', transform: 'rotate(3deg)' }} />
    <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: F.marker, fontSize: text.length > 5 ? 46 : 64, whiteSpace: 'nowrap', color: red ? C.tomato : C.ink }}>{text}</div>
  </div>
);
const Head = ({ a, b, size = 90 }) => (
  <div style={{ position: 'absolute', left: 84, top: 448, width: 930, fontFamily: F.serif, fontSize: size, lineHeight: 0.98, letterSpacing: '-0.015em', color: C.paper }}>
    <div style={{ whiteSpace: 'nowrap' }}>{a}</div>
    <div style={{ whiteSpace: 'nowrap', fontStyle: 'italic', color: C.mint }}>{b}</div>
  </div>
);
const Panel = ({ bg = 'linear-gradient(180deg,#0B1711 0%,#11241A 70%,#0D1C14 100%)' }) => (
  <div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: PANEL, background: bg }}>
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: 14, background: 'linear-gradient(180deg,rgba(0,0,0,0.5),rgba(0,0,0,0))' }} />
  </div>
);
const Cards = ({ recipes, note }) => (
  <>
    <div style={{ position: 'absolute', left: 0, top: PANEL, width: 1080, height: 1260, background: 'rgba(6,16,11,0.55)', backdropFilter: 'blur(9px)' }} />
    {recipes.map((r, i) => (
      <div key={i} style={{ position: 'absolute', left: 64, top: 742 + i * 232, width: 868, height: 208, borderRadius: 30, background: '#fff', boxShadow: '0 26px 60px rgba(6,20,12,0.38)', display: 'flex', alignItems: 'center', gap: 34, padding: 22 }}>
        <Img src={staticFile('app/' + r[0])} style={{ width: 268, height: 164, objectFit: 'cover', borderRadius: 20, flex: 'none' }} />
        <div>
          <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 38, lineHeight: 1.1, letterSpacing: '-0.01em', color: C.ink, textWrap: 'balance' }}>{r[1]}</div>
          <div style={{ fontFamily: F.mono, fontWeight: 500, fontSize: 30, color: C.green, marginTop: 12 }}>{r[2]}</div>
        </div>
      </div>
    ))}
    <div style={{ position: 'absolute', left: 64, top: 1452, padding: '12px 22px', borderRadius: 999, background: 'rgba(6,20,12,0.78)', fontFamily: F.sans, fontWeight: 500, fontSize: 27, color: C.paper }}>{note || 'Recipes from the iEatz app. Calories are estimates.'}</div>
  </>
);
const EndCard = ({ a = 'Add what you bought.', b = 'It writes the dinners.' }) => (
  <AbsoluteFill style={{ background: 'linear-gradient(90deg,#1B6B41,#0E4A2A 55%,#08311B)' }}>
    <div style={{ position: 'absolute', top: 800, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 22 }}><Mark width={64} /><span style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 52, color: C.paper }}>iEatz Healthy</span></div>
      <div style={{ fontFamily: F.serif, fontSize: 84, lineHeight: 1.0, letterSpacing: '-0.015em', color: C.paper, textAlign: 'center', marginTop: 56 }}>{a}<br /><span style={{ fontStyle: 'italic', color: C.mint }}>{b}</span></div>
      <div style={{ fontFamily: F.sans, fontWeight: 500, fontSize: 34, color: C.pale, marginTop: 44 }}>Free on iOS and Android.</div>
    </div>
  </AbsoluteFill>
);
const Slip = ({ title, lines, ticked }) => (
  <div style={{ position: 'absolute', left: 230, top: 760, width: 620, transform: 'rotate(-2deg)', filter: 'drop-shadow(0 30px 40px rgba(6,20,12,0.45))' }}>
    <div style={{ background: '#FDFCF8', padding: '40px 46px 60px', clipPath: 'polygon(0 0,100% 0,100% 96%,95% 100%,90% 96%,85% 100%,80% 96%,75% 100%,70% 96%,65% 100%,60% 96%,55% 100%,50% 96%,45% 100%,40% 96%,35% 100%,30% 96%,25% 100%,20% 96%,15% 100%,10% 96%,5% 100%,0 96%)' }}>
      <div style={{ fontFamily: F.mono, fontWeight: 500, fontSize: 28, letterSpacing: '0.12em', color: '#5C625E', textAlign: 'center' }}>{title}</div>
      <div style={{ borderTop: '3px dashed #C8CDCA', margin: '22px 0 10px' }} />
      {lines.map((it, i) => (
        <div key={it} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontFamily: F.mono, fontWeight: 500, fontSize: 36, color: C.ink, padding: '11px 14px', margin: '5px -14px', borderRadius: 12, background: i < ticked ? 'rgba(159,228,179,0.75)' : 'transparent' }}>
          <span>{it}</span>
          {i < ticked && <svg width="40" height="40" viewBox="0 0 44 44"><circle cx="22" cy="22" r="22" fill={C.green} /><path d="M11 23 L19 31 L33 15" fill="none" stroke="#fff" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" /></svg>}
        </div>
      ))}
    </div>
  </div>
);

// ---------- board A: night four of chicken and rice (a table, seen from above) ----------
export const Plate = ({ cx, cy, s = 1, tired = 0 }) => {
  const r = rng(3);
  const grains = Array.from({ length: 90 }, () => ({ a: r() * Math.PI * 2, d: Math.sqrt(r()) * 128, rot: r() * 180, c: r() }));
  return (
    <g transform={`translate(${cx} ${cy}) scale(${s})`}>
      <ellipse cx="14" cy="26" rx="318" ry="312" fill="#2A1A0E" opacity="0.35" />
      <circle r="310" fill="#F8F7F2" /><circle r="242" fill="#FDFCF9" stroke="#E4E0D4" strokeWidth="4" />
      <ellipse cx="-70" cy="40" rx="150" ry="128" fill="#EFEADA" />
      {grains.map((g, i) => <rect key={i} x={-70 + Math.cos(g.a) * g.d - 9} y={40 + Math.sin(g.a) * g.d * 0.85 - 3.5} width="18" height="7" rx="3.5" fill={g.c > 0.5 ? '#FFFDF5' : '#E6DFC9'} transform={`rotate(${g.rot} ${-70 + Math.cos(g.a) * g.d} ${40 + Math.sin(g.a) * g.d * 0.85})`} />)}
      {[0, 1, 2, 3].map((i) => (
        <g key={i} transform={`translate(${74 + i * 10} ${-112 + i * 62}) rotate(${-22 + i * 4})`}>
          <rect x="-96" y="-25" width="192" height="50" rx="24" fill={tired ? '#C9A873' : '#D9B27A'} /><rect x="-96" y="-25" width="192" height="14" rx="7" fill="#B98A4F" />
          {[-40, 40].map((x) => <rect key={x} x={x - 4} y="-8" width="8" height="30" rx="4" fill="#8A5A2B" opacity="0.55" transform={`rotate(18 ${x} 6)`} />)}
        </g>
      ))}
      {[[-150, -150], [-96, -186]].map(([x, y], i) => (
        <g key={i} transform={`translate(${x} ${y})`}><rect x="-8" y="6" width="16" height="34" rx="6" fill="#7BA05A" />{[[-18, -6, 20], [14, -8, 22], [-2, -22, 22], [0, 4, 18]].map(([a, b, rr], j) => <circle key={j} cx={a} cy={b} r={rr} fill={j % 2 ? '#3C7430' : '#4E8B3A'} />)}</g>
      ))}
    </g>
  );
};
const Table = ({ children }) => (
  <svg width="1080" height="1920" style={{ position: 'absolute', inset: 0 }}>
    <defs><linearGradient id="wood" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#6B4426" /><stop offset="0.5" stopColor="#7A4F2D" /><stop offset="1" stopColor="#5E3B20" /></linearGradient></defs>
    <rect x="0" y="640" width="1080" height="1280" fill="url(#wood)" />
    {[150, 420, 700, 930].map((x) => <rect key={x} x={x} y="640" width="4" height="1280" fill="#3E2612" opacity="0.5" />)}
    <rect x="110" y="760" width="860" height="1010" rx="26" fill="#D9D2BE" /><rect x="134" y="784" width="812" height="962" rx="14" fill="none" stroke="#C3BBA3" strokeWidth="5" strokeDasharray="14 12" />
    {children}
  </svg>
);
export const Fork = () => (
  <g transform="translate(920 1270) rotate(8)"><rect x="-9" y="-30" width="18" height="330" rx="9" fill="#C9CED1" />{[-27, -9, 9, 27].map((x) => <rect key={x} x={x - 5} y="-190" width="10" height="130" rx="5" fill="#D6DBDE" />)}<rect x="-34" y="-74" width="68" height="56" rx="20" fill="#C9CED1" /></g>
);
const CHICKEN = [['app-recipe-lemon-herb-chicken-quinoa.jpg', 'Lemon Herb Grilled Chicken with Quinoa and Spinach Salad', '30 min · about 480 cal'], ['app-recipe-chicken-potato-skillet.jpg', 'Spicy Chicken and Potato Skillet', '35 min · about 500 cal'], ['app-recipe-bacon-wrapped-chicken.jpg', 'Bacon-Wrapped Chicken with Spinach & Tomato Salad', '30 min · about 420 cal']];
const BoardA = ({ beat }) => (
  <AbsoluteFill style={{ background: '#1A0F08' }}>
    <Table>
      {beat === 0 && <><Plate cx={520} cy={1270} tired={1} /><Fork /></>}
      {beat === 1 && [['MON', 330, 1010], ['TUE', 750, 1010], ['WED', 330, 1500], ['THU', 750, 1500]].map(([d, x, y]) => (
        <g key={d}><Plate cx={x} cy={y} s={0.6} tired={1} /><rect x={x - 70} y={y - 236} width="140" height="56" rx="10" fill={C.ink} /><text x={x} y={y - 196} textAnchor="middle" fontFamily={F.mono} fontWeight="500" fontSize="34" fill={C.paper}>{d}</text></g>
      ))}
      {beat >= 2 && <g opacity="0.55"><Plate cx={520} cy={1380} s={0.9} tired={1} /></g>}
    </Table>
    {beat === 2 && <Slip title="IN THE KITCHEN" lines={['chicken', 'potatoes', 'spinach', 'tomatoes', 'quinoa']} ticked={5} />}
    {beat === 3 && <Cards recipes={CHICKEN} />}
    <Panel bg="linear-gradient(180deg,#120C07 0%,#1F140B 70%,#170F08 100%)" />
    {beat < 4 && <Tag text={['THU', 'THU', 'THU', 'FRI'][beat]} red={beat < 2} />}
    {beat === 0 && <Head a="Night four of" b="chicken and rice." />}
    {beat === 1 && <Head a="It tasted the same" b="on Monday." />}
    {beat === 2 && <Head a="Type in" b="what you have." />}
    {beat === 3 && <Head a="The same chicken" b="makes three dinners." size={86} />}
    {beat === 4 && <EndCard a="Add what you have." />}
  </AbsoluteFill>
);

// ---------- board B: the doorbell (a front door at night) ----------
export const Bag = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <path d="M-52 -150 Q0 -210 52 -150" fill="none" stroke="#7A5A34" strokeWidth="9" />
    <path d="M-92 -150 L92 -150 L104 60 L-104 60 Z" fill="#C59A62" /><path d="M56 -150 L92 -150 L104 60 L74 60 Z" fill="#A67C48" />
    <path d="M-92 -150 L92 -150 L86 -118 L-86 -118 Z" fill="#B58A54" />
    <rect x="-44" y="-96" width="84" height="104" fill="#FBFAF6" transform="rotate(-4)" />{[0, 1, 2, 3].map((i) => <rect key={i} x="-32" y={-78 + i * 20} width={56 - i * 8} height="6" fill="#B9BDB9" transform="rotate(-4)" />)}
  </g>
);
const DoorScene = ({ beat }) => {
  const warm = beat >= 2;
  return (
    <svg width="1080" height="1920" style={{ position: 'absolute', inset: 0 }}>
      <defs>
        <radialGradient id="lamp" cx="850" cy="900" r="620" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#FFE7A8" stopOpacity="0.75" /><stop offset="0.5" stopColor="#FFD27A" stopOpacity="0.16" /><stop offset="1" stopColor="#FFD27A" stopOpacity="0" /></radialGradient>
        <radialGradient id="win" cx="180" cy="1080" r="420" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor={warm ? '#FFD98A' : '#8FB6E8'} stopOpacity={warm ? 0.7 : 0.4} /><stop offset="1" stopColor="#000" stopOpacity="0" /></radialGradient>
      </defs>
      <rect x="0" y="640" width="1080" height="1280" fill="#15302A" />
      {Array.from({ length: 14 }, (_, i) => <rect key={i} x="0" y={700 + i * 72} width="1080" height="4" fill="#0E221D" />)}
      <rect x="0" y="1740" width="1080" height="180" fill="#0B1512" /><rect x="0" y="1730" width="1080" height="16" fill="#23463C" />
      {/* window */}
      <rect x="64" y="900" width="232" height="360" rx="8" fill="#EDE7D6" /><rect x="82" y="918" width="196" height="324" fill={warm ? '#F6C860' : '#33506E'} />
      <rect x="176" y="918" width="8" height="324" fill="#EDE7D6" /><rect x="82" y="1076" width="196" height="8" fill="#EDE7D6" />
      {warm && <g><rect x="116" y="1150" width="96" height="60" rx="10" fill="#5A3B1C" /><rect x="100" y="1140" width="128" height="14" rx="7" fill="#3E2812" />{[0, 1, 2].map((i) => <path key={i} d={`M${136 + i * 28} 1126 q 14 -22 0 -44 q -14 -22 0 -44`} fill="none" stroke="#FFF6DC" strokeWidth="6" strokeLinecap="round" opacity="0.8" />)}</g>}
      {/* door */}
      <rect x="312" y="742" width="456" height="1000" rx="10" fill="#EDE7D6" /><rect x="336" y="766" width="408" height="976" fill="#B5532F" />
      {[[362, 800, 356, 300], [362, 1130, 164, 270], [554, 1130, 164, 270], [362, 1430, 356, 250]].map(([x, y, w, h], i) => <rect key={i} x={x} y={y} width={w} height={h} rx="8" fill="none" stroke="#8E3D20" strokeWidth="10" />)}
      <circle cx="704" cy="1290" r="20" fill="#E4A93C" /><circle cx="698" cy="1284" r="7" fill="#F6D98A" />
      {/* lamp and bell */}
      <rect x="826" y="850" width="48" height="96" rx="10" fill="#1C2B26" /><rect x="834" y="862" width="32" height="64" rx="6" fill="#FFE7A8" />
      <rect x="806" y="1240" width="44" height="72" rx="12" fill="#1C2B26" /><circle cx="828" cy="1276" r="12" fill={beat === 1 ? '#FFD27A' : '#5C6A64'} />
      {beat === 1 && [28, 48, 68].map((r) => <path key={r} d={`M${828 + r * 0.7} ${1276 - r * 0.7} A ${r} ${r} 0 0 1 ${828 + r * 0.7} ${1276 + r * 0.7}`} fill="none" stroke="#FFD27A" strokeWidth="6" strokeLinecap="round" opacity={1 - r / 110} />)}
      <rect x="0" y="640" width="1080" height="1280" fill="url(#lamp)" /><rect x="0" y="640" width="1080" height="1280" fill="url(#win)" />
      {/* mat and bags */}
      <rect x="282" y="1716" width="516" height="62" rx="8" fill="#8A6A3A" />{Array.from({ length: 9 }, (_, i) => <rect key={i} x={300 + i * 56} y="1722" width="24" height="50" fill="#6E5229" />)}
      {beat === 0 && <Bag x={540} y={1660} />}
      {beat === 1 && [[400, 1660, 1, -3], [560, 1664, 1.04, 2], [690, 1668, 0.96, 5], [480, 1560, 0.9, -6]].map(([x, y, s, r], i) => <Bag key={i} x={x} y={y} s={s} rot={r} />)}
    </svg>
  );
};
const INSIDE = [['app-recipe-stuffed-bell-peppers.jpg', 'Spinach & Cheese Stuffed Bell Peppers', '35 min · about 320 cal'], ['app-recipe-vegetable-frittata.jpg', 'Cheesy Vegetable Frittata', '30 min · about 320 cal'], ['app-recipe-turkey-wrap.jpg', 'Spinach and Turkey Wrap with Yogurt Dressing', '20 min · about 320 cal']];
const BoardB = ({ beat }) => (
  <AbsoluteFill style={{ background: '#081210' }}>
    <DoorScene beat={beat} />
    {beat === 3 && <Cards recipes={INSIDE} note="From groceries typed in or scanned from a receipt. Calories are estimates." />}
    <Panel bg="linear-gradient(180deg,#071210 0%,#0F2620 70%,#0B1C18 100%)" />
    {beat < 4 && <Tag text={['DAY 8', 'DAY 8', 'DAY 9', 'DAY 9'][beat]} red={beat < 2} />}
    {beat === 0 && <Head a="Day 8 of" b="“cooking more.”" />}
    {beat === 1 && <Head a="The doorbell cooked" b="every dinner so far." size={86} />}
    {beat === 2 && <Head a="Tonight the doorbell" b="stays quiet." size={86} />}
    {beat === 3 && <Head a="iEatz wrote dinner from" b="the food already inside." size={80} />}
    {beat === 4 && <EndCard />}
  </AbsoluteFill>
);

// ---------- board C: the receipt (a kitchen counter) ----------
const Grocery = ({ x, tall = 0 }) => (
  <g transform={`translate(${x} 1380)`}>
    <rect x="-40" y={-470 - tall} width="26" height="150" rx="12" fill="#D9A65A" transform="rotate(-8)" />
    {[[-10, -30], [30, -60], [62, -24]].map(([a, b], i) => <ellipse key={i} cx={a + 20} cy={-390 - tall + b} rx="54" ry="74" fill={i % 2 ? '#4E9A4A' : '#3B8440'} transform={`rotate(${-20 + i * 20} ${a + 20} ${-390 - tall + b})`} />)}
    <path d={`M-130 ${-350 - tall} L130 ${-350 - tall} L144 0 L-144 0 Z`} fill="#C59A62" /><path d={`M84 ${-350 - tall} L130 ${-350 - tall} L144 0 L100 0 Z`} fill="#A67C48" />
    <path d={`M-130 ${-350 - tall} L130 ${-350 - tall} L124 ${-316 - tall} L-124 ${-316 - tall} Z`} fill="#B58A54" />
  </g>
);
const Counter = ({ beat }) => (
  <svg width="1080" height="1920" style={{ position: 'absolute', inset: 0 }}>
    <rect x="0" y="640" width="1080" height="760" fill={beat === 1 ? '#C9D2CC' : '#E6ECE6'} />
    {Array.from({ length: 6 }, (_, i) => <rect key={i} x="0" y={660 + i * 130} width="1080" height="4" fill="#C8D2CA" />)}
    {Array.from({ length: 6 }, (_, i) => <rect key={i} x={90 + i * 190} y="640" width="4" height="760" fill="#C8D2CA" />)}
    <rect x="0" y="1380" width="1080" height="70" fill="#D8C39B" /><rect x="0" y="1380" width="1080" height="12" fill="#EAD9B6" /><rect x="0" y="1450" width="1080" height="470" fill="#8C7450" />
    {[200, 560, 900].map((x) => <rect key={x} x={x} y="1450" width="6" height="470" fill="#6F5A3C" />)}
    {beat === 1 && <g transform="translate(830 860)"><circle r="120" fill="#FDFCF8" stroke="#1C2B26" strokeWidth="12" />{Array.from({ length: 12 }, (_, i) => <rect key={i} x="-3" y="-104" width="6" height="18" fill="#1C2B26" transform={`rotate(${i * 30})`} />)}<rect x="-6" y="-62" width="12" height="70" rx="6" fill="#1C2B26" transform="rotate(200)" /><rect x="-4" y="-92" width="8" height="100" rx="4" fill="#1C2B26" transform="rotate(240)" /><circle r="10" fill={C.tomato} /></g>}
    {beat === 0 && <><Grocery x={250} /><Grocery x={600} tall={50} /></>}
    {beat === 1 && <g opacity="0.9"><rect x="130" y="1340" width="300" height="40" rx="6" fill="#B58A54" /><rect x="150" y="1318" width="260" height="26" rx="6" fill="#C59A62" /></g>}
    {/* the receipt runs off the counter */}
    {beat <= 1 && <g>
      <path d={beat === 0 ? 'M690 1120 Q760 1250 740 1385 L740 1790 L900 1790 L900 1385 Q920 1240 850 1120 Z' : 'M560 1392 L720 1385 L720 1790 L880 1790 L880 1385 L900 1378 L900 1392 Z'} fill="#FDFCF8" />
      {Array.from({ length: 9 }, (_, i) => <rect key={i} x={beat === 0 ? 762 : 742} y={1430 + i * 38} width={[110, 86, 100, 70, 112, 92, 78, 104, 60][i]} height="10" fill="#9CA29F" />)}
      <path d={`M${beat === 0 ? 740 : 720} 1790 l16 16 l16 -16 l16 16 l16 -16 l16 16 l16 -16 l16 16 l16 -16 l16 16 l16 -16 Z`} fill="#FDFCF8" />
    </g>}
  </svg>
);
const RECEIPT = [['app-recipe-spinach-quesadilla.jpg', 'Cheesy Spinach and Tomato Quesadilla', '20 min · about 410 cal'], ['app-recipe-garden-omelette.jpg', 'Garden Omelette with Feta and Tomato', '15 min · about 320 cal'], ['app-recipe-egg-muffins.jpg', 'Savory Breakfast Egg Muffins with Spinach and Cheese', '30 min · about 265 cal']];
const BoardC = ({ beat }) => (
  <AbsoluteFill style={{ background: '#0D1512' }}>
    <Counter beat={beat} />
    {beat === 2 && <><div style={{ position: 'absolute', left: 0, top: PANEL, width: 1080, height: 1260, background: 'rgba(6,16,11,0.45)', backdropFilter: 'blur(7px)' }} /><Slip title="GROCERY RECEIPT" lines={['EGGS', 'BABY SPINACH', 'TOMATOES', 'TORTILLAS', 'FETA', 'CHEDDAR']} ticked={4} /></>}
    {beat === 3 && <Cards recipes={RECEIPT} />}
    <Panel />
    {beat < 4 && <Tag text={['5:10 PM', '6:40 PM', '6:41 PM', '6:42 PM'][beat]} red={beat === 1} />}
    {beat === 0 && <Head a="The groceries are home." b="Dinner is not decided." size={84} />}
    {beat === 1 && <Head a="It is 6:40 and" b="nobody has a plan." />}
    {beat === 2 && <Head a="Scan the receipt" b="into iEatz." />}
    {beat === 3 && <Head a="It turns the receipt" b="into dinners." />}
    {beat === 4 && <EndCard />}
  </AbsoluteFill>
);

export const BOARDS = [['chicken', BoardA, 5], ['doorbell', BoardB, 5], ['receipt', BoardC, 5]];
export const BOARD_FRAMES = BOARDS.reduce((n, b) => n + b[2], 0);
export const Boards = () => {
  const frame = useCurrentFrame();
  let n = frame;
  for (const [, B, count] of BOARDS) { if (n < count) return <><B beat={n} /><Vignette strength={0.45} /><Grain frame={7} /></>; n -= count; }
  return null;
};
