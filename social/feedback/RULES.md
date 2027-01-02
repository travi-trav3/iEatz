# The rules

Rewritten 2026-12-20 as one short file. Every rule keeps its F-id. The full write-ups (what
happened, Travis's words, how each is enforced) are in
`../reference/archive/RULES-full-to-2026-12-18.md`. Open that when a rule's reason matters.

New rules are added at the bottom under "New since the rewrite", as the next F-number, with the
date, the source and Travis's words. Fold them into the sections above once a month.

## Truth (never bends)

- **F-001** iEatz does not read, scan or recognise a photo of food, a fridge, a counter or a
  plate. It imports a receipt (a photo of a receipt is fine), takes what you add by hand, writes
  recipes with estimated calories and macros and step by step instructions, and sends missing
  items to Instacart. "Tell iEatz what's in the fridge" is fine. "Snap your fridge" is not.
- Real app screens only. Never draw or invent one. Every recipe card in frame has its photo; a
  grey or blank card is cropped out and reported as an app bug (**F-029**).
- Testimonials only from Maya R., Leoactionz, SixSocks, Ashly H. No invented quotes or ratings.
- Macros are labeled estimates. No invented statistics. Check every number by hand.
- **F-002, F-022, F-026** What the copy or a mark says about a photo is literally true of the
  photo. A circle sits on the thing its label names. Name the food that is actually there. If
  you cannot tell what it is, ask Travis.

## The idea (decided before anything is rendered)

- **Concept first.** No post is built until Travis has kept its concept card
  (`../concepts/README.md`).
- **F-004** Every post has a `why` (what makes it worth a stranger's second) and an `app` line
  (the real capability in it). If the `app` line cannot be written, it is not an iEatz post.
- **F-025** The situation has to need the app. Two ingredients anyone would combine, or a dish
  the person had already chosen, is a dead concept. A reel that builds a problem ends on a real
  app screen and one plain sentence about what iEatz does about it.
- **F-028** When the app answers, the answer adds something: a dish they would not have named,
  a week's plan, the numbers, the cart. A recipe title that is the ingredient list with a verb
  in front does not ship.
- **F-024** One post that worked is evidence, not a weekly format. The quiz concept runs at most
  once in 28 days per channel, the lineup layout at most once in 14.
- **F-022** One frame, one story. A holiday or campaign set uses photos of that occasion only.
  Humor comes from a true observation about people, never from the product mechanic.

## Voice

iEatz sounds like a 27 year old who refuses to go to the store, cooks what is in the fridge and
is a little too proud of the result. A person, never a wellness brand.

- **F-005** The headline is a problem, a promise with a number, or a surprise. About eight
  words. No jargon of ours ("add the board", "tell iEatz").
- **F-021** Headlines and subheaders are complete sentences a person would say out loud.
  Fragments only inside a text bubble, a quote or a chip.
- **F-018** No word alone on a line. A number stays with its unit.
- **F-006** Captions name the pain and build the want. They never give the recipe away. The
  dish, the time and the protein are the most a caption gives.
- **F-007** Write like a text message. Lowercase is fine. "Verify for allergens" goes last.
  Words we do not use: fridge-first, editorial, wellness, nourish, elevate, hack, unlock,
  journey, delicious.
- **Search words (Dec 20).** The phrase a person would type goes in the caption's first line,
  on the image where it reads naturally, and in the alt text. Three to five hashtags, all plain
  search terms.
- **F-015** Every Instagram post has a first comment, sent with the draft. It is a reply to the
  one thing the viewer just saw, one line, 20 words at most, no hashtags, no link. It may ask
  one real question. It never says COOKBOOK.

## Images

- **F-023** No type-only frames. A single image carries a real photo and a payoff.
- **F-003** On paper layouts type sits on clear paper, never over a photo.
- **F-028** No static phone-on-a-card on Instagram. App proof there is a screen recording.
- **F-020** Use the whole set of layouts. Never the same one twice in a row on a channel, never
  more than twice in a week. Footage reels are exempt.
- **F-019** Every post is reviewed on its rendered image by someone who did not build it: the
  `creative-reviewer` agent (`../reference/CREATIVE-QA.md`). What a stranger reads in two
  seconds has to be the message. Anything less is another round.
- **Grid (Dec 20).** Feed posts are 1080x1350. Nothing that must be read sits within 40 px of
  the left or right edge, because the profile grid crops to 3:4.
- **Mix (Dec 20).** Carousels first. A single image only when the idea is one frame.

## Photos

- **F-008** Own photos first, then library photos never used, then library photos rested 60
  days. `node social/render/photo-usage.js` prints the supply in that order. A photo used in the
  last 30 days rests. Flagged photos (`low-res`, `empty-scene`, `no-consent`) are never used.
  A brand label in frame is fine. A thin week for lack of an own photo is not.
- New stock: free-licence only, with the photo page recorded in `photos.json` (F-023).

## Reels

- **F-017** Default cut: the finished dish with a hand in it in the first two seconds and a
  title card with the dish and its time. Then hands-only process, a new shot about every
  second. Optional real app screen for the last 3 to 6 seconds. End on the dish so it loops.
  8 to 20 seconds.
- **F-016** Faceless is the default. Lead with "rescue what is already in your fridge". No
  "I've been doing X for years and just found this" hook. Judge on shares, saves and watch
  time, never on views against the niche.
- **F-030** A reel is drafted with its track attached (`buffer-api.js audio`). Travis hears it
  in Buffer and swaps it if it is wrong. Picks are never called trending unless they came from
  `audio --trending`.
- **F-013** One cut per clip. No hook-variant cuts. Trial Reels come back as a proposal once the
  account passes 200 followers.
- **TikTok (Dec 20).** Every finished reel also goes to TikTok, footage reels first, with its
  own sound or a track baked into the file. See the playbook, section 7.

## Pinterest

- **F-031** A pin shows food someone wants to eat, large and well lit. The image pays off the
  title. Facts are the app's own. Clean brand type, no handwriting, no failure jokes. Plan a
  month ahead of the season.
- **Links (Dec 20).** A pin links to a page on ieatzhealthy.com that matches it. Never the App
  Store, Instacart or the bare homepage. No matching page, no pin. See the playbook, section 6.

## Buffer and people

- **F-010** Everything goes into Buffer as a draft the day it is cut, with its `bufferId` in the
  ledger. Travis schedules. Drafts are converted in place, never re-created.
- **F-027** Notes are read through `buffer-api.js`, never through the connector's `notes` field.
  An empty result is checked against a post known to have a note. Buffer reads and writes do not
  need a prompt each time. New creative still lands as a draft.
- **F-014** The Sunday routine drafts the week that starts 15 days later.
- **F-011** Nothing is posted to Slack under Travis's name. Reminders go to his own DM only.
- **Links (Dec 20).** Instagram and TikTok use the smart link, `https://onelink.to/2xynd2`.
- **F-033 (Dec 21 2026)** TikTok: the link goes in a first comment and the caption says "link in
  the comments". The TikTok bio has no link. Buffer has no TikTok first comment, so Travis posts
  and pins the comment by hand; a reminder goes to his own Slack DM for auto-published posts.

## Retired

- F-009 (three hook cuts, Trial Reels) - replaced by F-012 to F-014.
- F-012's "needs music" tag and music block - replaced by F-030.
- The "post like a human" cadence rules (odd minutes, random gaps) - retired Dec 20.
- The App Store-only link - replaced by the smart link Dec 20.
- Rotation rules that picked the layout before the idea - dropped Oct 30.
- The type-only poster and the static phone card on Instagram - F-023, F-028.

## Keep doing

See `../concepts/approved.md`.

## New since the rewrite

- **F-032 (Dec 20 2026)** AI voices are allowed if they are human-like. Travis: "Yes, allow Ai
  voices if they are human like". This replaces "No AI voices" in `assets/audio/README.md`.
  How we apply it (Claude's reading, not Travis's words): a clone of a real person's voice with
  that person's consent, never a stock narrator. Travis listens to every draft before it is
  scheduled, because Claude cannot hear the result. A post with an AI voice sets the AI-generated
  flag in Buffer, which TikTok requires for realistic synthetic audio.

- **F-034 (Dec 26 2026)** Stock and web photos are allowed where they fit the copy. Travis: "Don't
  only rely on the folder of photos, you can use some of the stock photos as well - just have to
  use them thoughtfully and not too frequently. You can also fetch from the web and/or get images
  that fit your copy any way you want to find them. I don't care as much about the path as I do
  the output. You are judged in the output only." This loosens F-008: the photo that makes the
  line land wins, own or not. How we apply it (Claude's reading): still free-licence only with the
  source recorded, still literally true of what the copy says (F-022), at most about half the
  photos in a post, and the ledger row says why in `stockOk`. Checked Dec 26: Unsplash, Pexels and
  Pixabay turn away automated requests from this environment and Openverse rate-limits it, so
  new web photos need a free API key (Pexels or Unsplash) saved as an environment credential.
  Until then the library is the supply.
- **Assume one or two in five ship (Dec 26 2026).** Travis: "we need to assume out of every 5 posts
  you make, only 1 or 2 will be approved." Build about three times what the week needs, on
  different ideas, and never count a draft as a filled slot.

- **F-035 (Dec 29 2026)** One style, never one skeleton. Travis on the three storyboards: "you're
  just following the same exact pattern every single time... it goes very predictable, and it's
  following the day pattern... the end card's the same. The card before that with the same exact
  recipes even is the same... we need to use the same animation style and use of sound, but come up
  with different frames so that it has novelty and uniqueness, like a human with ideas and not just
  a machine that's refining a new piece to fit in the same slot." What stays the same across
  animated shorts: the drawn look, and sound built with the picture. What must differ every time:
  the structure, the device that counts or cuts (no date tag by default), how the app's answer
  appears (not a stack of three recipe cards by default), which recipes are used, and how the film
  signs off (the sign-off lives inside the scene, not on a shared end card). Before building, write
  one line per film saying what its structure is and check no two lines match. This applies to
  statics as well: a layout is a tool, a repeated story shape is a rut (F-024).

- **F-036 (Dec 31 2026)** Films are not tied to the app's pictures, recipes or screens. Travis, on
  the video concepts: "That omelet image is terrible it looks like a fake plastic dog toy. Don't
  confine yourself to app imagery/food photography or recipes. Make recipe cards up and create food
  photography yourself. Don't relying app ui it's getting oberhauled soon". How we apply it
  (Claude's reading, not Travis's words): a film may use a dish written for it and a food picture
  made for it. Until the new app is recorded, no app screen and no app recipe photo goes in a film.
  A made-up recipe card is the film's own graphic and never imitates an app screen. F-001 does not
  move: what the film says the app does is still true, and a calorie or macro number is shown only
  if worked out from the ingredients and labelled an estimate. This replaces "Real app screens
  only" and the six-film recipe limit for films. Open question for Travis: whether it also covers
  static posts and pins.
- **Concept notices carry more (Dec 31 2026).** Travis: "In the future I need to know more about
  the concepts to choose." The notice gives, for each card, the hook, what happens on screen, how
  the app's answer appears and the main risk, in two or three short lines.

- **F-037 (Jan 2 2027)** It is obvious the dish was made. The test: a reasonable viewer, in scroll
  mode, on one quick first view, should not be likely to read the app's answer as something
  store-bought. Travis, on the couch film (tortilla crisps with honey yogurt): "humans are not so
  dumb that they need an app to tell them they have pita chips and dip.... if the pita chips were
  made from ingredients they have, then that is awesome". What passes: the film and the recipe
  clearly show the raw ingredients and what they were turned into, held long enough to take in.
  A dish that looks good enough to be store-bought is not a problem. Travis: "if its clear that it
  was made, then thats great and even more impressive". Do not reject a dish for its type. In the
  couch film the recipe card had the steps but moved too fast: "a quick and first view is all we
  have on these channels". (Same day, Travis loosened Claude's first version, which banned any dish
  that could pass for store-bought.)

- **F-038 (Jan 2 2027)** A recipe is real work with real ingredients. Travis: "in general all ieatz
  recipes and components of recipes (i.e. the dip is one component, tortillas are another) should have
  at least 3 steps and 3 raw ingredients (spices count)." So count each component by itself, not the
  dish as a whole. Plain yogurt with honey on top is not a dip recipe; apples diced, cooked in honey
  butter and cinnamon, and spooned over yogurt is. "In general": an exception needs a reason, written
  in the film note. He also asked that it be obvious iEatz gave the recipe and the food was the
  result, so the film says both.

_Add the next rule here as F-039._
