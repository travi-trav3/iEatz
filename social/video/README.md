# iEatz animated shorts

Shorts that are drawn and animated in code. No camera footage and no b-roll. Started Dec 28 2026
after Travis asked for "animated videos from scratch", following the pilot below.

Engine: Remotion 4 (React, one component per film, every frame a pure function of the frame
number). It renders with the headless browser already in the cloud container and the system
ffmpeg. Remotion is free for individuals and for companies of three people or fewer; a larger
company needs a paid licence.

```bash
cd social/video && npm install
B=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion render src/index.jsx SpinachDeadline out/spinach-deadline.mp4 --browser-executable=$B --concurrency=4 --crf=18
npx remotion still  src/index.jsx SpinachDeadline out/f160.png --frame=160 --browser-executable=$B
```

A 13 second film renders in about 80 seconds.

- `src/kit.jsx` - brand colours, the self-hosted fonts (the render waits for every face), easing
  helpers, film grain, the brand mark, the word-by-word headline.
- `src/SpinachDeadline.jsx` - the pilot. One location, the inside of a fridge. The door shutting
  and opening is the cut and each cut jumps a few days.
- `public/` - fonts and the only photographs used: the iEatz app's own recipe photos.

## Rules that apply here

- The app never looks at a fridge (F-001). Nothing on screen may read as scanning the fridge. The
  first cut had light bars sweeping the shelf before the recipes and the reviewer read it as a
  scan. The person scans a receipt or types the food in, and the film shows that.
- No drawn app screens. Recipe names, minutes and calories are set exactly as the app's cards show
  them, with the app's own photo, and calories are called estimates.
- Reel safe zones: nothing to read in the top 250 px or the bottom 330 px.
- The first frame is the cover unless a cover is set. It has the headline fully on screen.
- Storyboard first: pull key frames, get them read by the `creative-reviewer` agent with no brief,
  then render the film.
- Sound is not baked in yet. Instagram music is attached in Buffer (F-030).

## Photoreal: Blender, driven from code (tested Dec 28 2026)

Travis asked for something "a little more photorealistic" than the drawn pilot, like the pelican
on a bicycle video. That video was Claude writing Blender Python (about 4,800 lines: mesh, rig,
feathers, drivetrain) and rendering 444 frames with Cycles on an RTX 5080 in 56 minutes, as its
maker reported.

- `blender/fridge_test.py` builds a fridge shelf in code (glass shelf, bowl of spinach, jar,
  carton, lemon, tomatoes), lights it with one bulb and renders it with Cycles. No downloaded
  models, no photographs.
- Setup that worked in the cloud container: `uv venv --python 3.13 .venv && uv pip install
  --python .venv/bin/python bpy==5.3.1` (about 1 GB), then `python blender/fridge_test.py out.png
  1080 96`.
- Measured here, 4 CPU cores and no graphics card: 61 s for 540x960 at 64 samples, 299 s for
  1080x1920 at 96 samples. A 12 second reel at 24 frames a second is 288 frames, about 24 hours
  on these CPUs. The reported pelican render was about 7.5 s a frame, roughly 40 times faster.
- So: photoreal stills can be made in the container today. Photoreal video needs a graphics card:
  Travis's own computer through Remote Control, or a rented cloud GPU.
- The test frame (`assets/social/pilots/blender-fridge-test-frame.png`) proves the light and the
  pipeline. The objects are a 20 minute sketch and are not at a shippable standard.

## Photoreal shorts made on the Mac (Dec 30 2026)

Three films: `SauceShelf`, `FridgePlan`, `SinceNoon`. Finished files are in `assets/social/animated/3d-*.mp4`.
Decisions and open points are in `OVERNIGHT-REPORT.md`.

- `blender/bkit.py` - shared materials, paper, lights, camera and the frame runner. 24 fps.
- `blender/p1_*.py`, `p2_*.py`, `p3_*.py` - one scene each. `src/Prints.jsx` with `prints.sh` makes the paper artwork.
- `blender/render.sh <script> <out folder> <width> <samples> <range>...` - renders in chunks, skips frames that exist,
  retries and checks for gaps. If a scene changes, move its old frames away first or they are kept.
- `build3d.sh <Composition> <sound script> <film id> <out name> "<review frames>" "<cue frames>"` - type, sound,
  loudness, spectrogram, review frames. About 20 seconds.
- `BK_CPU=1` is for layout checks only. Two GPU renders at once run out of memory on 16 GB.
- `BK_CHECK=110,122:151 python p2_fridge_plan.py ../out/x --frames 110` lists papers that cut into each other.
- `box()` bakes its location, so a rotation set on it later turns about the scene origin. The P3 tiles show the fix.

## Sound made in code (Dec 29 2026)

`audio/spinach_sound.py` writes the pilot's soundtrack as a WAV: a plucked tune, the fridge hum,
door thunks on each cut, a fly, a rewind sweep, a receipt printer, three pops for the recipes and a
closing chord. Cue times come from the film's frame constants. Nothing is sampled, so there is
nothing to licence and the file can go to TikTok, where Buffer cannot attach a sound.

```bash
python3 audio/spinach_sound.py /tmp/spinach.wav
npx remotion render src/index.jsx SpinachDeadlineTikTok out/silent.mp4 --browser-executable=$B
ffmpeg -i out/silent.mp4 -i /tmp/spinach.wav -map 0:v -map 1:a -c:v copy \
  -af "volume=4.3dB,alimiter=limit=0.84:level=false" -c:a aac -b:a 192k out/spinach-deadline-tiktok.mp4
```

Target -14 LUFS, peak at or under -1.5 dBFS (`ffmpeg -af ebur128=peak=true:framelog=quiet`).
Claude cannot hear the result: check cue timing on a spectrogram, and Travis listens before it
is scheduled.

## The films (F-035: one style, never one skeleton)

Each film has its own structure, its own way of counting, its own way of showing the app's answer
and its own sign-off. Write that line before building and check it matches no other film.

| Composition | Sound script | Structure |
|---|---|---|
| `SpinachDeadline` | `spinach_sound.py` | A fridge; the door is the cut and each cut jumps days; a rewind; end card |
| `ChickenNights` | `chicken_sound.py` | A table from above; four identical plates and notes; three real dishes arrive on one spinning plate; a label strip signs off |
| `DoorbellNights` | `doorbell_sound.py` | One held shot of a front door scored like sheet music: a note per delivery, then a rest; one dish through the window; the doormat signs off |
| `ReceiptScroll` | `receipt_sound.py` | One continuous scroll down a single receipt; dinners are coupons printed on it; the footer signs off |

`./build.sh <Composition> <sound script> <name> "<review frames>"` renders the picture, makes the
sound, mixes to -14 LUFS and pulls review frames into `out/<name>/`. Shared sound tools are in
`audio/kit.py`. Run one build at a time: two renders at once deadlocked on Dec 29.
