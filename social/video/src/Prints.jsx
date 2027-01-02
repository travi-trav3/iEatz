// Flat artwork for the paper props in the Blender films: photo prints, a planner, receipts, labels.
// Rendered to PNG once (./prints.sh) and used as image textures in blender/p*.py.
// Dish names, minutes and calories are exactly what the app's own recipe cards show (photos.json).
import React from 'react';
import { AbsoluteFill, Composition, Img, registerRoot, staticFile } from 'remotion';
import { C, F, Mark, rng } from './kit.jsx';

const INK = '#141A16', GREY = '#5C625E';
// the crops from the app have white rounded top corners: zoom in and sit on the bottom edge to lose them
const Photo = ({ file, h, style }) => (
  <div style={{ width: '100%', height: h, overflow: 'hidden', position: 'relative', ...style }}>
    <Img src={staticFile('app/' + file)} style={{ position: 'absolute', left: '-6%', bottom: 0, width: '112%', height: '114%', objectFit: 'cover', objectPosition: '50% 100%' }} />
  </div>
);
const Brand = ({ size = 48, color = INK, bg = '#fff' }) => (
  <div style={{ display: 'flex', alignItems: 'center', gap: size * 0.36 }}>
    <Mark width={size * 1.05} body={C.green} handle={bg} /><span style={{ fontFamily: F.sans, fontWeight: 600, fontSize: size, color }}>iEatz Healthy</span>
  </div>
);

const DishPrint = ({ file, name, meta, bg = '#FDFCF8', photoH = 660 }) => (
  <AbsoluteFill style={{ background: bg, padding: 44 }}>
    <Photo file={file} h={photoH} />
    <div style={{ fontFamily: F.serif, fontSize: 100, lineHeight: 0.98, color: INK, marginTop: 36, letterSpacing: '-0.01em' }}>{name.map((l) => <div key={l} style={{ whiteSpace: 'nowrap' }}>{l}</div>)}</div>
    <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 62, color: C.green, marginTop: 24 }}>{meta}</div>
    <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 54, color: '#3A403C', marginTop: 8 }}>Calories are estimates.</div>
  </AbsoluteFill>
);

const P1Card = () => (
  <AbsoluteFill style={{ background: C.green, padding: '56px 60px', justifyContent: 'space-between' }}>
    <div style={{ display: 'flex', alignItems: 'center', gap: 24 }}><Mark width={62} body="#fff" handle={C.green} /><span style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 62, color: '#fff' }}>iEatz Healthy</span></div>
    <div style={{ fontFamily: F.serif, fontSize: 116, lineHeight: 0.98, color: '#fff' }}>Type in what<br />you have.</div>
    <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 50, color: '#fff' }}>Free on iOS and Android</div>
  </AbsoluteFill>
);

const DAYS = [['Mon', 'chicken soup'], ['Tue', 'quinoa bowls'], ['Wed', 'lemon chicken'], ['Thu', 'pepper stir fry'], ['Fri', 'homemade pizza'], ['Sat', 'chicken kebabs'], ['Sun', 'potato soup']];
const Planner = () => (
  <AbsoluteFill style={{ background: '#FBF9F2', padding: '100px 56px 50px' }}>
    <div style={{ fontFamily: F.serif, fontSize: 118, lineHeight: 1, color: C.greenDark }}>This week’s dinners</div>
    <div style={{ borderTop: `7px solid ${C.greenDark}`, marginTop: 24 }} />
    {DAYS.map(([d, t], i) => (
      <div key={d} style={{ display: 'flex', alignItems: 'center', height: 148, borderBottom: '3px solid #B9C2B8' }}>
        <div style={{ width: 200, fontFamily: F.sans, fontWeight: 600, fontSize: 60, color: C.greenDark }}>{d}</div>
        <div style={{ fontFamily: F.marker, fontSize: 74, color: '#1D2B55', transform: `rotate(${[-1, 0.6, -0.5, 0.8, -0.7, 0.4, -0.9][i]}deg)`, whiteSpace: 'nowrap' }}>{t}</div>
      </div>
    ))}
  </AbsoluteFill>
);

