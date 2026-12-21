# assets/audio

> **Since Nov 4 2026 the usual path is Buffer's Music picker** (F-012): Claude picks 2 or 3
> tracks per reel, Travis adds one in Buffer's editor. See `social/reference/REEL-SOUND.md`.
> What follows is the fallback, for a voiceover or for a reel that has to auto-publish with a
> bed baked into the file.

Sound for reels. `render-motion.js` mixes these into the MP4 so reels keep auto-publishing through
Buffer: Instagram's API cannot attach library music, and it posts audio inside the file as
"original audio".

## What goes here
- **Music beds: Meta Sound Collection only**, downloaded from Meta Business Suite. iEatz is an
  Instagram business account, and business accounts are only cleared for that library, not for
  the trending songs a personal account sees. The license covers Meta platforms, so a reel with a
  bed goes to Instagram and Facebook only: never reuse that MP4 on Pinterest, TikTok or YouTube.
- **Voiceovers:** your own voice, recorded as a phone voice memo (`.m4a` is fine), or an AI
  voice that sounds human (F-032, Dec 20 2026). One take of the reel's headline and one line
  after it, 3 to 6 seconds.
- `fixtures/` holds generated test signals for `batches/v2-audio-smoke.json`. Never publish them.

An AI voiceover comes from `social/render/voiceover.js`, which writes `vo-<post-file>.mp3` here in
the cloned "Travis" voice on ElevenLabs:
```
ELEVENLABS_API_KEY=proxy-injected node voiceover.js o04-ig-reel "New year, same fridge."
```
Add `--direction "deadpan, tired"` to steer how a line is said, and write a pause into the line
with `...`. Travis picked the delivery by ear on Dec 21 2026: the script's default first,
`--preset d` second. Always read the printed duration, a direction can add a second or more.

Write the app name as `Eye-Eats` in a line, and follow it with a word that does not start with
"s" ("Eye-Eats told me"), or the model says "I'd" or drops the last sound (Travis, Dec 21).
After a render, transcribe the finished reel with word timings and check every line starts where
the batch says. A level check alone missed lines landing on top of each other on Dec 21.

In a footage batch (`render-footage.js`) add
`"voice": { "file": "vo-<post-file>.mp3", "at": 0.3, "aiGenerated": true }` to the post. The clip's
own sound ducks under the line. The key is a network secret on the cloud environment and is never in this repo. Travis listens
to every take before it goes into a reel, and a post with an AI voice sets the AI-generated flag.

Name files for what they are: `bed-<mood>-<source-id>.mp3`, `vo-<post-file>.m4a`.

## Using it in a batch
```json
"motion": { "duration": 8, "fps": 24,
  "audio": { "bed": "bed-warm-acoustic-12345.mp3", "license": "Meta Sound Collection #12345",
             "voice": "vo-o04-ig-reel.m4a", "voiceAt": 0.3, "bedDb": -8 } }
```
- `bed` needs `license` or the render fails. The bed loops or trims to the reel, fades in over
  0.3 s and out over the last 1.2 s.
- Voice and bed are loudness-matched before mixing, so `bedDb` (default -8) is the bed's level
  under the voice whatever the files' own levels; the bed also ducks while the voice speaks.
- The mix is normalized to -14 LUFS / -1.5 dBTP, AAC 128k 48 kHz. The render line prints
  `audio=bed+voice mean=… max=…` and fails on clipping or a near-silent track.
- The renderer cannot judge taste. Listen to every reel with sound before it is scheduled.
