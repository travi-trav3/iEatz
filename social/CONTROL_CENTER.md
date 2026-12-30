# iEatz social - the playbook

Rewritten 2026-12-20. The previous version (611 lines, July to December) is in
`reference/archive/CONTROL_CENTER-to-2026-12.md`. Older files cite its section numbers; the map
is at the bottom of this file.

Read `feedback/RULES.md` next. When the two disagree, the rules win.

## 1. The job

Get people who cook at home to install iEatz. The account is small (Instagram under 200
followers, Pinterest 4), so reach to strangers is the only number that matters right now.
Saves, shares and link clicks come second. Likes do not count.

What the numbers said, Nov 17 to Dec 18 2026:

| Format | Reach |
|---|---|
| Footage reel (the bin reel) | 1,161, average watch 8.7 s |
| Footage reel (second best) | 135 |
| Animated reel | 43 |
| App screen recording reel | 14 |
| Static or carousel on Instagram | 7 to 14 |
| Pin (20 of 21) | 0 to 2 impressions |
| Pin (the one that worked) | 155 impressions, 12 clicks |

Real footage is the only thing that has reached strangers. Images keep the grid alive and are
what this repository makes best, so they carry the volume. Footage carries the growth.

## 2. Channels

| Channel | Buffer id | Size | Notes |
|---|---|---|---|
| Instagram | `6a14b495c687a22dd4267bfc` | 1080x1350 feed, 1080x1920 reels | First comment on every post |
| Pinterest | `6a7a4b64b2d9d577435279f6` | 1000x1500 | See section 6 before making another pin |
| TikTok | `6b28063d01be4a856c8a41f8` | 1080x1920 | Connected Dec 20 2026. See section 7 |

Buffer organisation: `6a138b7d82bb2ed009fed356`. It is shared with another client. Only the
channels above are ours. 

Always read the current time from Buffer (`get_account`) before choosing dates. The session
clock can be days off.

## 3. The weekly mix

| Per week | What | Where |
|---|---|---|
| 3 | Image posts. Carousels first, a single image when the idea is one frame | Instagram |
| 1 | Send-this card | Instagram |
| 1 | Reel. Finished footage first, then an animated cut | Instagram, then TikTok |
| 3 | Pins | Pinterest |
| Proposed | Founder to camera. Starts if/when Korian agrees to it | Instagram, TikTok |

Changes from the old playbook, agreed Dec 20 2026:

- **Carousels over single images.** A carousel gets shown again to people who did not swipe the
  first time and gives a save-worthy post more room. A single image is for a one-frame idea only.
- **No "post like a human" cadence rules.** Odd minutes, random gaps and hand-jittered times are
  retired. Use Buffer's slots or a plain time. Consistency matters, the exact minute does not.
- **Keywords carry discovery, hashtags are a footnote.** Instagram caps hashtags at 5 and search
  reads the caption, the words on the image and the alt text. Put the phrase a person would type
  ("what to cook with what I have", "high protein dinner", "grocery list on a budget") in the
  first line of the caption, on the image where it reads naturally, and in the alt text. Three
  to five hashtags at most, all plain search terms.
- **Links go to the smart link**, `https://onelink.to/2xynd2`. It sends iPhones to the App
  Store and Android to Google Play. The App Store-only link is retired. Pins are the exception,
  see section 6.
- **A first comment on every Instagram post stays** (F-015). Its own comment counts in the
  comment total, so subtract one when reading comment numbers.

## 4. The workflow

1. **Feedback.** `node social/feedback/buffer-api.js dump <since> <dir>` then follow
   `feedback/README.md`. Travis's notes on Buffer posts are the feedback channel.
2. **Concepts.** Write the week's concept cards (`concepts/README.md`). Travis keeps or kills
   each one. Nothing is rendered before this.
   For reels, read `assets/video/clips.json` (every usable clip with in and out points) and
   `social/reference/plans/clip-mashups.md`.
   Before writing cards, read `assets/video/footage.json` (what video exists and where it
   lives) and run `photo-usage.js`. Concepts come from the footage and photos we have.
3. **Build** only the kept concepts. Ledger row first (`manifest/<batch>.json`) with `why`,
   `app`, `hook`, photo and copy. Photos: `node social/render/photo-usage.js`, own photos first.
4. **Render.** `render-batch.js`, `render-motion.js`, `render-footage.js`. Layouts and props are
   in `social/README.md`.
5. **Gates.** `copy-gate.js` and `diversity-gate.js` must pass while rows are still `planned`.
6. **Independent review.** The `creative-reviewer` agent sees only the rendered image and says
   what it reads in two seconds. The person who built the post does not write its own review.
7. **Draft in Buffer** (section 5). Record `bufferId` and `status: draft` in the ledger.
8. **Travis schedules.** His notes on drafts feed step 1.
9. **Read the numbers** on Monday and move anything he scheduled into `concepts/approved.md`.

The Sunday routine runs this for the week that starts 15 days later (F-014).

## 5. Getting posts into Buffer

Buffer's API takes uploaded assets by id. It no longer takes an image URL, so the old path
(push the PNG, link `raw.githubusercontent.com`) does not create posts any more.

1. Upload each file with the Buffer connector's `upload_asset` (a file on disk works). It
   returns an asset id. It returns an upload URL; PUT the file to it with curl. Confirmed working Dec 20 2026
   after Travis reconnected the connector. If it answers "requires additional permissions", the
   connector has to be reconnected again in the connector settings.
