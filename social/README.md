# iEatz Healthy — Social Content Production System

Durable home for the iEatz social graphics pipeline (Instagram + Pinterest).
Everything a future session needs to design, render, QA, host, and schedule posts.
`CONTROL_CENTER.md` is the playbook for a new session; read it first, then `feedback/RULES.md`.

## Layout
```
social/
  CONTROL_CENTER.md     ← master prompt for a new session (brand, rules, IDs, workflow)
  README.md             ← this file
  manifest/             ← Buffer ledgers, one per batch (the scheduling source of truth)
  feedback/             ← Travis's Buffer notes → RULES.md (read before every batch), banned phrases, log
  hooks-backlog.md      ← "Send this to" hooks waiting for approval (nothing renders from here)
  reference/            ← design exports kept read-only (ig-send-this: the approved layout; nothing renders from here)
  render/               ← the render harness (Playwright + sharp + ffmpeg)
    templates.js        ← THE shell registry (every shell, its surface, default footer, motion)
    base.css            ← design tokens + ALL shell CSS (single source)
    fonts.css + fonts/  ← self-hosted Instrument Serif, Inter Tight, JetBrains Mono, Permanent Marker
    doc.js              ← page builder shared by both renderers (fonts check, text fit, carousels)
    grade.js            ← render-time photo grade (v2 batches), cached in .grade-cache/
    render-batch.js     ← static PNGs:  node render-batch.js batches/<batch>.json
    render-motion.js    ← reels (MP4): node render-motion.js batches/<batch>.json
    ledger.js           ← loads a ledger or render batch for the gates (joins renderBatch)
    diversity-gate.js   ← the set gate (truth, rationale, own-first photos, tracks); also runs the copy gate
    photo-usage.js      ← the photo supply in priority order (own, never-used, rested); run it Monday
    copy-gate.js        ← copy rules as code; copy-allowlist.txt = allowed capitals
    contact-sheet.js    ← per-channel montage; --with-live = the IG grid as it will look
    compat-check.js     ← re-renders legacy batches and byte-compares with committed PNGs
    batches/            ← render batches (posts as data, not code); fixtures/bad.json
    legacy/             ← retired one-off scripts (reference only; do not extend)
```
Rendered PNGs/MP4s are copied to `../assets/pinterest/` and `../assets/social/` for hosting.

## Run (one command each)
```bash
cd social/render && npm install          # playwright-core + sharp; never `playwright install`
node render-batch.js batches/<batch>.json            # PNGs -> out/<batch>/ (carousels: <file>--01.png ...)
node render-motion.js batches/<batch>.json           # posts with "motion" -> out/<batch>/<file>.mp4 + <file>-cover.png
node diversity-gate.js ../manifest/<batch>.json      # set + copy gates (--soft-format is a no-op since Nov 2026)
node copy-gate.js ../manifest/<batch>.json           # copy gate alone
node contact-sheet.js ../manifest/<batch>.json --with-live   # per-channel sheets + IG grid with the last 9 live posts
node compat-check.js                                 # sep-10-16 must stay byte-identical
```
Chromium: `PW_CHROMIUM` or the `/opt/pw-browsers/chromium*` glob. Motion needs an ffmpeg with
libx264: `$FFMPEG`, else Playwright's bundled build (VP8 only, so it is skipped), else the system
`ffmpeg` (`brew install ffmpeg` / `apt-get install ffmpeg`). Photos resolve from `../../assets/photos`.

Smoke tests: `node render-batch.js batches/v2-smoke.json` (every shell at 1080x1350, 1000x1500,
1080x1920: 70 PNGs, all `OK`), `node render-motion.js batches/v2-motion-smoke.json` (three silent MP4s
under 2 MB), `node render-motion.js batches/v2-audio-smoke.json` (bed+voice, bed only, voice only; all
`OK` with AAC audio), and both gates pass on `batches/v2-smoke.json` and fail on `batches/fixtures/bad.json`.

## Batch JSON
```json
{ "name": "sep-28-oct-4", "createdAt": "2026-09-25",
  "posts": [ { "file": "…", "w": 1080, "h": 1350, "template": "poster", "footer": "badge-tr", "…props": "…" },
             { "file": "…", "w": 1080, "h": 1350, "slides": [ { "template": "poster", "…": "…" }, { "template": "recipephoto", "…": "…" } ] },
             { "file": "…", "w": 1080, "h": 1920, "template": "receipt", "motion": { "duration": 8, "fps": 24 }, "…": "…" } ] }
```
- **Sizes:** Instagram 1080x1350, Pinterest 1000x1500, story/reel 1080x1920. Every shell renders at all three;
  9:16 frames keep type out of the top 250 px and bottom 330 px (platform UI).
