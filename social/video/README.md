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
