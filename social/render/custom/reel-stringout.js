#!/usr/bin/env node
// Builds the single source video ("stringout") that render-footage.js needs, from several phone
// clips, stills and app screen recordings. render-footage.js then adds the type, scrim and badge.
//
//   node custom/reel-stringout.js custom/stringouts/<name>.json
//
// Spec: { "out": "assets/video/raw/dec/<name>.mp4", "bg": "0E4A2A"?, "segments": [ ... ] }
// A segment is one of:
//   { "clip": "<file>", "in": s, "out": s, "speed": 1?, "mute": true? }  phone footage, filled to 1080x1920, own sound kept
//                                                                   (mute: silence it, for a cut out of an ad with a voiceover)
//   { "app":  "<file>", "in": s, "out": s, "speed": 1?, "y": 300?,  an app screen recording shown as a card on the brand
//     "blur": [[x, y, w, h], ...]?, "hold": s? }                 green, top at 690 px so the type sits above it.
//                                                                   y = first source row shown (crops the status bar);
//                                                                   blur = boxes in source pixels (card numbers, addresses);
//                                                                   hold = freeze the last frame for s more seconds (a
//                                                                   very short in/out plus hold shows one still screen)
//   { "still": "<image>", "dur": s }                                a photo, slow push-in
// Paths are relative to the repo root; raw footage lives in assets/video/raw (not in git).
// The app card only crops and scales the recording. Nothing on the app screen is drawn or changed,
// apart from the blur boxes, which hide personal details on a filmed receipt.
const fs = require('fs'), path = require('path'), os = require('os');
const { execFileSync } = require('child_process');
const REPO = path.resolve(__dirname, '../../..');
const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const W = 1080, H = 1920, CW = 800, CH = 1347, CX = 140, CY = 690, BG = spec.bg || '0E4A2A';
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'stringout-'));
const ff = (args) => execFileSync('ffmpeg', ['-v', 'error', '-y', ...args], { stdio: ['ignore', 'inherit', 'inherit'] });
const ENC = ['-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-b:a', '160k'];
// rounded-corner mask for the app card
const mask = path.join(tmp, 'mask.png');
execFileSync('convert', ['-size', `${CW}x${CH}`, 'xc:black', '-fill', 'white', '-draw', `roundrectangle 0,0 ${CW - 1},${CH + 80} 44,44`, mask]);
const parts = [];
spec.segments.forEach((s, i) => {
  const out = path.join(tmp, `p${String(i).padStart(2, '0')}.mp4`);
  const sp = s.speed || 1;
  if (s.clip) {
    const dur = (s.out - s.in) / sp;
    const at = []; let x = sp; while (x > 2) { at.push('atempo=2'); x /= 2; } while (x < 0.5) { at.push('atempo=0.5'); x *= 2; } at.push(`atempo=${x}`);
    ff(['-ss', String(s.in), '-t', String(s.out - s.in), '-i', path.join(REPO, s.clip), '-f', 'lavfi', '-t', String(dur), '-i', 'anullsrc=r=48000:cl=stereo',
      '-filter_complex', `[0:v]setpts=PTS/${sp},scale=${W}:${H}:force_original_aspect_ratio=increase,crop=${W}:${H},setsar=1,fps=30[v];[0:a]${at.join(',')}${s.mute ? ',volume=0' : ''},aresample=48000[a0];[a0][1:a]amix=inputs=2:duration=longest:normalize=0[a]`,
      '-map', '[v]', '-map', '[a]', '-t', String(dur), ...ENC, out]);
  } else if (s.app) {
    const hold = s.hold || 0, dur = (s.out - s.in) / sp + hold, y = s.y == null ? 300 : s.y;
    const blur = (s.blur || []).map(([bx, by, bw, bh], k) => `[b${k}in]split[b${k}a][b${k}b];[b${k}b]crop=${bw}:${bh}:${bx}:${by},boxblur=18:3[b${k}c];[b${k}a][b${k}c]overlay=${bx}:${by}[b${k}out]`);
    let chain = `[0:v]setpts=PTS/${sp},fps=30${hold ? `,tpad=stop_mode=clone:stop_duration=${hold}` : ''},pad=1206:3200:0:0:white[b0in]`;
    if (blur.length) { chain += ';' + blur.map((b, k) => b.replace(`[b${k}out]`, k === blur.length - 1 ? '[src]' : `[b${k + 1}in]`)).join(';'); } else chain = chain.replace('[b0in]', '[src]');
    ff(['-ss', String(s.in), '-t', String(s.out - s.in), '-i', path.join(REPO, s.app), '-loop', '1', '-i', mask, '-f', 'lavfi', '-t', String(dur), '-i', 'anullsrc=r=48000:cl=stereo',
      '-filter_complex', `${chain};[src]crop=1206:2031:0:${y},scale=${CW}:${CH}:flags=lanczos,format=rgba[card];[1:v]format=gray[m];[card][m]alphamerge[rc];color=c=0x${BG}:s=${W}x${H}:r=30[bg];[bg][rc]overlay=${CX}:${CY}:shortest=1,setsar=1[v]`,
      '-map', '[v]', '-map', '2:a', '-t', String(dur), ...ENC, out]);
  } else if (s.still) {
    ff(['-loop', '1', '-t', String(s.dur), '-i', path.join(REPO, s.still), '-f', 'lavfi', '-t', String(s.dur), '-i', 'anullsrc=r=48000:cl=stereo',
      '-filter_complex', `[0:v]scale=${W * 2}:${H * 2}:force_original_aspect_ratio=increase,crop=${W * 2}:${H * 2},zoompan=z='1+0.04*on/${Math.round(s.dur * 30)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${Math.round(s.dur * 30)}:s=${W}x${H}:fps=30,setsar=1[v]`,
      '-map', '[v]', '-map', '1:a', '-t', String(s.dur), ...ENC, out]);
  } else throw new Error(`segment ${i}: needs clip, app or still`);
  parts.push(out);
});
const list = path.join(tmp, 'list.txt');
fs.writeFileSync(list, parts.map(p => `file '${p}'`).join('\n'));
const dest = path.join(REPO, spec.out);
fs.mkdirSync(path.dirname(dest), { recursive: true });
ff(['-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', '-movflags', '+faststart', dest]);
let t = 0;
spec.segments.forEach((s, i) => { const d = s.still ? s.dur : (s.out - s.in) / (s.speed || 1) + (s.hold || 0); console.log(`${t.toFixed(2).padStart(6)} to ${(t + d).toFixed(2).padStart(6)}  ${s.clip || s.app || s.still}`); t += d; });
console.log(`wrote ${spec.out} (${t.toFixed(2)} s)`);