const Receipt = ({ items }) => {
  const r = rng(8); let bx = 0;
  return (
    <AbsoluteFill style={{ background: '#FBFAF6', padding: `${items.length > 6 ? 150 : 90}px 50px 56px`, fontFamily: F.mono, fontWeight: 500, color: INK }}>
      <div style={{ textAlign: 'center', fontSize: 74, letterSpacing: '0.06em' }}>GROCERIES</div>
      <div style={{ textAlign: 'center', fontSize: 36, color: GREY, marginTop: 6 }}>THANK YOU FOR SHOPPING</div>
      <div style={{ borderTop: '5px dashed #9AA09B', margin: '34px 0 24px' }} />
      {items.map(([n, q]) => <div key={n} style={{ display: 'flex', justifyContent: 'space-between', fontSize: 54, lineHeight: '86px', whiteSpace: 'nowrap' }}><span>{n}</span><span>{q}</span></div>)}
      <div style={{ borderTop: '5px dashed #9AA09B', margin: '24px 0 24px' }} />
      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 54 }}><span>ITEMS</span><span>{items.reduce((n, i) => n + Number(i[1]), 0)}</span></div>
      <svg width="700" height="120" style={{ margin: '44px auto 0', display: 'block' }}>{Array.from({ length: 58 }, (_, i) => { const w = 4 + Math.floor(r() * 4) * 4; const x = bx; bx += w + 3; return i % 2 || x > 690 ? null : <rect key={i} x={x} y="0" width={w} height="120" fill={INK} />; })}</svg>
    </AbsoluteFill>
  );
};

const Note = ({ words, bg, size = 190, ink = '#1B1B1E' }) => (
  <AbsoluteFill style={{ background: `linear-gradient(180deg, ${bg} 0%, ${bg} 80%, rgba(255,255,255,0.12) 100%), ${bg}`, alignItems: 'center', justifyContent: 'center' }}>
    <div style={{ fontFamily: F.marker, fontSize: size, lineHeight: 1.02, color: ink, textAlign: 'center', transform: 'rotate(-3deg)' }}>{words.map((w) => <div key={w}>{w}</div>)}</div>
  </AbsoluteFill>
);
const Menu = () => (
  <AbsoluteFill style={{ background: '#B8331F', padding: 50, alignItems: 'center', color: '#FBEFD9' }}>
    <div style={{ border: '6px solid #FBEFD9', width: '100%', height: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 20 }}>
      <div style={{ fontFamily: F.serif, fontSize: 200, lineHeight: 0.9 }}>Takeout</div>
      <div style={{ fontFamily: F.serif, fontStyle: 'italic', fontSize: 140, lineHeight: 0.9 }}>menu</div>
      <div style={{ width: 300, borderTop: '6px solid #FBEFD9', marginTop: 26 }} />
      <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 58, marginTop: 12 }}>WE DELIVER LATE</div>
    </div>
  </AbsoluteFill>
);

const SHEET = [
  ['app-recipe-lemon-herb-chicken-quinoa.jpg', ['Lemon Herb Grilled Chicken', 'with Quinoa and Spinach Salad'], '30 min · about 480 cal'],
  ['app-recipe-chicken-potato-skillet.jpg', ['Spicy Chicken', 'and Potato Skillet'], '35 min · about 500 cal'],
  ['app-recipe-stuffed-bell-peppers.jpg', ['Spinach & Cheese', 'Stuffed Bell Peppers'], '35 min · about 320 cal'],
];
const DinnerSheet = () => (
  <AbsoluteFill style={{ background: '#FDFCF8', padding: '92px 50px' }}>
    <div style={{ fontFamily: F.serif, fontSize: 104, lineHeight: 0.98, color: INK }}>Dinners from <span style={{ fontStyle: 'italic', color: C.green }}>that receipt</span></div>
    {SHEET.map(([f, n, m]) => (
      <div key={f} style={{ marginTop: 24 }}>
        <Photo file={f} h={286} />
        <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 53, lineHeight: 1.04, color: INK, marginTop: 14 }}>{n.join(' ').length > 45 ? n.map((l) => <div key={l}>{l}</div>) : n.join(' ')}</div>
        <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 48, color: C.green, marginTop: 4 }}>{m}</div>
      </div>
    ))}
    <div style={{ position: 'absolute', left: 50, right: 50, bottom: 34, borderTop: `6px solid ${C.green}`, paddingTop: 22 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}><Brand size={54} bg="#FDFCF8" /><span style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 52, color: '#3A403C' }}>Calories are estimates.</span></div>
      <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 45, color: INK, marginTop: 14 }}>Scan a receipt. Free on iOS and Android.</div>
    </div>
  </AbsoluteFill>
);

const Tape = () => (
  <AbsoluteFill style={{ background: C.green, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 34, color: '#fff', fontFamily: F.sans, fontWeight: 600, whiteSpace: 'nowrap' }}>
    <Mark width={66} body="#fff" handle={C.green} /><span style={{ fontSize: 88 }}>iEatz Healthy</span><span style={{ fontSize: 68, marginLeft: 26 }}>Free on iOS and Android</span>
  </AbsoluteFill>
);

