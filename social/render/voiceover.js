#!/usr/bin/env node
// Voiceover line in the cloned team voice (F-032), written to assets/audio/vo-<post-file>.mp3.
//
//   node voiceover.js <post-file> "The line to say."            one line, 3 to 6 seconds
//   node voiceover.js <post-file> "The line." --take 2          a second take: vo-<post-file>-2.mp3
//   node voiceover.js <post-file> "The line." --direction "deadpan, tired"
//                                    how to say it; the direction is acted, never spoken
//   node voiceover.js <post-file> "The line." --preset d        Travis's second choice (Eleven v3)
//
// Write the app name as Eye-Eats, followed by a word that does not start with "s".
// Delivery was picked by ear by Travis on Dec 21 2026: preset e first, d second. The defaults
// sounded robotic. A pause is written into the line itself: "away... scan the receipt."
//
// The key is read from ELEVENLABS_API_KEY and never lives in this repo. In the cloud environment
// the network proxy adds the real key, so set ELEVENLABS_API_KEY=proxy-injected for the command.
// The request goes through curl because Node's fetch does not use that proxy.
//
// Nobody can check the result but a person: Travis listens to every take before it is used.
const { execFileSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const VOICE = process.env.ELEVENLABS_VOICE_ID || 'xiQbvlKLp3dAJL4cf40M'; // "Travis", instant clone
const PRESETS = {
  e: { model_id: 'eleven_v3_conversational', voice_settings: { stability: 0.3, similarity_boost: 0.8 } },
  d: { model_id: 'eleven_v3', voice_settings: { stability: 0.5, similarity_boost: 0.8 } },
};
const args = process.argv.slice(2);
const takeAt = args.indexOf('--take');
const take = takeAt > -1 ? args.splice(takeAt, 2)[1] : null;
const opt = (name) => { const i = args.indexOf(name); return i > -1 ? args.splice(i, 2)[1] : null; };
const direction = opt('--direction');
const preset = PRESETS[opt('--preset') || 'e'];
if (!preset) { console.error('--preset is e or d'); process.exit(1); }
const MODEL = preset.model_id;
const [file, text] = args;

if (!file || !text) { console.error('usage: node voiceover.js <post-file> "line" [--take n] [--direction "how to say it"] [--preset e|d]'); process.exit(1); }
if (!process.env.ELEVENLABS_API_KEY) { console.error('ELEVENLABS_API_KEY is not set (cloud: use the placeholder proxy-injected)'); process.exit(1); }
if (text.length > 220) { console.error(`line is ${text.length} characters; a voiceover is one or two short sentences`); process.exit(1); }

const out = path.resolve(__dirname, '../../assets/audio', `vo-${file}${take ? `-${take}` : ''}.mp3`);
const body = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'vo-')), 'body.json');
fs.writeFileSync(body, JSON.stringify({ text: direction ? `[${direction}] ${text}` : text, ...preset }));
try {
  execFileSync('curl', ['-sS', '--fail-with-body', '-X', 'POST',
    `https://api.elevenlabs.io/v1/text-to-speech/${VOICE}?output_format=mp3_44100_128`,
    '-H', `xi-api-key: ${process.env.ELEVENLABS_API_KEY}`, '-H', 'Content-Type: application/json',
    '--data-binary', `@${body}`, '-o', out], { stdio: ['ignore', 'inherit', 'inherit'] });
} catch (e) {
  if (fs.existsSync(out)) { console.error(fs.readFileSync(out, 'utf8').slice(0, 400)); fs.unlinkSync(out); }
  process.exit(1);
}
const secs = execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out]).toString().trim();
console.log(`OK ${path.relative(process.cwd(), out)} ${(+secs).toFixed(1)}s, ${text.length} characters, voice ${VOICE}, model ${MODEL}${direction ? `, direction "${direction}"` : ''}`);