- **v2 batches** (`createdAt` >= 2026-09-25): photos are graded (per-post `"grade": false` opts out;
  `app-*.jpg` never graded), `"grain": true` adds the film grain layer, and every photo-bearing post or
  slide needs `photoClaim` (what the photo literally shows) or the render line fails. Older batches
  render exactly as before.
- **footer** (every shell except `ad*`): `badge-url` (legacy row) | `badge-bl` | `badge-br` | `badge-bc` | `badge-tl` |
  `badge-tr` | `none`. Never `badge-url` on Instagram; no position on two adjacent posts or > 50% of a batch.
- **Safe zone:** any element with `data-safe="<pad px>[,<max bottom fraction>]"` must sit inside the pad
  and above that fraction of the frame after fonts load, and no word may overflow its box; a violation
  fails the render line (`safe=FAIL: ...`). Shells use it instead of shrinking copy silently.
- **eyebrow**: optional on every shell; absent or empty omits it and its margin.
- **headSize** overrides the headline size on bleed/poster/receipt/collage. Headlines marked
  `data-fit` (poster, receipt, split seam) shrink to fit their box automatically.

## Shells
Current kit (surface in brackets; the gate reads it):

| shell | surface | props | default footer |
|---|---|---|---|
| `receipt` | dark | `store`, `meta`, `lines[{item,price}]` ≤6, `moreCount`, `total`, `dishes[{name,when}]` ≤4, `head` (one `<em>`), `sticker`? | badge-br · **motion** |
| `poster` | paper | `head` (≤1 `<span class="u">` tomato underline, ≤1 `<span class="i">` green italic), `body`, `readout[{label,value}]` ≤3, `strip` | badge-tr · **motion** |
| `collage` | paper-deep | `cards[{photo,w,h,x,y,rot,tape?,objPos?}]` 2–3, `notes[{text,x,y,big?}]`, `arrow{text,x,y}`?, `price{text,x,y}`?, `head`, `grain` (default true). Positions are px on the 1080x1350 frame; other sizes scale by width, centered | badge-tl |
| `split` | photo-bleed | `top{photo,objPos,label}`, `bottom{photo,objPos}`, `seam`, `cap` (`<b>` = mono saffron) | badge-br |
| `thread` | mint / photo-bleed | `bg`: `"mint"` or `{photo,objPos}`, `head`?, `sub`? (sans subheader under the head, Nov 2026), `msgs[]` ≤8 bubbles: `{who,text}` (who = them or me), `{who:"me",photo}`, `{time}`; `foot` | badge-br |
| `sharpie` | photo-bleed | `photo`, `objPos`, `head` (≤24 chars, marker caps), `marks[{x,y,rx,ry,label,labelSide}]` 1–4, `arrows[{x1,y1,x2,y2}]`?, `ink` (`#0A0F0C` or `#fff`), `shade`? (auto). Marks are in 1080x1350 photo space; a mark cropped out at another size throws | badge-br |
| `punchline` | photo-bleed | `photo`, `objPos`, `head` (serif on a dark top scrim, `<em>` = mint italic), `sub`?, `headSize`?, `mark{x,y,rx,ry}`? (pen ring), `arrows[]`?, `label{text,x,y,rot}`? (marker), `ink`? (tomato), `card{head, body?, tag?, badge?}` (taped paper card at the bottom with the answer; the badge sits in the card). Sight gags: the question on top, the gag circled, the answer on the card | none (badge in card) |
| `sendthis` | paper (cream) / dark (green) | `hook` (plain text, ≤16 words / 120 chars, `\n` = intentional break, never names the app), `payoff` (italic, ≤12 words, ≤2 lines), `variant` `cream` \| `green`, `showRule`? (hairline between them). Lowercase except `copy-allowlist.txt` capitals; no dashes, emoji or hashtags. Hook size tiers 124/110/98 px by length, then the safe-zone assertion. **1080x1350 only** (the pillar has no Pinterest variant). Reference: `../reference/design-system/ig-send-this/` | badge-bc |
| `bleed` | photo-bleed | `photo`, `objPos`, `eyebrow`, `head`, `sub`, `headSize` | badge-url · **motion** |
| `recipephoto` | paper | `photo`, `objPos`, `eyebrow`, `head`, `ings[]`, `method` | badge-url |
| `footage` | photo-bleed (transparent) | `video` (assets/video/raw, gitignored), `trim`?, `hold`?, `speed`?, `overlays[{head,sub?,eyebrow?,from,to?}]`, `footageClaim`. Rendered by `render-footage.js`, not `render-batch.js`: one transparent type layer per beat composited over the real clip with ffmpeg, the clip's own sound kept. **1080x1920** | badge-br |
| `steps` | paper | `photo`, `objPos`, `photoClaim`, `eyebrow`?, `head`, `steps[]` 2–4 (`<b>` = key ingredient), `readout[{label,value}]` ≤3. The carousel interior that shows the dish: photo band on top, numbered steps, mono readout | none (interior) · badge-bl standalone |
| `list` | paper | `eyebrow`, `head`, `items[{t,s}]`, `readout[]`? Interior rule (Oct 22): at most one `list` slide per carousel, and only with a `readout` | badge-url |
| `device` | mint | `photo` (`app-*.jpg` only: real screens), `eyebrow`, `head`, `cap` | badge-url |
| `photo` / `igphoto` | paper | `photo`, `eyebrow`, `head`, `chips[]` | badge-url |
| `stat` | paper | `eyebrow`, `stat`, `statSub`, `statBody` | badge-url |
| `quotedark` | dark | `photo`, `eyebrow`, `quote`, `attr` (approved testimonials only) | badge-url |
| `ad*` | — | Meta ad shells, unchanged | own |