// C2, the egg carton. Dishes, cards and pictures are made for the film (F-036): the food is blender/c2_food.py.
const RecipeCard = ({ file, name, min, needs, pos = '50% 50%' }) => (
  <AbsoluteFill style={{ background: '#FDFBF4' }}>
    <Img src={staticFile('made/' + file)} style={{ position: 'absolute', left: 36, top: 36, width: 928, height: 820, objectFit: 'cover', objectPosition: pos, filter: 'saturate(1.12) contrast(1.06) brightness(0.96)' }} />
    <div style={{ position: 'absolute', left: 50, right: 30, top: 884 }}>
      <div style={{ fontFamily: F.serif, fontSize: 118, lineHeight: 0.95, letterSpacing: '-0.015em', color: INK }}>{name.map((l) => <div key={l} style={{ whiteSpace: 'nowrap' }}>{l}</div>)}</div>
      <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 64, color: C.green, marginTop: 16 }}>{min}</div>
      <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 60, lineHeight: 1.1, color: '#262B27', marginTop: 6 }}>{needs.map((l) => <div key={l} style={{ whiteSpace: 'nowrap' }}>{l}</div>)}</div>
    </div>
  </AbsoluteFill>
);
const EggLabel = () => (
  <AbsoluteFill style={{ background: '#EFE3C2', alignItems: 'center', justifyContent: 'center' }}>
    <div style={{ fontFamily: F.marker, fontSize: 186, lineHeight: 1, color: '#1B1B1E', transform: 'rotate(-1.5deg) translateY(-6px)' }}>scrambled</div>
  </AbsoluteFill>
);
const EggStamp = () => (
  <AbsoluteFill style={{ background: '#fff', alignItems: 'center', justifyContent: 'center' }}>
    <Mark width={150} body="#000" handle="#fff" />
    <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 150, lineHeight: 1, letterSpacing: '-0.02em', color: '#000', marginTop: 20 }}>iEatz</div>
    <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 92, lineHeight: 1, color: '#000', marginTop: 4 }}>Healthy</div>
  </AbsoluteFill>
);

// C3, the couch. The snack, its card and its picture are made for the film: the food is blender/c3_food.py.
const SnackCard = () => (
  <AbsoluteFill style={{ background: '#FDFAF1' }}>
    <Img src={staticFile('made/c3-tortilla-crisps.jpg')} style={{ position: 'absolute', left: 0, top: 0, width: 1000, height: 800, objectFit: 'cover', objectPosition: '50% 60%', filter: 'saturate(1.10) contrast(1.02) brightness(1.08)' }} />
    <div style={{ position: 'absolute', left: 54, right: 40, top: 834 }}>
      <div style={{ fontFamily: F.serif, fontSize: 124, lineHeight: 0.93, letterSpacing: '-0.015em', color: INK, whiteSpace: 'nowrap' }}>Cinnamon<br />Tortilla Crisps</div>
      <div style={{ position: 'absolute', right: 14, top: 0, textAlign: 'right', fontFamily: F.sans, fontWeight: 600, fontSize: 62, lineHeight: 1.06, color: C.green }}>snack for two<br />15 min</div>
      <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 59, lineHeight: 1.2, color: '#262B27', marginTop: 40, letterSpacing: '-0.01em', whiteSpace: 'nowrap' }}>
        {['Brush tortillas with honey butter.', 'Dust with cinnamon and cut up.', 'Bake crisp. Dip in honey yogurt.'].map((t, i) => <div key={t} style={{ display: 'flex' }}><span style={{ color: C.tomato, width: 52, flexShrink: 0 }}>{i + 1}</span>{t}</div>)}
      </div>
    </div>
  </AbsoluteFill>
);
const ThrowLabel = () => (
  <AbsoluteFill style={{ background: C.green, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 30 }}>
    <div style={{ position: 'absolute', inset: 22, border: '5px dashed rgba(255,255,255,0.55)' }} />
    <Mark width={112} body="#fff" handle={C.green} /><div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 132, lineHeight: 0.98, letterSpacing: '-0.02em', color: '#fff' }}>iEatz<br />Healthy</div>
  </AbsoluteFill>
);

