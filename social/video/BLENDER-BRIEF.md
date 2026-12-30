# Brief: photoreal shorts for iEatz, built in Blender

You are picking up a line of work that started on Dec 28 2026 in a cloud session. This brief is
everything that session learned. Read it once, then read the files it points to. Where this brief
and `social/feedback/RULES.md` disagree, the rules win.

## What we are making, and why

iEatz Healthy is a recipe app. Travis runs its Instagram and TikTok for the founder, Korian. The
accounts are small, so the only number that matters is reach to strangers.

Real phone footage is what has reached strangers (one reel reached 1,161 people, average watch
8.7 seconds). But new footage depends on Travis and Korian filming, and they are the bottleneck.
So there is a second lane: short films made entirely in code. Four exist so far, drawn in a flat
illustrated style with sound synthesised in code. Travis approved that style ("That pilot video
looks good!") and the sound ("the sound is great... sync'd up perfectly and thoughtfully done").
He then asked for something "a little more photorealistic" for part of the feed. That is your job.

A finished film is a 1080x1920 MP4, 9 to 15 seconds, with its sound baked into the file, that a
stranger understands with the sound off and enjoys more with it on.

Be honest with Travis about results. None of this has reach numbers yet. Do not promise views.

## Truth rules. These never bend.

- **iEatz does not look at food.** It does not read, scan or recognise a photo of a fridge, a
  counter or a plate. It scans a grocery receipt, or you type in what you have. Then it writes
  recipes with estimated calories and macros, and can send missing items to Instacart.
  Nothing on screen may even suggest the app is scanning a fridge. An earlier cut had light bars
  sweeping a shelf just before the recipes appeared, and a reviewer read it as a fridge scan.
- **Never draw or model an app screen.** App content on screen is the real thing: the app's own
  recipe photos (`assets/photos/app-recipe-*.jpg`) with the name, minutes and calories exactly as
  the app shows them (recorded in `assets/photos/photos.json`). Say "about 320 cal" and show
  "Calories are estimates." at a size a phone can read.
- **No invented numbers.** No made-up prices, statistics or totals.
- **What a label says about a picture is literally true.** If the list says three peppers, the
  photo shows three. Reviewers have caught this kind of slip in every film so far.

This matters more in photoreal than it did in the drawn films. A drawn fridge is obviously a
drawing. A rendered one looks like evidence.

## What Blender is for, and what it is not for

Use it for what looks real when built from code: fridges, glass, packaging, cartons, jars,
counters, doors, paper, light and shadow, depth of field.

Do not model cooked food or leafy greens as the hero. That is the hardest thing in 3D, and from
code it reads as good 3D, not as a photo. When a film needs a finished dish, use the app's real
photograph of it, placed in the scene the way a photo would really exist there (a print on the
fridge door, a phone-sized card on the counter, a picture seen through a window) or added in the
edit. Never present rendered food as what a recipe produces.

Realistic synthetic video has to carry the AI-generated label on Instagram and TikTok. Tell Travis
on every film so he sets it when he schedules.

## How to come up with a concept

Read `social/concepts/approved.md` and `social/concepts/rejected.md` first. They are Travis's
taste in his own words. Then read `social/concepts/week-2027-01-03.md` for the card format.

What every film so far has had:

- **One place.** A fridge, a table, a front door, a receipt. No scene change to explain.
- **A person's real problem at a real moment.** 6:40 pm with no plan. Night four of the same
  dinner. Day 8 of a resolution. The joke is about the person, never about the product.
- **A problem that needs the app.** If anyone could solve it without iEatz, it is a dead concept.
  Two ingredients anyone would combine, or a dish the person had already chosen, have both been
  rejected.
- **A real input, then a real answer that adds something.** The person scans a receipt or types a
  list. The answer is a dish they would not have named, with its numbers.
- **A hook in the first frame.** The headline is fully on screen at frame 0, because the first
  frame is also the cover. About eight words, a complete sentence a person would say out loud.

And the rule Travis added on Dec 29, which is the one most likely to catch you (F-035):

> "you're just following the same exact pattern every single time... we need to use the same
> animation style and use of sound, but come up with different frames so that it has novelty and
> uniqueness, like a human with ideas and not just a machine that's refining a new piece to fit
> in the same slot."

So the look and the sound approach stay constant, and everything else changes from film to film:
the structure, the device that counts or cuts, the way the app's answer appears, the recipes, and
the sign-off. The sign-off lives inside the scene, not on a shared end card. Before you build,
write one line describing the film's structure and check it against these four. If yours matches
one, start again.

| Film | Structure |
|---|---|
| Spinach | A fridge. The door shutting is the cut, each cut jumps days, then time rewinds |
| Chicken | A table from above. Four identical plates and four identical notes, then three real dishes arrive on one spinning plate. A label strip signs off |
| Doorbell | One held shot of a front door, scored like sheet music: a note per delivery, then a rest. One dish seen through the window. The doormat signs off |
| Receipt | One continuous scroll down a single long receipt. The dinners are coupons printed on it and its footer signs off |

Photoreal gives you things the drawn films could not do: real light as a storyteller (a fridge
bulb, a phone glow, morning sun moving across a counter), shallow focus that pulls between two
objects, reflections, a camera that moves through a space. Build concepts on those. Do not redo
a drawn film in 3D.

Concept first, always. Write the cards, Travis keeps or kills each one, and nothing is rendered
before that. The one exception is when he hands you cards himself, as in
`social/video/OVERNIGHT-RUN.md`: those are already kept. Then render three to five still frames as a storyboard and get his answer on those
before the full render. A full render is hours on this machine. A still is minutes.

## The sound

This is the part Travis praised, so keep the approach exactly and change the content every time.

**The approach.** The soundtrack is synthesised in code. No samples, no library tracks, so there
is nothing to licence and the file can go to TikTok, where Buffer cannot attach music. Every cue is
placed from the film's own frame numbers, so sound and picture cannot drift. The tools are in
`social/video/audio/kit.py`. Read `chicken_sound.py`, `doorbell_sound.py` and `receipt_sound.py`
to see how a film uses them. `kit.py` assumes 30 frames a second: change `FPS` if you render at 24.

**The sound tells the story.** It is not a track laid over the picture. Each film has one sound
idea, written in a sentence before any code:

- Spinach: the tune is bright on day one, thinner on day four, and stops on day nine, leaving a
  fridge hum and a fly. It returns when the recipes land.
- Chicken: one flat note, four times. The first tune in the film is the three dinners arriving.
- Doorbell: the bell sags a little flatter every night. The punchline is the ring that does not
  come, then a pan sizzling.
- Receipt: the printer is the instrument. The notes that play as each line is scanned become the
  tune.

Silence and a missing sound have been the strongest moves. Use them.

**The palette.** A soft wooden pluck, close to a marimba (a sine with a fast decay and a short
knock from its fourth harmonic). C major, mostly pentatonic. Eighth notes at about 112 beats a
minute. A soft sine bass on the first beat of each bar. Objects in the scene make their own
sounds, also synthesised: a door thunk, ceramic on a table, a fork tap, a receipt printer, a
two-tone doorbell, a pan. One warm chord to close (C3, G3, E4, G4, D5). Keep it small and dry.
Nothing cinematic, no risers, no drums.

**The mix.** About -14 LUFS, true peak at or under -1.5 dBFS, AAC 192k at 48 kHz.
`social/video/build.sh` shows the ffmpeg steps.

**You cannot hear it.** Check loudness with ffmpeg's `ebur128`, and draw a spectrogram to confirm
each cue lands on its frame. Say plainly to Travis that the sound has not been heard. He listens
before anything is scheduled.

## Making it on this machine

The Mac is a fanless M4 MacBook Air with 16 GB. Use Cycles with the Metal GPU.

- **Time one frame before planning anything.** `social/video/blender/fridge_test.py` is a small
  test scene. In the cloud container, on four CPUs, one 1080x1920 frame at 96 samples took 299
  seconds. Your number decides how long a film can be.
- **Render an image sequence, never straight to video.** A crash then loses one frame, and you can
  resume. Render in chunks so the machine can cool: with no fan it slows as it heats.
- **Spend frames carefully.** 24 frames a second is a film look and a fifth fewer frames than 30.
  Denoise and keep samples modest. A held shot with a slow move is cheaper and usually better.
- **Put the type on afterwards.** The brand type, safe zones and real app content are already
  built in the Remotion project in `social/video/` (`src/kit.jsx`). Render clean picture in
  Blender, then lay the headline, the app's recipe content and the sign-off over it there.
  Brand facts: display type Instrument Serif, body Inter Tight, green `#1F8B4C`, paper `#F5F2EA`.

## What the platforms need

- 1080x1920. Nothing that must be read in the top 250 px or the bottom 330 px. On TikTok also
  keep text out of the right 140 px.
- It has to work muted. The words on screen carry the story. Sound is the reward.
- 9 to 15 seconds. End on something that lets it loop.
- Judge a film on shares, saves and watch time. Likes do not count.

## Before you call a film done

Give the frames, and only the frames, to the `creative-reviewer` agent in this repo. No brief, no
caption, no explanation. It says what a stranger reads. Two rounds. Every round so far has found
a real error, and the same kinds keep coming back:

- the count in the headline does not match the picture at frame 0
- a recipe needs something the typed list or the receipt does not contain
- a dish photo that does not look like its name
- the estimate label is too small to read on a phone
- text sitting where the platform's own buttons and caption go
- the word "scan" near anything that is not a receipt

## Working with Travis

- Engine work goes to the `add-food-photography` branch. Never `main`, never merge the two.
- Finished films go in the Drive folder "Animated shorts (finished, for review)". New posts enter
  Buffer as drafts only, and Travis schedules. If you cannot reach Buffer, hand him the file.
- Never post to Slack as Travis unless he asks for that exact post.
- Write to him in short plain sentences. Hyphens, not em dashes. Say what is wrong before what is
  right, take one position, and report what you did not check.
- Assume one or two of every five things you make get approved. Make more than the week needs,
  on different ideas.
