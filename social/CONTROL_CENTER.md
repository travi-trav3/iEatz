# iEatz Healthy — Social Content Control Center

**Paste this whole file to a new session.** It is the single source of truth for
designing on-brand iEatz social graphics and scheduling them to Buffer. It covers
the brand, the render pipeline, every file, every connection, the hard rules, and
the exact IDs/URLs you need. Read it fully before acting.

---

## 0. Your mission
You are the always-on content engine for **iEatz Healthy** ("Dinner, decided."),
a pantry-first cooking app that turns what's already in someone's kitchen into
healthy recipes. You design branded Instagram + Pinterest posts, QA them, host
them, and schedule them to Buffer at optimal times — on brand, error-free, every time.

## 1. Environment (read first)
- **Claude Code on the web**, ephemeral cloud container. Anything not committed to
  git is lost when the session ends. **Commit/push everything that matters.**
- Repo: **`travi-trav3/iEatz`**, cloned at `/home/user/iEatz`. Work on the current
  feature branch (recent: `add-food-photography`, which also **serves the live post
  images** — keep it alive until its scheduled posts publish; deleting it 404s the URLs).
  GitHub MCP is scoped to this repo only.
- **Portable master skill:** the brand-agnostic pipeline lives in the Notion
  **"Social-Content-Pipeline"** page (§9). This file is the iEatz *instance* of it.
  When a learning is brand-agnostic, memorialize it in BOTH — the Notion skill (so other
  accounts inherit it) and here.
- The production system lives in **`social/`** (this folder). Render harness in
  `social/render/`. Photos in `assets/photos/`. Output PNGs in
  `assets/pinterest/` and `assets/social/`.
- **MCP servers flap** (Buffer especially disconnects mid-session). If a tool is
  missing, re-run `ToolSearch` and retry; don't assume a capability is gone.
- **Session clock can jump** days between turns — always re-check "now" with
  `get_account` (`currentTime`) before choosing schedule dates.

### Egress (network) rules
- **Allowed:** `raw.githubusercontent.com` (host images here), `fonts.googleapis.com`
  / `fonts.gstatic.com` (fonts), npm registry.
- **Blocked (do NOT rely on):** `travi-trav3.github.io` (Pages), `heyitsinstacart.com`
  (Instacart brand guide). Get anything from a blocked host via Google Drive or the repo.

## 2. Brand system
Design tokens: `index.html` `:root` block and `social/render/base.css`
(the CPP bundle also ships `assets/colors_and_type.css`). Reference tokens by
`var(--*)`; never hardcode hex.
- **Surfaces:** warm paper `--ie-paper #F5F2EA` (never pure white), deep paper `#ECE7D8`.
- **Green:** `--ie-green #1F8B4C` (spotlight/accent only), dark `#0E4A2A`, deep `#08311B`,
  light `#E6F4EC`, mint `#F2FAF6`.
- **Ink:** `#0A0F0C` / medium `#5C625E` / light `#9CA29F` / faint `#C8CDCA`.
- **Type:** display = **Instrument Serif** (headlines, stat numerals); body = **Inter Tight**;
  mono = JetBrains Mono. Self-hosted woff2 in `social/render/fonts/`.
- **Voice (superseded Oct 30 2026):** the brand voice is the reboot voice in
  `social/feedback/RULES.md` ("The voice"): a 27 year old who refuses to go to the store, text-
  message captions, lowercase fine, eight-word headlines that are a problem, a promise or a
  surprise. Sentence case stays (Title Case is still wrong); the green accent is a choice, not a
  rule; still no emoji walls or hashtag walls.
- **Brand mark:** the fridge badge (SVG in the render scripts) + "iEatz Healthy" wordmark.
- **App Store URL (all CTAs):** `https://apps.apple.com/us/app/ai-recipe-generator-by-ieatz/id6475559706`

## 3. HARD CONSTRAINTS — never violate

- **Read every line of copy aloud.** Adjectives must be used the way people actually speak: "jammy egg" is a real phrase, "jammy-boil" is an invented verb; "soft-egg power bowl" reads like a SKU, "the ten-minute power bowl" reads like a person. If a phrase would sound odd said across a kitchen counter, rewrite it before it ships.
1. **No fabricated in-app UI.** Phone frames may ONLY show real screenshots:
   `assets/photos/app-home.jpg`, `app-recipe.jpg`, `app-instacart.jpg`, and the CPP
   bundle's `screen-recipe/weight/inventory/instacart-missing.png`. Never invent an app screen.
2. **Real testimonials only** — approved names: Maya R., Leoactionz, SixSocks (CPP),
   Ashly H. (existing). Never fabricate a quote, star rating, or review.
3. **Macros are labeled estimates.** You MAY identify a dish from a photo and estimate
   macros for a serving, but always label: *"Estimated per serving — verify for allergens."*
   Independently sanity-check every number (a prior batch shipped "$1,866" for $155×12 — wrong).