// C5, the gym bag. The cereal is nobody's brand. The dish, its card and its picture are made for the film: the food is blender/c5_food.py.
const Hoop = ({ x, y, r, rot = 0, k = 1 }) => <g transform={`translate(${x} ${y}) rotate(${rot}) scale(1 ${k})`}><circle r={r} fill="none" stroke="#B8742A" strokeWidth={r * 0.72} /><circle r={r * 1.05} fill="none" stroke="#DDA04E" strokeWidth={r * 0.42} /><path d={`M ${-r} ${-r * 0.2} A ${r} ${r} 0 0 1 ${r * 0.3} ${-r}`} fill="none" stroke="#F4CD8A" strokeWidth={r * 0.16} strokeLinecap="round" /></g>;
const CerealFront = () => (
  <AbsoluteFill style={{ background: '#F7BE1B' }}>
    <svg width="1000" height="1432" style={{ position: 'absolute' }}>
      <path d="M0 0H1000V560Q500 720 0 470Z" fill="#D8281C" />
      <ellipse cx="500" cy="1290" rx="430" ry="270" fill="#2A63B8" /><ellipse cx="500" cy="1050" rx="430" ry="128" fill="#3B7AD3" /><ellipse cx="500" cy="1058" rx="392" ry="104" fill="#FFF8EA" />
      {[[230, 1040, 44, 10, .5], [350, 1000, 46, -20, .55], [330, 1095, 48, 30, .5], [470, 1040, 50, 0, .5], [590, 985, 46, 20, .55], [590, 1095, 50, -14, .5], [720, 1030, 48, 8, .5], [800, 1070, 40, -20, .5], [460, 965, 42, 15, .5], [690, 1115, 40, 8, .5]].map(([x, y, r, a, k], i) => <Hoop key={i} x={x} y={y} r={r} rot={a} k={k} />)}
      <Hoop x={250} y={790} r={56} rot={20} k={0.8} /><Hoop x={770} y={820} r={60} rot={-30} k={0.7} /><Hoop x={520} y={760} r={50} rot={40} k={0.85} />
    </svg>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 120, textAlign: 'center', fontFamily: '"Arial Rounded MT Bold", sans-serif', fontWeight: 700, fontSize: 226, letterSpacing: '-0.03em', lineHeight: 1, color: '#FFF8EA', textShadow: '0 12px 0 #8E1510', transform: 'rotate(-4deg)' }}>CEREAL</div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 368, textAlign: 'center', fontFamily: '"Arial Rounded MT Bold", sans-serif', fontWeight: 700, fontSize: 84, color: '#FFD84A', transform: 'rotate(-4deg)' }}>crunchy honey rings</div>
  </AbsoluteFill>
);
const CerealSide = () => (
  <AbsoluteFill style={{ background: '#D8281C' }}>
    <div style={{ position: 'absolute', left: 50, right: 50, top: 520, height: 800, background: '#FFF8EA', borderRadius: 18 }} />
    {Array.from({ length: 11 }, (_, i) => <div key={i} style={{ position: 'absolute', left: 86, width: i % 3 ? 250 - (i % 4) * 26 : 250, top: 570 + i * 64, height: i % 5 ? 14 : 26, background: '#3a2b22', opacity: 0.75 }} />)}
    <div style={{ position: 'absolute', left: 0, right: 0, top: 130, textAlign: 'center', fontFamily: '"Arial Rounded MT Bold", sans-serif', fontWeight: 700, fontSize: 92, color: '#FFF8EA' }}>CEREAL</div>
  </AbsoluteFill>
);
const BagTag = () => (
  <AbsoluteFill style={{ background: C.green, alignItems: 'center', justifyContent: 'center' }}>
    <Mark width={170} body="#fff" handle={C.green} />
    <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 158, lineHeight: 0.96, letterSpacing: '-0.03em', color: '#fff', textAlign: 'center', marginTop: 34 }}>iEatz<br />Healthy</div>
  </AbsoluteFill>
);
// Protein worked out from the ingredients, three bowls: 1 lb of 93% lean turkey 85 g, a can of kidney beans 21, a can of tomatoes 3,
// a cup of corn 4, half a cup of Greek yogurt 10. That is 123 g, 41 a bowl. Shown as "about 40 g" and called an estimate.
const DinnerCard = () => (
  <AbsoluteFill style={{ background: '#FDFAF1' }}>
    <Img src={staticFile('made/c5-turkey-chili.jpg')} style={{ position: 'absolute', left: 0, top: 0, width: 1000, height: 745, objectFit: 'cover', objectPosition: '50% 46%', filter: 'saturate(1.06) contrast(1.03) brightness(1.06)' }} />
    <div style={{ position: 'absolute', left: 50, right: 40, top: 774 }}>
      <div style={{ fontFamily: F.serif, fontSize: 138, lineHeight: 0.92, letterSpacing: '-0.02em', color: INK, whiteSpace: 'nowrap' }}>Leg Day<br />Turkey Chili</div>
      <div style={{ position: 'absolute', right: 10, top: 12, textAlign: 'right', fontFamily: F.sans, fontWeight: 600, fontSize: 66, lineHeight: 1.06, color: '#14713B' }}>30 min</div>
      <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 74, lineHeight: 1.05, letterSpacing: '-0.02em', color: '#14713B', marginTop: 28, whiteSpace: 'nowrap' }}>about 40 g protein a bowl*</div>
      <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 55, lineHeight: 1.14, letterSpacing: '-0.01em', color: '#262B27', marginTop: 16, whiteSpace: 'nowrap' }}>ground turkey, kidney beans, corn,<br />tomatoes, green onion, Greek yogurt</div>
      <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 54, letterSpacing: '-0.01em', color: '#262B27', marginTop: 12 }}>*Estimate. Recipe makes 3 bowls.</div>
    </div>
  </AbsoluteFill>
);