**Carousel** is a container, not a shell: `slides[{template,...props}]`, 2–10 slides, all at the post's
size. The cover must be `poster`, `sharpie` or `split`; slides 2+ get an `n / total` pager top-right
(mono) and default to `footer: "none"` (`badge-tr` is refused there). Output `<file>--01.png` … and the
ledger carries `slides: [...]` in order.

**Motion**: `motion: { duration, fps, timeline? }` on a `receipt`, `poster` or `bleed` post at 1080x1920.
Each shell's `setT(t)` is a pure function of time: receipt prints line by line, then dishes, sticker,
headline; poster draws the underline, counts the readout up, fills the strip; bleed zooms 1.06x while
the headline reveals word by word. Silent-safe: every word is on screen by the end.
`timeline` overrides any phase with `[start, end]` seconds. `audio: { bed, license, voice, voiceAt,
bedDb }` bakes a Meta Sound Collection bed and/or a voiceover into the file (rules and licensing in
`assets/audio/README.md`); without it the reel has no audio track. Music itself is added by Travis in
Buffer's editor from Claude's picks (F-012, `reference/REEL-SOUND.md`); a baked bed is the fallback
for a reel that has to publish without him.

**Deprecated** (kept so old batches re-render; the gate warns on any use): `statdark` (use `poster`),
`recipe` (text-only; use `recipephoto`), `quote` (paper; use `quotedark`).

### Rationale fields (F-004, Oct 22 2026; hook type Nov 2026)
Every post in a batch created from Oct 22 carries `why` (the insight or joke in one sentence) and
`app` (where a real capability enters: receipt import, add what you have, a recipe with calories
and protein, the Instacart hand-off, the cookbook); from Oct 30 also `hookType` (problem |
promise | surprise, F-007). `copy-gate.js` refuses a post without them,
refuses an `app` line that names no capability, and refuses a `thread` whose reply bubbles never
show what iEatz did. The gate prints the rationale table; read it before the renders.

### Composition rules enforced at render (Oct 22 2026)
- **Carousel interiors show the food.** Every slide after the cover carries a photo or a
  `readout`; at most one slide is a bare `list`. `expand()` in `doc.js` refuses the carousel
  otherwise (batches created before Oct 22 are exempt so they still re-render).
- **An underlined phrase never wraps.** `.u` is `white-space:nowrap`; the fit script shrinks the
  headline until the phrase sits on one line, and the render fails if it still wraps.
- **Headlines run to 4 lines at most** (`.po-head`, `.th-head`, `.bhead`, `.cc-head`, list and
  steps heads); longer fails the render line.
- **Poster and thread are one block.** The headline and its body row are centred in the frame
  (`po-fill` / `th-fill` take the slack) instead of headline top, void, footnote bottom.
- **The badge has one home per surface** (`FOOTER_HOME` in `templates.js`): paper, deep paper,
  mint and dark shells bottom-left; photo shells stamp bottom-right; carousel interiors none;
  sendthis centred. The diversity gate fails any other position on posts from Oct 26; the old
  "rotate the footer" rules (adjacency, 50% cap) are gone.