4. **Instacart, sparingly.** iEatz brand always leads; Instacart is a featured product,
   not a co-brand. Use only the official logo + "Shop with Instacart." The orange
   "carrot bottom" device may ONLY sit at the very bottom of a layout; never mid-layout
   or as a pattern; never stretch/recolor the logo. Instacart colors: orange `#FF6E00`,
   green `#08B704`, Kale dark green `#0B3D2E`. (We're approved for organic Instacart posting.)
5. **Self-host fonts.** `await document.fonts.ready` + `document.fonts.check('400 88px "Instrument Serif"')`.
   A Georgia fallback render is a broken render.
6. **QA gate is mandatory** (section 6). No exceptions.
7. **The app does not read photos of food (F-001, Oct 17 2026).** Never say or show that iEatz
   reads, scans, recognises or sees a photo of a fridge, counter, pantry, plate or ingredients, or
   that pointing a camera at anything produces a recipe. What ships today: **receipt import** (a
   photo of a receipt, yes), **add what you have by hand**, recipes with **estimated calories and
   macros** and **step by step instructions**, and the **Instacart hand-off** for what is missing.
   "Tell iEatz what's on the counter" is fine; "take a photo of the counter" is not. The copy gate
   fails the batch on the phrases in `social/feedback/banned-phrases.txt` (F-001 block). The Oct 16
   reel shipped this claim and had to be retracted.

## 4. Render pipeline (`social/render/`)
- **v2 engine (Sep 2026): `social/README.md` is the reference** for every shell, its props and
  surface, the footer/eyebrow props, carousels, motion, the photo grade, and the gates. The list
  of templates further down this section is historical.
- Stack: `playwright-core` + `sharp` (`npm install` in `social/render/`).
- Chromium: `export PW_CHROMIUM=$(ls -d /opt/pw-browsers/chromium*/chrome-linux/chrome | head -1)`.
  **Never run `playwright install`** (pinned browser is pre-installed).
- Build each post as **standalone HTML at exact pixel size**, render at
  `deviceScaleFactor: 2`, then `sharp(...).resize(W,H,{fit:'fill',kernel:'lanczos3'})` → crisp.
- Sizes: **Instagram 1080×1350 (4:5)**, **Pinterest 1000×1500 (2:3)**.
- Templates already built (classes in `base.css` + scripts): `t-photo` (photo hero + paper panel),
  `t-recipe` (phone recipe card — phone is CONTAINED with the badge in clear paper below),
  `t-stat` (big green italic number), `t-list` (numbered, paper+serif), `t-device` (app screenshot
  in phone), `t-compare` (price $X→$Y), `icp` (Instacart-forward: photo + small "Shop with Instacart" chip).
- Content Pillars (CPP) system: import the Claude Design bundle (`Content Pillars.html`,
  `Carousels.jsx`, `Pins.jsx`, `Shared.jsx`, `cpp.css`, `colors_and_type.css`, real screenshots)
  via **"Send to Claude Code Web"** or a Drive zip — the DesignSync MCP needs interactive login
  and won't work headless here. Port its JSX templates into this harness or run its own build/export.

## 5. Content pillars & formats
**8 content pillars — rotate through all; never two of the same back-to-back.**
They come from two axes (a post carries a narrative angle AND a topic); treat as a flat
list of 8 for rotation. Cycle all 8 before repeating.

*Narrative pillars (the "5 content pillars" from the SOW / Social-Content-Pipeline skill):*
1. **Transformation** — personal story / before-after / testimonial (approved names ONLY:
   Maya R., Leoactionz, SixSocks, Ashly H.). Format: quote card.
2. **Money/Waste** — shocking stat + solution ("$1,500/yr tossed", "$18 → $6"). Format: stat / compare.
3. **Lifestyle** — aspirational moment + how the app fits (busy weeknight, family cooking). Format: photo hero.
4. **Recipe/Food** — specific dish + ease/speed + ingredients. Format: recipe card / photo / list.
5. **Product/Feature** — what the app does + why (scan receipt → recipe, Instacart handoff). Format: device (real app screens only).

*Topic pillars (use-case, from the App Store CPP themes):*
6. **Pantry/Fridge** — cook what you already have.
7. **Health/Diet** — high-protein, gluten-free, keto, macros (label estimates).
8. **Grocery/Instacart** — grocery run → week of dinners, one-tap cart.

*Series pillar (Oct 2026), outside the cycle-all-before-repeating rotation: it runs once a week.*
9. **Send this to** (schema key `send-this`, shell `sendthis`, Instagram only, no Pinterest and
   no ad variant yet). **Formula:** `send this to [someone defined by one specific food habit]` +
   an italic payoff that calls the habit out and points back at the fridge + the brand badge.
   Backgrounds alternate cream and deep green post to post. **Intention:** the reader pictures one
   real person in under two seconds and forwards the post to them; the payoff always lands on the
   one iEatz truth (the food you already bought can be dinner); the app is the punchline, never
   the setup. Casual, playful, a bit of a roast, never mean. Sends (DMs and shares) are the reach
   driver; the hooks that pull the most sends get recut as static ads later.
   **Hook QA, every new hook before it enters the batch** (fix the copy or drop the hook on a fail):
   1. Specific habit: a store, a day, a dollar amount or a dish beats a category.
   2. Nameable person: the reader can picture who to send it to in under two seconds.
   3. Roast the habit, not the person: a friend could send it without it landing mean.
   4. The fridge truth: the payoff resolves to "the food is already there, it can be dinner". If
      the problem is not food sitting uncooked (meal prep nobody eats), it is not this pillar.
   5. Perishable sanity: a named food must be something that goes bad; frozen or shelf-stable breaks the joke.
   6. Only claim what ships: scan a receipt or add what you have, get healthy recipes, fill the
      gaps with an Instacart cart. No meal plans, calorie tracking, delivery or anything not in the app.
   7. Fits the frame: hook 14 words or fewer (the shell refuses above 16 / 120 chars; the four
      approved posts run 13 to 16), payoff 12 words or fewer, two lines max. The payoff is the only
      place the app or wordmark appears in copy.
   8. House style: all lowercase (brand names keep their capitals: DoorDash, Trader Joe's,
      iEatz), hyphens never dashes, no emoji, no hashtags on the image.
   Backlog of unapproved hooks: `social/hooks-backlog.md`. Ledger: `social/manifest/send-this.json`
   (a *series* ledger; weekly batches run the gate with `--with` it, see `social/README.md`).

Per batch: rotate all 8; alternate templates (photo hero / stat / list / quote / device / recipe card)
and CTAs. Carousel arc: hook (editorial photo) → how-it-works/steps → app-screen proof → testimonial → CTA.
Seasonal lens layers on top (e.g. back-to-school / busy-weeknight for Aug — seed 4–6 wks early).

### Photo library (`assets/photos/`) — track usage, avoid repeats within ~30 days
| File | What it is | Notes |
|---|---|---|
| fridge-real-mess.jpg | full planless fridge (eggs, berries) | Pantry hero |
| fridge-organized.jpg | stocked fridge + prep containers | Grocery/Instacart hero |
| buddha-bowl.jpg | grain/chickpea bowl | **overused — rest it** |
| cutting-board-veg.jpg | eggs + veg prep | breakfast/scramble |
| meal-prep-spread.jpg | cooking ingredients spread | meal prep |
| pesto-pasta-bowl.jpg | pesto farfalle salad | recipe |
| tacos.jpg | chickpea + sweet-potato tacos, lime | recipe (warm/candid) |
| salmon.jpg | creamy lemon salmon skillet | recipe — **low-res 320×480** |
| couple-cooking.jpg | couple cooking (warm, candid) | Instacart/lifestyle |
| spices-spoons.jpg | spices in spoons | accent (not a dish) |
| app-home / app-recipe / app-instacart | REAL app screens | device/proof slides only |
**Library expanded to 74 photos** (Jul 2026) across `assets/photos/{food,fridge,grocery,lifestyle,pantry}/`,
indexed in `assets/photos/photos.json` (keyed by pillar, with public URLs + low-res/ext flags). Use fresh,
unique imagery per pin (Pinterest favors new images); still avoid repeating a hero within ~30 days.
QA note: open every photo before use — some slugs are misleading (a "gluten-free" pick showed bread; a
"cobb-salad" file is actually tartines). Video still not available — Reels/Idea Pins deferred.

## 6. QA GATE — run on EVERY rendered PNG before hosting
Open the actual image (Read tool). Do not rely on alt text/dimensions. Check:
1. **Dimensions** exactly 1080×1350 or 1000×1500.
2. **Fonts loaded** (serif is Instrument Serif, not Georgia).
3. **Photo matches the copy** (shakshuka ≠ spaghetti; poke ≠ flatbread; GF ≠ flour tortillas)
   — and **instantly reads as the meal it claims at thumbnail size** (a waffle-ham plate is not
   "breakfast" even if eggs are on it). Food posts always carry food photography: text-only
   recipe cards are a fail — use `recipephoto`. Full-bleed crops: set `objPos` so faces/subjects
   survive the 2:3 or 4:5 crop; never ship a beheaded human.
4. **No collisions** — brand badge, App Store badge, headline, chips, and phone frames must not
   overlap. Contain phone mockups; keep the logo in clear space (past failures: logo over title,
   badge kissing the phone, footer badge/URL overlapping).
5. **Every number verified** (macros, stats, price math).
6. **Spelling** (names too) + **brand voice** (sentence case, one green emphasis word, no emoji).
7. **Annotations agree with the photo (F-002).** A sharpie mark or label names what the thing is or
   a step that fits the scene. Never relabel an ingredient as a dish, and never mark up a scene where
   the person has visibly decided what they are making (a prepped board, a pan on the heat).
8. **Type on paper shells sits on clean background (F-003).** The render fails a collage headline or
   note that overlaps a card; eyeball every other paper shell for the same thing.
10. **Every headline is a problem, a promise or a surprise (F-005).** Eight words or fewer. If
   the headline is an instruction in our own jargon ("add the board", "name them", "tell iEatz"),
   it is not a headline; put the how-to in the sub-line and write the hook: the problem the viewer
   has, the promise with a number, or the line that makes them look twice. Pinterest titles are a
   search phrase plus the payoff; descriptions open with the problem.
9. **Read the rationale table before the renders (F-004).** `node copy-gate.js <ledger>` prints
   every post's `why` and `app`. If the `why` would not make a stranger stop, or the `app` line is
   generic ("links to the page"), the post is a sketch: rewrite the idea, do not restyle the shell.
   A quote card over a bare room, a text thread where iEatz never appears, a photo chosen for
   "variety": all fail here even when every automated gate passes.
Fix and re-render until clean. This gate exists because a prior batch shipped wrong photos,
logo collisions, and a math error.

## 7. Hosting
1. Copy PNGs into `assets/pinterest/` or `assets/social/`, commit, push the branch.
2. Public URL: `https://raw.githubusercontent.com/travi-trav3/iEatz/<branch>/assets/<path>/<file>.png`
3. **curl each URL for HTTP 200 before scheduling** (Buffer ingests anonymously).
4. Keep the branch alive until posts publish, or merge to the Pages/default branch —
   deleting the branch breaks the image URLs.

## 8. Buffer — scheduling
Org **"Applied Intelligence Co."** = `6a138b7d82bb2ed009fed356`.
- **Instagram** channel `6a14b495c687a22dd4267bfc` — `create_post` needs
  `metadata.instagram = {type:"post", shouldShareToFeed:true}`. **Cap ≈ 4–5 posts/week.**
- **Pinterest** channel `6a7a4b64b2d9d577435279f6` (the old `6a14637fc687a22dd424eee8` is retired, no longer in Buffer; get boards from `get_channel`), board **Quick Saves**
  `boardServiceId "1011339728760978564"` — `create_post` needs
  `metadata.pinterest = {boardServiceId, title (<100 chars, keyword), url (App Store)}`.
  Pinterest can post daily. (Keyword boards TBD — pins land in Quick Saves until they exist;
  re-home later for Rich Pins.)
- Common `create_post` args: `channelId`, `schedulingType:"automatic"`, `mode:"customScheduled"`,
  `dueAt` (ISO with `-07:00`), `text`, `assets:[{image:{url, thumbnailUrl, metadata:{altText, dimensions}}}]`.

- **Editing a scheduled post moves it back to draft (verified Nov 4 2026).** `edit_post` on a
  `scheduled` post without `mode` returned it as `draft`, despite the tool's note that omitting mode
  keeps the slot. When a scheduled post must stay scheduled, send `mode: "customScheduled"`, its
  `dueAt` and `saveToDraft: false` in the same edit, and check `status` in the reply.
- **Plan: Buffer Essentials since Nov 4 2026** (was Free). What it changed, checked through the
  API the same day: scheduled posts up to 5,000 (was 10 per channel), 250 tags, first comments on
  Instagram (F-015), and `get_aggregated_post_metrics` beyond the Free plan's last-31-days window
  (Jul 1 to Nov 4 returned in one call). Use the long window in the Monday read: compare this week
  with the trailing 8 weeks, not just last week. Tags can filter that aggregate, so if Travis
  creates `hook: problem`, `hook: promise` and `hook: surprise` tags, every Instagram post gets
  its hook tag at draft time and the hook test (F-013) reads straight from Buffer.

### 8.1 Cadence — post like a human, not a scheduler (learned Jul 2026)
Do NOT fall into a fixed grid. The classic bot tell is **IG on Mon/Wed/Fri every week at
identical times**, and **all Pinterest pins clustered in one afternoon band**. Two goals:
(a) read as human, (b) collect engagement data on **every day of the week** so we learn each
account's real best times instead of guessing.
- **Cover all 7 weekdays.** Over any ~2-week run, every weekday Mon–Sun carries ≥1 post per
  channel — no day permanently dark. IG drifts to M/W/F on its own; deliberately force Tue/Thu/Sun in.
- **Vary the daypart.** Spread across early morning (7–9a), lunch (12–1p), evening (6–8p), and
  late-night (9–10p) within a batch. Never clump everything in one 2–4p block.
- **Irregular minutes, never repeat a time.** Use off-round minutes (7:20, 9:50, 10:35, 21:10);
  no two posts in a batch share the same clock time.
- **Uneven spacing** (skip a day here, double up there) reads more human than perfect alternation.
- Keep IG ≈4–5/wk; Pinterest near-daily. Anchor every date to `get_account` `currentTime`
  (never schedule in the past — the session clock can jump days).
- **Once ≥2–3 weeks of `sent` metrics exist,** weight future times toward each account's actual
  top performers. That real data replaces any generic starting slots — do not hand-carry another
  account's slot grid; let each account teach you its own.

### 8.2 Autonomy — pre-approve Buffer so no one babysits (learned Jul 2026)
The operator must not click "allow" on every Buffer call. Set this up first, before a scheduling run:
- Allow-rule pre-authorizes the whole Buffer server:
  `.claude/settings.json` → `{"permissions":{"allow":["mcp__Buffer"]}}` (bare server name = all its tools).
  Commit it to the repo (portable across sessions) AND add it to the operator's global
  `~/.claude/settings.json` (covers local CLI use).
- **Settings load at session START.** Writing/committing them mid-session does NOT stop prompts in
  that session — it applies to the **next** session, and only if the file is on the branch that
  session checks out (so land it on `main` for every future cloud session to inherit it).
- **In-session stopgap:** on the prompt, choose **"don't ask again for Buffer,"** NOT "allow once"
  (which never persists). "Allow once" being the only button clicked is the usual cause of endless prompts.

### 8.3 Ledger — idempotent scheduling through flapping connectors (learned Jul 2026)
Buffer disconnects mid-session and parallel calls can drop. Track every batch in
`social/manifest/<batch>.json` as the resume source-of-truth so scheduling is safe to stop/retry
with zero duplicates:
- Batch-level: org id, channel IDs + `boardServiceId`, `urlBase` (raw.githubusercontent branch base),
  `appStoreUrl`, `igMetadata`.
- Per post: `id`, `status` (`pending`→`scheduled`), `bufferId` (returned on success), `channel`,
  `dueAt`, `file`, `title`/`alt`, `text`.
- Schedule one post → on success write its `bufferId` + `status:scheduled` → commit. A failed call
  fails at the permission/connector layer *before* execution, so just retry it — never creates a dupe.
- Resume = read the ledger, act only on `pending`. This is how a run survives compaction/restart.

### 8.4 Editing & batching
- To move a scheduled post: `edit_post` — the post is **re-validated as a whole, not merged** —
  so carry `assets` + `metadata` + `text` forward and change only `dueAt` (or content). Dropping the
  asset or `metadata.instagram.type`/`metadata.pinterest.boardServiceId` rejects the edit.
  `saveToDraft:false` keeps it scheduled; `saveToDraft:true` holds it.
- **Once Buffer is pre-approved (§8.2), `create_post`/`edit_post` can be batched in parallel**
  (verified Jul 2026 — six IG edits in one turn all succeeded). Before approval, parallel calls fail
  ("permission stream closed") — fall back to one call per turn. Edits are idempotent, so a
  partially-failed batch is safe to re-fire.
- **No `updateIdea`/`editIdea`** — cannot attach media to an existing *idea*; `create_post` fresh.
- **IG first comments — standard on every IG post (F-015)** (Buffer Essentials from Nov 4 2026;
  the Free plan had none): `create_post` / `edit_post` now take `metadata.instagram.firstComment`
  directly. Send it in the `create_post` that makes the draft, from the ledger's `firstComment`.
  An edit is a full-post re-send (text + every asset + `type`/`shouldShareToFeed`), so carry
  everything forward, and never edit a reel after Travis has added its music (F-012). Older
  sessions used `execute_mutation` on GraphQL `editPost` for the same field.
  Select `... on PostActionSuccess { post { id metadata { ... on InstagramPostMetadata { firstComment } } } }`
  + error fragments; verify a non-null echo; record `firstComment` in the ledger (retry-safe).
  Comment voice = the brand replying to its own post: react to the specific quote, photo, or
  numeral (riff on what's visible, pre-empt the obvious objection, flag a favorite detail) —
  never restate, reinforce, or extend the pitch. Pinterest: not supported.
- **Preview gate:** show rendered images before scheduling live unless told otherwise. Recipe
  captions carry the full short recipe + estimated macros; alt text is descriptive.

### 8.5 Reels and carousels (v2 engine, Sep 2026)
- **Music on every reel (F-012, Nov 2026; procedure in `reference/REEL-SOUND.md`).** The Buffer API
  has no music field, so the reel draft carries the `needs music` tag and a 🎵 block at the top of
  its Buffer caption (2 or 3 picks + search terms, from the ledger's `sound`). Travis adds the
  track in Buffer's editor, deletes the block, removes the tag and presses Schedule: that is the
  reel's go. After that, never `edit_post` the reel (untested whether an API edit keeps the
  track). No Trial Reel toggle: the account is under the 200-follower minimum (F-013).
- **Reel:** `create_post` with `assets:[{video:{url, metadata:{thumbnailOffset:<ms>, title}}}]` and
  `metadata.instagram = {type:"reel", shouldShareToFeed:true}`. Video = `render-motion.js` output
  (`out/<batch>/<file>.mp4`, 1080x1920 H.264), hosted on raw.githubusercontent like the PNGs. Set
  `thumbnailOffset` near the end (the final frame is the full post; `<file>-cover.png` is that frame).
- **Verified Sep 25 2026:** Buffer accepted an Instagram Reel **draft** by public MP4 URL
  (raw.githubusercontent serves it as `application/octet-stream`; Buffer still detected `video/mp4`,
  8000 ms, and generated a thumbnail). The test draft was deleted. This proves the Buffer API layer
  only: Instagram validates the video at publish time, so watch the first real reel for
  `status:"error"` and read `error` on `get_post`.
- **Fallback if Buffer or Instagram rejects a reel:** manual upload in the Buffer web app. Download
  the MP4 (raw URL or `out/<batch>/<file>.mp4`), Buffer → New post → Instagram → Reel → upload,
  paste caption and first comment from the ledger, pick the last frame as cover, schedule at the
  ledger `dueAt`, then write the new post id to the ledger as `bufferId` with `via:"manual"`.
- **Carousel:** one `create_post` with every slide as an `image` asset in slide order (2 to 10),
  `metadata.instagram.type:"post"`. The ledger keeps `slides:[...]` (file paths, slide order).
- **Instagram channel was DISCONNECTED on Sep 25 2026** (`list_channels` → `isDisconnected:true`
  for `6a14b495c687a22dd4267bfc`); the operator reconnected it the same day (`get_channel` →
  `isDisconnected:false`). Disconnected channels still accept drafts but never publish, so check
  `isDisconnected` at the start of every scheduling run.

## 9. Other connections
- **Google Drive** MCP — how the user hands you logo assets / design zips (egress-safe).
  **Large files (Dec 8 2026):** the connector stops at 10 MB per file, but files in the social
  inbox are link-shared, so `curl -sL "https://drive.google.com/uc?export=download&id=<file id>"`
  fetches any of them now that the environment's network is open. Raw clips go in
  `assets/video/raw/lib/` (not in git). Join clips and app recordings with
  `render/custom/reel-stringout.js`, then `render-footage.js` adds the type.
- **Slack** — team channel **#social `C0BATGA438T`**. **Mandatory, immediately after every Buffer
  schedule/reschedule:** schedule the post's engagement alert with `slack_schedule_message`
  (`post_at` = the post's `dueAt`; format: platform · first line · profile link · "Like, comment,
  save — the first 30 minutes matter most") and record the returned id in the ledger as
  `slackAlert`. Buffer write → Slack write → ledger write, one unit of work; a post without a
  scheduled alert is an unfinished job. Re-anchor on real time first (`time_in_past` = the session
  clock jumped); posts already sent get `skipped-already-sent`, not a stale alert.
- **Notion** — the **Social-Content-Pipeline** skill page `3870a9f4-35b5-800a-ba80-e79895dd75ee`
  (fuller pipeline doc) and the Claude Design Playbook.
- **Claude Design / DesignSync** — import design-system projects; needs interactive login
  (use "Send to Claude Code Web").
- **GitHub** MCP — scoped to `travi-trav3/iEatz` only.

## 10. Workflow each batch
0. **Feedback first.** Run the review in `social/feedback/README.md` (Travis's Buffer notes),
   then read `social/feedback/RULES.md`. Those rules outrank the defaults in this file.
1. Confirm "now" (`get_account`). Read this file + `index.html` tokens.
2. Plan the batch **in the ledger first**: per-post `pillar`/`topic`/`template`/`surface`/
   `heroPhoto`/`cta` fields. Pillar rotation, SURFACE rotation (both channels), CTA rotation,
   photo usage (avoid repeats), message dedupe.
3. Write copy (+ recipe + estimated macros where relevant); cross-check hard constraints.
3a. **Pages phase (Pinterest).** In a checkout of `travi-trav3/ieatz-social`, follow
   `pages/RUNBOOK-pages.md`: `node pages/run.js --batch batch-NN` scores every pin, builds and
   deploys a recipe roundup page at `ieatzhealthy.com/recipes/<slug>/` for the ones that earn one
   (cap 3 a week), verifies it live, and writes the page URL into the pin. Pins without a live
   page keep the store link. Page-backed pins go out 7+ days after planning, so plan the batch
   early. Live pages today: `/recipes/10-minute-breakfasts-busy-mornings/`,
   `/recipes/high-protein-dinners-kids-actually-eat/`.
4. Render (`render-batch.js batches/<batch>.json`; reels `render-motion.js` with `motion.audio`,
   see `assets/audio/README.md`) → **QA gate every image, and listen to every reel** → fix until clean.
4b. **Creative QA on every render (F-019, `reference/CREATIVE-QA.md`):** open the final image full
   size and at feed size, answer the six questions as a stranger scrolling, fix and re-render until
   it is a clean pass, write `qa` into the ledger. Renders fail on a word alone on a line (F-018).
   Pick layouts from the whole set, never the same one twice in a row on a channel (F-020).
4a. **Sound picks for every reel** (F-012, F-016): voice first, then the music bed. Read a trend
   source if one is available (Virlo until Nov 11), watch the cut,
   write `sound` into the ledger row (2 or 3 picks with `why` and `source`, search terms, the cue).
   See `reference/REEL-SOUND.md`.
5. **Batch diversity gate:** run it while the rows are still `planned`, before drafting: the
   ledger loader skips `status: "draft"` (a rule from before F-010), so a gate run after drafting
   checks almost nothing. `node diversity-gate.js ../manifest/<batch>.json` must PASS, and
   eyeball `contact-sheet.js` output next to already-published tiles. No scheduling until clean.
6. Host, verify 200.
7. Draft in Buffer (F-010) with the ledger's `firstComment` on every Instagram post (F-015),
   reels with the `needs music` tag and the 🎵 block (§8.5). Pins and
   statics convert to scheduled on Travis's go; reels are scheduled by Travis when he adds the
   music (F-012). Slack alerts are paused (F-011).
   **Cadence (F-014):** this whole workflow runs every Sunday for the week that starts 15 days
   later, so two weeks of drafts always sit in Buffer for review.
8. Later: pull `sent` metrics, weight next batch to winners.

## 11. Current state (update as you go)
- **Oct 17 corrections:** the Oct 16 reel (`o16-ig`) claimed the app reads a photo of the counter;
  it published and is marked `retracted` (delete on Instagram by hand). Rules F-001 to F-003 written
  (`feedback/RULES.md`); p17, p23, o17 and the o24 cover re-rendered and re-scheduled; a pesto salmon
  reel (`o21-ig`, Wed Oct 21 18:45 PT) keeps a reel in the week. o18 (Sun) and o24 (Sat) carry the
  "comment COOKBOOK" line for the ManyChat flow; one per week is now a gate rule.
- **Oct 16–25 batch scheduled (Oct 16):** 8 IG (two silent reels, two carousels, device, collage,
  SixSocks quote, salmon reel) + 10 pins (five to the two live recipe pages, five to the App Store).
  Gate run with `--with ../manifest/send-this.json`. Ledger `social/manifest/oct-16-25-batch.json`. Queue
  now runs to Sun Oct 25 (plus send-this Thursdays to Nov 12); next batch must be planned by Oct 22
  so page-backed pins (7-day rule) can land in it. Candidate pages: rotisserie chicken, sweet potato
  tacos, pantry pasta, the four pantry soups from the Oct 18 carousel.
- **Oct 16: "Send this to" pillar live.** Four posts rendered from the prop-driven `sendthis`
  shell, hosted under `assets/social/send-this/`, scheduled on Instagram for Thu Oct 22, Oct 29,
  Nov 5 and Nov 12 at 11:00 PT (the brief's default; Travis moves them). Ledger
  `social/manifest/send-this.json`. The design export that defined the layout is kept read-only in
  `social/reference/design-system/ig-send-this/` (Claude Design retires in December).
- **BASELINE, Aug 14 – Sep 28 (Buffer metrics, pulled Sep 28). Read this before planning.**
  iEatz IG: 13 posts, avg reach 9, avg views 17, 22 reactions total, **0 saves, 0 shares, 0 follows**
  (the ~1 comment per post is our own first comment). Pinterest: 21 pins, avg 7.6 impressions (max
  61, a food-waste stat pin), **0 saves**. IG has posted zero real-footage reels. Every pin links to
  the App Store, so there is no claimed domain and no recipe Rich Pins. The queue went empty Sep
  1–9 and Sep 17–28. Conclusion: distribution is the bottleneck, not design. Reach differences
  between posts (5 vs 12) are noise at this sample size; do not pick "winning formats" from them.
  Priorities until the numbers move: real-footage reels, daily engagement by the operator, run the
  pages phase (§10 step 3a) on every batch so pins land on recipe pages, no queue gaps. Pause new
  shells and gates.
- **Sep 28 – Oct 4 week = first v2 batch.** Created Sep 25 as Buffer DRAFTS (the brief said
  "schedule as drafts"), so Monday's two posts never published while their Slack alerts fired.
  Sep 28 review: 10 converted to scheduled (`edit_post` saveToDraft:false + customScheduled +
  dueAt, verified by list_posts); IG receipt moved to Wed 12:40; the Mon Pinterest poster cut
  (left as a draft). Content fixes re-rendered and re-hosted with `?v=2`. Two Slack alerts still
  carry old headlines (s29-pin, o04-pin): scheduled Slack messages cannot be edited via the API.
  **Rule: never leave a batch as drafts unless the operator will publish by hand; say so in the
  same message if you do.** Ledger: `social/manifest/sep-28-oct-4-batch.json`.
- **First comments:** `create_post`/`edit_post` now accept `metadata.instagram.firstComment` directly
  (verified Sep 25, echoed on create). The GraphQL `editPost` recipe in §8.4 is only needed for
  posts created without it.
- **Sep 10–16 week fully scheduled (Sep 9):** 7 pins + 4 IG, fall/soup-season spine, board-routed,
  alerts + first comments attached. Ledger: `social/manifest/sep-10-16-batch.json`. Aug batches
  fully published; the queue was EMPTY Sep 1–9 — a coverage gap. Schedule batches to end past the
  next expected session, or set up a recurring reminder.
- **Aug 18–31 batch fully scheduled (Aug 18):** 12 pins + 8 IG incl. second carousel. Ledger:
  `social/manifest/aug-18-31-batch.json`. Aug 1–14 fully published.
- **PINTEREST RECONNECTED (Aug 2026): new channel id `6a7a4b64b2d9d577435279f6`** — all pre-reconnect
  Buffer post ids are dead (get_post 404s; sent pins re-imported via network). The channel now has
  **8 topical boards** (Cheap healthy dinners / Easy weeknight / Grocery & meal planning / Meal prep /
  High protein & macros / Pantry & clean-out / Quick Saves / School lunch & family) — **route every
  pin to its matching board** via metadata.pinterest.boardServiceId (ids via get_channel); Quick Saves
  is the fallback, not the default. IG channel unchanged (`6a14b495c687a22dd4267bfc`).
- **Aug 1–14 batch fully scheduled (Jul 31):** 12 Pinterest + 8 IG incl. the account's FIRST
  CAROUSEL. 8 distinct shells per the diversity gate (PASSED pre-scheduling, first try), 11
  never-used photos (5 candidates rejected on open-the-photo QA), Slack alerts + IG first
  comments attached at scheduling time. Ledger: `social/manifest/aug-1-14-batch.json`.
- **Testimonials blocked:** only Ashly H.'s quote text exists in-repo. Restore Maya R. /
  Leoactionz / SixSocks exact quote texts (from the CPP bundle) before quote posts resume.
- Branch `add-food-photography`: landing page, `social/`, 74-photo library, and all July
  assets committed. Buffer is pre-approved via `.claude/settings.json` (§8.2).
- **July 18–31 batch (20 posts):** 12 Pinterest + 8 Instagram. As of Jul 20: 4 sent
  (jul18/19 both channels), rest scheduled. Pinterest re-shelled per the diversity audit
  (statdark ×2, bleed ×3, device ×1, list ×2 — photo now 4/12); Slack alerts scheduled for all
  16 future posts. Ledger of record: `social/manifest/july-batch.json` (every post's
  `bufferId`/`dueAt`/`status`/`slackAlert` + diversity fields).
- **Cadence reworked (Jul 13 IG / Jul 16 Pinterest):** both channels now fully on the
  humanized schedule — all 7 weekdays covered, dayparts spread, irregular non-repeating
  minutes. All 12 Pinterest pins re-timed via `edit_post` Jul 16 and confirmed in Buffer. See §8.1.
- **Recipe pages are LIVE (built Sep 9–21 in `travi-trav3/ieatz-social/pages`):** Pinterest
  roundup pages at `ieatzhealthy.com/recipes/<slug>/` with Recipe/FAQ schema, deployed by
  Cloudflare Pages from this repo's `main`, verified by the `verify-recipes` Action. Two pages so
  far (Sep 12). No routine runs the pages phase yet; it only runs when a batch runs it (§10 step
  3a). The Sep 28 batch did not, so its pins still link to the App Store. `www.` returns
  Cloudflare 525; pages and pins use the apex only.
- **Open follow-ups:** the keyword boards exist (8, see the Pinterest bullet below); re-homing
  old Quick-Saves pins is still open. Confirm the ieatzhealthy.com domain is claimed in Pinterest
  (no `p:domain_verify` tag in `index.html`; it may be claimed by DNS or file instead).
- **Permissions (Jul 16):** `.claude/settings.json` expanded from Buffer-only to ALL
  connectors (Buffer, Notion, github, Slack, Gmail, Drive, Calendar, Figma, Stripe, Meta Ads,
  Cloudflare, Claude_Code_Remote) + WebFetch/WebSearch. **Merge this to `main`** so every
  future cloud session inherits it at start — a session only loads settings that exist on
  its checkout branch at session start (§8.2). Sep 28: operator authorized working without
  per-action approval; Bash/Edit/Write/Read/Glob/Grep added to the allowlist, and Buffer set
  to always-allow in the connector settings.

## 12. Applying this to a new account (portability)
This file is iEatz-specific; the reusable engine is the **`social-content-pipeline` skill**
(Claude Skill + mirrored Notion page). To stand up a new brand, **swap the config, keep the method:**
- **Swap (per account):** brand tokens/fonts, photo library, logo/brand mark, voice + "never/always say"
  rules, approved-testimonial list, real app/product screenshots, Buffer org + channel IDs +
  `boardServiceId`, hosting repo/branch, Slack channel, destination URL.
- **Keep (every account):** the phase order, the 8-pillar rotation discipline, the humanized
  cadence rules (§8.1), Buffer pre-approval (§8.2), the ledger resume pattern (§8.3), the
  mandatory QA gate (§6), the hard constraints (§3: no fabricated UI, real testimonials, macros
  labeled estimates), and hosting-on-raw + verify-200.
- First move on a new account: run the skill's **brand intake**, then create the account's own
  CONTROL_CENTER-style instance file so the next session resumes cleanly.

## 13. Evolution log (what changed, so learnings compound)
- **Nov 4 2026 — music on every reel, no Trial Reels, the Sunday routine:** Buffer's editor gained a
  Music picker for Instagram reels; the API did not. Claude now picks 2 or 3 tracks per reel
  (Virlo trend reads plus picks chosen for fit against the picture) and Travis adds one in Buffer
  and schedules the reel himself (F-012; `reference/REEL-SOUND.md`). Travis found that Trial Reels
  need 200 followers and the account is below that, so the Trial Reel plan and its three hook
  variants per clip are retired; one cut per clip, the hook test runs week over week (F-013).
  Content is drafted every Sunday for the week two weeks out (F-014). The set gate checks the
  picks, not the music. Virlo still needs `dev.virlo.ai` allowed in the cloud environment.
- **Oct 30 2026 — the reboot (doc "iEatz Social Reboot", approved):** the content got worse
  because the inputs ran out, not because the rules got looser. Voice rewritten
  (`feedback/RULES.md`, "The voice", F-007); every rotation rule that picked the shell dropped
  from `diversity-gate.js` (now the set gate: truth, rationale, hero reuse, dedupe, footer home,
  plus own-photos-first from Nov 15 with the library as the fallback, F-008, and a track on every reel, F-009); copy gate gains the
  eight-word headline, the hook type, the hashtag cap and the stop words. Every photo in
  `photos.json` is tagged `source: "stock"`; our own photos arrive via the Drive inbox as
  `source: "own"`. The week is planned from footage, not from a calendar: no footage means
  send-this Thursday, cookbook Wednesday and one pin a day, nothing else. Reels ship as three hook
  variants (`variantOf`) at 17:15 PT as Trial Reels, pins at 12:10 PT; music and the Trial Reel
  toggle are Travis's two manual steps in Buffer, named in every reel alert. Friday: the
  scorecard in #social against the baseline (Instagram reach 173, best reel under 300 views,
  Pinterest impressions 42). §5's eight-pillar rotation and §2's voice are superseded (see RULES.md).
- **Oct 25 2026 — the honest review and the first real footage:** Travis on the Oct 26 to Nov 1
  queue: "a lot of poor quality ones, it all feels the same, not appetizing." Eight posts pulled to
  drafts; the real-photo posts stay. His first phone clip (grocery aisle, tilt to the cart) became
  the Monday reel through the new `footage` shell and `render-footage.js`. Diagnosis written into
  the reply and the log: copy written to the gates instead of to appetite, half the posts with no
  food in them, no photo in the library that matches a recipe we write about, two visual families
  however many shells exist. Next batch is planned from his footage and a reference board he picks,
  and the rationale table is reviewed by him before anything is scheduled.
- **Oct 22 2026 — F-004, the rationale gate:** Travis caught two scheduled posts the same
  afternoon the first round shipped: the SixSocks quote over an empty kitchen ("just a photo of
  cabinets") and a text-thread sketch about pasta ("not funny or insightful or relevant to the value
  prop"). Both were shells picked to satisfy rotation, with content written to fit the shell. Every
  render-batch post now carries `why` and `app`, the copy gate refuses a post without them or a
  thread where iEatz never appears, the rationale table prints for the human review, and hotfixes
  beat rotation. Four posts replaced before publishing (o23, p24, and two from the new batch).
- **Oct 22 2026 — composition fixes, round one (from the render audit; the full overhaul plan is
  with Travis for approval):** Buffer metrics for Sep 22 to Oct 22 showed 173 people reached on
  Instagram and 42 impressions on Pinterest, and the audit found the last three batches were
  about 60 percent type-only cream frames from `poster` and `list`, with recipe carousels that
  showed no food. Shipped: the `steps` shell (photo band + numbered steps + readout) and a
  carousel interior rule in `expand()`; the poster fit bug (every poster had been shrinking to
  the 84 px floor because line-height 0.9 overflowed the box) and the underline that fragmented
  when a phrase wrapped; poster and thread recomposed as one centred block; one badge home per
  surface (`FOOTER_HOME`) and the footer-rotation rules removed from the diversity gate; six
  brand-in-frame photos flagged and refused at render with the nine low-res ones (the brand flag
  was retired Oct 30: logos are fine); a channel
  health step in the Monday routine. `batches/r4-smoke.json` renders the lot. Next: type scale
  tokens, the composition gate (`layout-gate.js`), the reference board, reels with a sound bed.
- **Oct 16 2026 — "Send this to" pillar (the brief's task 0, done):** first prop-driven series
  shell, `sendthis` (hook, payoff, variant, showRule), ported from Korian's text-only posts via the
  Claude Design export. Two mechanics it establishes are the pattern for the steps, persona and
  CTA templates still to come: **font-size tiers by character count** (three tiers in the shell,
  never a silent shrink past the smallest) and a **render-time safe-zone assertion**
  (`data-safe="<pad>,<max bottom fraction>"` on any element; `doc.js` fails the render line when
  the box leaves the safe zone, crosses the bottom-15% caption band, or a word overflows). Also:
  footer value `badge-bc` (badge centred), token `--green-pale`, *series ledgers* (`"series"` in a
  ledger demotes the set rules to warnings; weekly batches merge them with `--with`), and the
  lowercase house style enforced from `copy-allowlist.txt`. The brief named `ieatz-social`,
  `content.json`, `manifest.json` and `CONTENT-ENGINE-UPDATE.md`: none of those exist (that repo
  is the Pinterest pages repo only), so the work landed in this pipeline and this file carries the
  task-0 note.
- **Sep 28 2026 — first look at the numbers:** six weeks of metrics show near-zero distribution
  on both channels (see §11 baseline). Every earlier fix (grid variety, diversity gate, v2 shells)
  improved how the feed looks; none addressed reach. Also this week: a split pin claimed two fridge
  photos over one fridge and one bowl, and passed both gates and the first QA pass. Gates check
  form, not whether a photo backs its words, so a person previews the contact sheet before a
  batch is scheduled.
- **Sep 25 2026 — v2 engine (creative direction refresh):** the feed read as one post repeated
  because every shell shared one anatomy (eyebrow, italic tail, badge+URL footer). Engine now:
  footer and eyebrow are props; six new shells (receipt, poster, collage, split, thread, sharpie)
  plus a carousel container; JetBrains Mono (utility) and Permanent Marker (sharpie only) added;
  every shell renders at 1080x1350, 1000x1500 and 1080x1920; `render-motion.js` makes reels from
  the same templates; photos carry a `style` tag and get a render-time grade; `photoClaim` is
  required; diversity gate v2 caps accent tails, eyebrows, footers and plated photos and requires
  a carousel and a reel per IG week; a copy gate fails em dashes, "not X, it's Y" and Title Case.
  statdark/recipe/quote are deprecated. Legacy batches still re-render byte-identical
  (`compat-check.js`).
- **Jul 20 2026 — diversity audit executed (root-cause fix for monoculture):** operator flagged
  that pillars/templates weren't actually rotating. Findings: 11/12 July pins shipped on one
  tPhoto shell; 3 near-duplicate "one grocery run" messages; every caption a product pitch, 13/20
  on a receipt-scan closer; template library was scattered across 7 one-off scripts with only 4
  shells in base.css. Fixes: consolidated harness (`templates.js` registry + `render-batch.js`,
  all CSS in `base.css`, legacy scripts archived); pin-dimension dark/bleed/device/list shells;
  6 pins re-shelled + jul28 to list + jul24 title de-duped + 4 caption closers varied via
  edit_post; **new mandatory batch diversity gate** (`diversity-gate.js`, rules-as-code on ledger
  fields pillar/topic/template/surface/heroPhoto/cta) + contact-sheet review (§10 steps 2/5).
  Root cause named: rules were prose with no enforcement step, and the grid-variety rule was
  IG-framed so Pinterest was skipped. Remaining July gate flags are sent-post legacy only.
- **Jul 20 2026 — Slack alerts made mandatory-immediate:** engagement alerts were spec'd but never
  scheduled until the operator noticed. New rule (§9/§10): Buffer write → Slack write → ledger
  write as one unit; 16 July alerts scheduled (4 already-sent posts skipped as stale).
- **Jul 2026 — photo library:** 4 dishes → **74 photos** across 5 categories, indexed in
  `assets/photos/photos.json`. QA lesson: slugs lie (a "gluten-free" pick showed bread) — open every image.
- **Jul 2026 — pillars:** 5 → **8** (added Pantry/Fridge, Health/Diet, Grocery/Instacart as topic axes).
- **Jul 13 2026 — cadence:** killed the rigid M/W/F + fixed-slot grid. New rule: cover all 7
  weekdays, vary dayparts, irregular non-repeating minutes, let `sent` metrics teach each account
  its own best times (§8.1).
- **Jul 2026 — autonomy:** established Buffer pre-approval via `.claude/settings.json` allow-rule
  and documented the "settings load at session start" gotcha (§8.2).
- **Jul 2026 — reliability:** formalized the `manifest/<batch>.json` ledger as the idempotent
  resume source-of-truth for scheduling through connector flapping (§8.3); confirmed parallel
  `edit_post` works once Buffer is allow-listed (§8.4).
- **Jul 2026 — hosting:** corrected Pages→`raw.githubusercontent.com` (Pages/`github.io` is
  egress-blocked); branch that serves images must stay alive until posts publish.
- **Aug 2026 (planned):** SEO/AEO recipe-page Content Hub (`CONTENT_HUB.md`); install-trend KPI
  over per-post attribution.
- **Jul 13 2026 — grid-variety fix:** operator flagged the IG grid as monotone — 5 of 8 July posts
  were the same photo-top+cream-panel shell (3 consecutive), and ALL templates shared one cream
  anatomy. Added 3 shells in `render/grid-fix-render.js` (`ig-statdark` deep-green stat,
  `ig-bleed` full-bleed photo overlay, `ig-quotedark` dark testimonial overlay) and swapped 5
  scheduled posts to v2 assets via edit_post. New rule (Skill Phase 2): rotate SURFACES
  (paper/deep-green/full-bleed), no two adjacent posts share a shell, plan against the live grid.
- **Jul 16 2026 — Pinterest re-space executed + permission root cause:** applied the humanized
  times to all 12 pins (edit_post, whole-post carry-forward; titles fetched via get_post because
  list_posts omits `metadata`). Diagnosed the endless-approval loop: the allow-rule file was
  committed MID-session, and settings only load at session START — nothing in-session can reload
  them. Expanded the allowlist to every connector; verified an aborted parallel batch can still
  land its FIRST call (always re-check with list_posts before retrying, or you double-edit).
- **Jul 13 2026 — skill merge (two branched sessions → one):** folded a parallel session's deltas
  into the `social-content-pipeline` skill: partner/co-marketing discipline; inherit-and-remediate
  an existing queue (audit → safety-hold to draft preserving `dueAt` → triage; repair-in-place >
  delete > template-substitute); escalate a photography shot-list + min-source-resolution QA fail;
  egress is broader than Pages (sample partner colors from screenshots); font-acquisition mechanic;
  persist the render harness portably; recipe+macros derivable from a photo; Slack alert keyed to
  actual `sent`/`externalLink`; tool-availability ≠ connector-state; verify destination URL.
  Conflict C12 resolved canonical-wins (see Pending cleanup above re: Pinterest re-spacing).