const P2_ITEMS = [['CHICKEN BREAST', '2'], ['BABY SPINACH', '1'], ['QUINOA', '1'], ['LEMONS', '2'], ['POTATOES', '1'], ['CHERRY TOMATOES', '1'], ['BELL PEPPERS', '4'], ['MOZZARELLA', '1'], ['PARSLEY', '1']];
const P3_ITEMS = [['CHICKEN BREAST', '2'], ['BACON', '1'], ['BABY SPINACH', '1'], ['TOMATOES', '1'], ['OLIVE OIL', '1'], ['BREAD', '1']];
const NOTES = [['pizza', ['pizza?'], '#F6DC58'], ['leftovers', ['leftovers'], '#F49AB0', 134], ['cereal', ['cereal'], '#8FD0EE'], ['tired', ['too', 'tired'], '#F9B25B'], ['toast', ['toast'], '#BBDD6E'], ['eggs', ['eggs', 'again'], '#F6DC58']];

const All = [
  ['p1-print', 1200, 1150, () => <DishPrint file="app-recipe-spinach-quesadilla.jpg" name={['Cheesy Spinach', 'and Tomato Quesadilla']} meta="20 min · about 410 cal" />],
  ['p1-card', 900, 640, P1Card],
  ['p2-planner', 1200, 1370, Planner],
  ['p2-receipt', 800, 1640, () => <Receipt items={P2_ITEMS} />],
  ['p2-menu', 900, 1200, Menu],
  ['p2-sheet', 1200, 1860, DinnerSheet],
  ...NOTES.map(([k, w, bg, sz]) => [`p2-note-${k}`, 800, 800, () => <Note words={w} bg={bg} size={sz || (w.length > 1 ? 210 : 205)} />]),
  ['p3-receipt', 800, 1380, () => <Receipt items={P3_ITEMS} />],
  ['p3-photo', 1200, 780, () => <AbsoluteFill style={{ background: '#FDFCF8', padding: 40 }}><Photo file="app-recipe-bacon-wrapped-chicken.jpg" h={700} /></AbsoluteFill>],
  ['p3-tape', 1640, 156, Tape],
  ['c2-card-tomato', 1000, 1414, () => <RecipeCard file="c2-tomato-eggs.jpg" name={['Saucy Tomato', 'Skillet Eggs']} min="25 min" needs={['2 eggs, canned tomatoes,', 'onion, parsley']} />],
  ['c2-card-potato', 1000, 1414, () => <RecipeCard file="c2-potato-eggs.jpg" name={['Crispy Potatoes', 'with Jammy Eggs']} min="35 min" needs={['2 eggs, potatoes,', 'onion, parsley']} />],
  ['c2-label', 1000, 300, EggLabel],
  ['c2-stamp', 600, 600, EggStamp],
  ['c3-card', 1000, 1434, SnackCard],
  ['c3-label', 900, 420, ThrowLabel],
  ['c5-box-front', 1000, 1432, CerealFront],
  ['c5-box-side', 420, 1432, CerealSide],
  ['c5-tag', 660, 829, BagTag],
  ['c5-card', 1000, 1408, DinnerCard],
];
registerRoot(() => <>{All.map(([id, w, h, comp]) => <Composition key={id} id={id} component={comp} width={w} height={h} fps={24} durationInFrames={1} />)}</>);
