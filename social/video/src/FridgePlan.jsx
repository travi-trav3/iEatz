// "Sunday you planned seven dinners. It is Wednesday." 13.5 seconds at 24 fps. Picture: blender/p2_fridge_plan.py.
// Structure: one push-in on a fridge door. Seven excuses bury the plan, everything falls at once, the only
// paper left is the receipt, and the dinners arrive as one printed sheet beside it. The sheet signs off.
import React from 'react';
import { useCurrentFrame, interpolate, Easing } from 'remotion';
import { C, F, ramp, easeIn } from './kit.jsx';
import { Plate } from './photoreal.jsx';

export const FP_TOTAL = 324;
export const NOTES = [28, 46, 61, 73, 83, 90, 95], DROP = 122, SAY = 152, SHEET = 206;
// where nothing moves, one frame is held
const HOLDS = [[0, 24], ...NOTES.map((n, i) => [n + 1, (NOTES[i + 1] || DROP + 4) - 4]), [150, 191], [208, FP_TOTAL]];
const source = (f) => { for (const [a, b] of HOLDS) if (f >= a && f < b) return a; return f; };

export const FridgePlan = () => {
  const f = useCurrentFrame();
  const o = { extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin) };
  const z = interpolate(f, [0, 122, 206, FP_TOTAL], [1, 1.09, 1.27, 1.335], { extrapolateRight: 'clamp' });
  const cy = interpolate(f, [0, 122, 206, FP_TOTAL], [960, 960, 985, 990], o), cx = interpolate(f, [0, 130, 206, FP_TOTAL], [540, 540, 522, 512], o);
  const shift = { x: cx * (1 - z) + (540 - cx), y: cy * (1 - z) + (935 - cy) * ramp(f, 122, 214, Easing.inOut(Easing.sin)) };
  const out = ramp(f, DROP - 1, DROP + 6, easeIn);
  const say = ramp(f, SAY, SAY + 9), scan = ramp(f, SAY + 17, SAY + 26), sayOut = ramp(f, 190, 196, easeIn);
  const big = { fontFamily: F.serif, letterSpacing: '-0.015em', color: C.paper, whiteSpace: 'nowrap', textShadow: '0 2px 26px rgba(8,22,26,0.45)' };
  return (
    <Plate film="p2" src={source(f)} frame={f} scale={z} origin="0 0" shift={shift}>
      {f < DROP + 7 && (
        <div style={{ ...big, position: 'absolute', left: 72, top: 262, fontSize: 112, lineHeight: 0.95, opacity: 1 - out }}>Sunday you planned<br />seven dinners.<br /><span style={{ fontStyle: 'italic', color: '#FFE08A' }}>It is Wednesday.</span></div>
      )}
      {f >= SAY && f < 197 && (
        <div style={{ ...big, position: 'absolute', left: 72, top: 640, fontSize: 132, lineHeight: 0.95, opacity: 1 - sayOut }}>
          <div style={{ opacity: say, transform: `translateY(${(1 - say) * 26}px)` }}>You still<br />have the<br />receipt.</div>
          <div style={{ opacity: scan, transform: `translateY(${(1 - scan) * 26}px)`, fontStyle: 'italic', color: '#FFE08A', marginTop: 22 }}>Scan it.</div>
        </div>
      )}
    </Plate>
  );
};