2. Create the draft: `node social/feedback/buffer-api.js create <file.json>` with
   the asset ids in `assets`, as a list with one entry per file: `[{ "image": { "id": "<asset
   id>", "metadata": { "altText": "..." } } }, ...]` (or `"video"`). Confirmed Dec 26 2026 with
   six image drafts; several image entries make an Instagram carousel.
   The script refuses a `url` in assets and saves a draft unless the file says otherwise.
3. Reels carry their track from the start (F-030): `buffer-api.js audio <words>`.

Old posts that are already scheduled keep loading from the `add-food-photography` branch.
That is why the branch is never deleted.

### Size and the grid

Feed posts stay 1080x1350 (4:5). The profile grid shows a 3:4 crop, which trims about 34 px
from each side of a 4:5 post. Instagram's publishing API does not take 3:4 feed images, so
Buffer cannot post that size. The layouts already keep type and badges at least 62 px in from
the sides, so nothing is cut. Rule for new layouts: nothing that must be read within 40 px of
the left or right edge.

## 6. Pinterest: fix the plumbing before making more pins

Diagnosis, Dec 20 2026. Twenty of the last 21 pins got 0 to 2 impressions. The cause is most
likely distribution, not design:

- The account's website is **not claimed**. The public profile reports `domain_verified: false`
  and the site has no Pinterest verification tag.
- Of the last 40 pins, 12 linked to the App Store, 10 to Instacart, 12 to the bare homepage and
  5 to a recipe page. Pinterest ranks pins that lead to a matching page on the pinner's own
  claimed site. Most of ours led somewhere else.
- The site has two recipe pages. Pins cover far more topics than that.
- 4 followers and 124 pins, so there is no audience to seed a new pin.

Order of work:

1. **Claim ieatzhealthy.com** in Pinterest settings. It gives a meta tag or a file. That goes on
   the site, which is a change to `main`, so it needs Travis's go.
2. **Every pin links to a page on ieatzhealthy.com that matches it.** No App Store, no
   Instacart, no bare homepage. The app link is on the page.
3. **Run the pages phase** (`travi-trav3/ieatz-social`, `pages/RUNBOOK-pages.md`) so list pins
   have a page. Start with what January searches for: high protein dinners, cheap healthy
   dinners, meal prep, grocery lists.
4. Then judge the pins. Give it four weeks after the claim before deciding anything from the
   numbers.

Until steps 1 and 2 are done, keep pins to three a week and only where a matching page exists.
Pin rules themselves are F-031.

## 7. TikTok

Added Dec 20 2026. The channel is connected in Buffer (id in section 2).

- **What goes there:** every finished reel, the same week it goes to Instagram. Footage reels
  first. Founder-to-camera clips if/when Korian agrees to them.
- **The file:** 1080x1920, no Instagram watermark, the first frame is food or the problem.
  Keep text out of the bottom 320 px and the right 140 px, where TikTok's caption and buttons sit.
- **Sound:** Instagram's music library does not carry over. A TikTok reel uses the clip's own
  sound, a voice, or a track baked into the file that is cleared for business use. Buffer cannot
  pick a TikTok sound for us.
  A reel with no sound of its own goes to TikTok as a Buffer reminder (`schedulingType:
  notification`), so Travis publishes from the TikTok app and adds a sound there (Dec 20).
- **Caption:** one line with the search phrase in it, then three to five plain hashtags. TikTok
  search reads the caption and the words on screen.
- **Link:** the smart link goes in a first comment, and the caption ends "link in the comments"
  (Travis, Dec 21: the link is not in the TikTok bio). Buffer cannot post a TikTok comment, so
  Travis adds and pins it by hand: `Get iEatz free on iOS and Android: https://onelink.to/2xynd2`.
  For an auto-published post, schedule a reminder to his own Slack DM five minutes after it.
  Never write "link in bio" on TikTok.
- **Photo carousels** (our Instagram carousels, re-cut to 1080x1920) are worth a test once video
  is running. Check that Buffer accepts image posts for the channel before planning them.
- **Do not post animated cuts first.** A new TikTok account is judged on its first few videos.
  Lead with the bin reel and the other footage reels.

### Sharing a finished video with Korian or the team

Finished films go in the Drive folder "Animated shorts (finished, for review)"
(`10qaVhx3EQxYyyFHOM7dYnF2nWjEQHwka`, inside the shared library, open to anyone with the link).
Link the Drive file in Slack. Do not send people Buffer links: Travis is not sure the client still
has a Buffer login. The Slack connector cannot attach a file, so a link is the only route.

## 8. Brand and render facts

- Tokens are in `social/render/base.css`. Paper `#F5F2EA`, green `#1F8B4C`, ink `#0A0F0C`.
  Display type Instrument Serif, body Inter Tight, both self-hosted. A fallback-font render is a
  broken render.
- Chromium is pre-installed. Never run `playwright install`.
- Sizes: 1080x1350, 1000x1500, 1080x1920. Every layout renders at all three.
- App screens: real screenshots and recordings only, every recipe card with its photo (F-029).
- Instacart: iEatz leads, "Shop with Instacart" with the official logo only.

## 9. Section map for older files

| Old reference | Now |
|---|---|
| CONTROL_CENTER §2 voice | `feedback/RULES.md`, Voice |
| §3 hard constraints | `feedback/RULES.md`, Truth |
| §4 render pipeline | `social/README.md` |
| §5 photo library | `feedback/RULES.md`, Photos |
| §6 QA gate | `reference/CREATIVE-QA.md` and the `creative-reviewer` agent |
| §7 hosting, §8 Buffer | section 5 here |
| §8.1 cadence | retired |
| §10 workflow | section 4 here |