- **Flagged photos are refused.** `photos.json` `flag` of `low-res` (under 1600 px),
  `empty-scene` or `no-consent` fails the render; pick another shot. The `brand-in-frame` flag was
  retired Oct 30 2026 (a logo in frame is fine); the brands are listed in the photo's `note`.

## Gates
- **Set gate** (`diversity-gate.js`, the old name kept so every runbook works): per channel, in
  publish order. Ledger/render mismatches; the copy gate; no near-duplicate message (two comment-COOKBOOK asks are exempt, and so are the
  `variantOf` cuts already in older ledgers); no hero reuse in a
  channel's set; the badge in its home position and never `badge-url` on Instagram; **from 2026-11-15
  our own photos first: a stock photo fails only while an own photo is free** (F-008; `node
  photo-usage.js` prints the supply: own, never-used, rested 60+ days, recent, unusable);
  a photo reused inside 30 days warns; **every reel due
  from 2026-11-09 carries `sound`: 2 or 3 picks, each with a title, a `why` and a `source`
  (`virlo-niche`, `virlo-platform` or `fit`), plus at least one search term for Buffer's music
  picker** (F-012; reels due Nov 2 to 8 still name a `track`, F-009, retired); **from 2026-11-09 a
  reel with `variantOf` fails** (no hook-variant cuts while Trial Reels are unavailable, F-013).
  The gate never checks that the music is on: nothing can read it back. **From 2026-11-09 every Instagram post has a `firstComment`** (20 words at most, no hashtag or
  link, never COOKBOOK on a comment-COOKBOOK post; F-015).
  Warnings: a reel with no `fit` sound pick, deprecated shells, a hero with no style,
  a week with no comment-COOKBOOK post, and the shells unused across the last three ledgers.
  The rotation rules (adjacency, template cap, pillar rules, formulaic CTA cap, accent-tail and
  eyebrow ratios, plated cap, carousel and reel per week) were dropped in Nov 2026
  (`feedback/RULES.md`, F-007): the post's job picks the shell.
- **Render checks** (every render, `doc.js`): safe zones, type over photos on paper shells, and
  **no word alone on a line or number cut from its unit** (F-018, `__orphans()`; render-motion checks
  the final frame). **From 2026-11-09 the set gate also needs a Creative QA pass (`qa`) on every post
  (F-019) and fails the same non-footage layout back to back or 3 times a week on a channel (F-020).**
- **Copy gate** (`copy-gate.js`, also run by the set gate): no em dash, no en dash as a dash, no
  "not X, it's Y" family, sentence-case headlines (allowlist in `copy-allowlist.txt`; lowercase
  is fine), every `photoClaim` shares a noun with its headline or caption, nothing on
  `feedback/banned-phrases.txt` (F-001 claims, F-007 stop words), `why` and `app` on every post
  (F-004), a caption that reads as a method fails (F-006), a headline over eight words fails from
  batches created 2026-10-30 (F-005), every post names its hook type (`hookType` on the render
  post: problem | promise | surprise; F-007), five hashtags at most and "verify for allergens"
  never in the first three lines (F-007). It prints the rationale table (why, app, hook, the
  headline read aloud): a person reads it before anything renders.
- **Ledger fields** written at planning time: `pillar, topic, template, surface, heroPhoto, cta,
  format, footer, eyebrow, accentTail, photoStyle, photoClaim, hook, sound` (reels), and on
  older ledgers `track` and `variantOf`. A ledger
  with `"renderBatch"` gets any missing field derived from the render batch, and a written field
  that disagrees with it fails.
- **Series ledgers** (`"series": "send-this"` in `manifest/send-this.json`): one shell by design, one post a
  week, interleaved with the weekly batches. Every weekly batch runs
  `node diversity-gate.js ../manifest/<batch>.json --with ../manifest/send-this.json` so the series posts
  count in that week's set.

## Non-negotiables (see CONTROL_CENTER.md for the full list)
- Self-host fonts; never ship a fallback-font render (the render line checks every face).
- Render at `deviceScaleFactor: 2`, then downscale to exact pixel size.
- **QA gate:** open and eyeball EVERY rendered PNG before hosting: photo matches the copy (and the
  `photoClaim`), no collisions, spelling, math, exact dimensions.
- Host on `raw.githubusercontent.com/travi-trav3/iEatz/<branch>/assets/...` and verify HTTP 200
  before scheduling (`github.io` is egress-blocked).
- Macros are labeled estimates. Instacart used sparingly, iEatz-forward, official logo only.
