# Overnight run: three photoreal shorts

Travis is asleep. This run is unattended and should take six to eight hours. Read
`social/video/BLENDER-BRIEF.md` first. This file adds what is different tonight.

## What is different tonight

- **The concepts are already kept.** The three cards below are Travis's go-ahead for this run. Do
  not wait for approval of cards or storyboards. Still make the storyboard stills, because they
  are how you catch a bad idea cheaply, but you are the one who judges them.
- **Never stop to ask.** Nobody will answer. When you hit a choice, take the option the brief and
  the rules point to, write one line about it in the report, and keep going. If a film is blocked,
  write why and move to the next one.
- **Finished beats started.** Work in the order P1, P2, P3. Complete a film, with sound, review
  and commit, before you begin the next. Two finished films are worth more than three half-done.
- **Nothing leaves this machine except git.** Do not write to Buffer, do not post to Slack, do
  not touch `main`. Commit and push to `add-food-photography` after each film, so the work
  survives if the session dies.

## Keeping the machine alive

- Run every long command under `caffeinate -i` so the Mac does not sleep mid-render.
- Render image sequences in chunks of about 40 frames and check each chunk landed. If a render
  dies, resume from the last good frame. Never restart a film from zero.
- The laptop has no fan. If frame times climb past double the first measurement, pause for a few
  minutes between chunks.

## The time budget

Measure before you plan. Render one final-quality frame of your first scene and time it.

- Give each film at most two hours of final render. Work backwards from your frame time to the
  resolution, samples, frame rate and length that fit. 24 frames a second and 9 to 11 seconds is
  a good default. If 1080x1920 does not fit, render at 720x1280 and upscale with ffmpeg.
- Do all your iterating on previews: quarter resolution, low samples, every fourth frame. A
  preview pass should take minutes. The full render happens once per film, at the end.
- Plan holds. Where nothing moves, render one frame and hold it in the edit, with grain added
  there so it does not look frozen. This is the cheapest way to buy screen time.

## The loop for each film, and when to stop

1. Write the film's structure in one line and its sound idea in one line. Check the structure
   against the four existing films and the other two cards.
2. Build the scene. Render three to five stills at final quality. Look at them hard: does it look
   real, is the light doing the storytelling, can a stranger tell what the problem is?
3. Animate. Iterate on previews until the timing reads with the sound off.
4. Final render. Add type, the app's real content and the sign-off in the Remotion project.
5. Build the sound in code and mix it in. Check loudness and cue timing.
6. Give frames only to the `creative-reviewer` agent. Fix what it finds. If it says a
   scrolling viewer would likely read the food as store-bought, make the ingredients and the making
   clearer, or hold them longer (F-037). The dish itself can stay.
7. Then ask yourself one question: is there a change you can name that would make a stranger
   more likely to keep watching, or that fixes something untrue or unreadable? If yes, make it
   and go back to step 6.

Stop on a film when a review round finds no error of fact, legibility or product truth, and you
cannot name a change of that kind. Polishing past that point is not improvement. Three review
rounds is the ceiling: after the third, ship what you have and list what still bothers you.
The exception is F-037: if the last review still says a scrolling viewer would likely read the food as
store-bought, do not draft the film in Buffer. Say so in the report.

A change that needs a new full render has to be worth two hours. Most improvements at that stage
belong in the edit, the type or the sound.

## The morning report

Write `social/video/OVERNIGHT-REPORT.md` and commit it last. Travis reads it over coffee, so put
the state first and keep it short:

- what is finished, with file paths, and what is not, with the reason
- your measured frame time, and the settings each film was rendered at
- every decision you made that he might have made differently
- what you did not check. The sound has not been heard by anyone. Say so.
- that each film needs the AI-generated label when it is scheduled

## The three cards

All three are kitchens, because that is where iEatz lives. They are different films because the
structure, the thing that counts, the way the answer appears and the sign-off all differ. Each
shows the app's answer as the app's real photograph, never as rendered food.

### P1 · The sauce shelf
Hook:      You own nine sauces and no dinner.
Who:       someone staring into a fridge full of condiments at 7 pm
Place:     inside a fridge, at the door shelf. Glass jars and bottles in a row: mustard, hot
           sauce, pickles, jam, soy sauce, mayo, ketchup, dressing, salsa. Plain labels, no real
           brands. Behind them, out of focus at first: an egg carton, a pack of tortillas, a block
           of cheddar, a bag of spinach, tomatoes.
Structure: one continuous slow dolly along the shelf with the focus racking from jar to jar. At
           the end of the shelf the focus pulls past the last jar to the real food behind it.
           Then the door swings shut once, and on the outside of the door a magnet holds a print
           of the dish.
Counts by: the jars passing, one at a time
Sound:     the jars are the instrument. Each one rings a different glass note as the focus lands
           on it, a rising scale of nine. The tenth note is missing: the focus lands on the eggs
           and there is only fridge hum. The door thunk is the downbeat, and the same nine notes
           come back as a tune.
App:       type in what is really there (eggs, tortillas, cheddar, spinach, tomatoes) and iEatz
           writes Cheesy Spinach and Tomato Quesadilla, 20 min, about 410 cal
           (`assets/photos/app-recipe-spinach-quesadilla.jpg`)
Sign-off:  a second magnet on the door, holding a small card with the brand mark and
           "Type in what you have. Free on iOS and Android."
Watch for: the door shutting is how the spinach film cuts. Here it happens once, as the reveal.
           If it starts to feel like that film, end on the rack focus and put the print on the
           shelf rail instead.

### P2 · The plan on the fridge
Hook:      Sunday you planned seven dinners. It is Wednesday.
Who:       someone whose meal plan died on day three, as it does every week
Place:     the outside of a fridge door. A paper weekly planner under magnets, with a grocery
           receipt pinned beside it from the start.
Structure: one slow push-in on the door. Sticky notes and a takeout menu get stuck over the plan
           one at a time ("pizza?", "leftovers", "cereal"), until the plan is buried. Then
           everything drops off at once, and the only paper left is the receipt.
Counts by: the notes covering the plan
Sound:     every note that goes up is a magnet click, and the clicks pile into a rhythm that
           gets crowded and falls out of time. Then paper fluttering down, and silence. One clean
           click as a new sheet slides under the magnet, and the tune starts in time.
App:       the receipt was there the whole time. Scan it and iEatz writes the dinners: Lemon
           Herb Grilled Chicken with Quinoa and Spinach Salad (30 min, about 480 cal), Spicy
           Chicken and Potato Skillet (35 min, about 500 cal), Spinach & Cheese Stuffed Bell
           Peppers (35 min, about 320 cal). They arrive as one printed sheet with the app's three
           photos on it.
Sign-off:  the last line printed on that sheet, with the brand mark
Watch for: do not claim a weekly planning feature. The app writes dinners from what you have.
           Keep the handwriting to two or three words a note.

### P3 · Since noon
Hook:      The groceries have been here since noon.
Who:       someone who shopped at lunch, got busy, and now it is dark
Place:     a kitchen counter under a window. Two paper grocery bags and a receipt curling out of
           one. A locked-off camera.
Structure: one held shot as a time-lapse. Nothing on the counter moves. A patch of sun crosses
           it, turns orange, and goes. In the dark an under-cabinet light clicks on and lands on
           the receipt.
Counts by: the light. No clock, no caption with the time after the hook.
Sound:     the room tells the time. A bright daytime room tone with a ticking that slows as the
           light goes warm, then evening, then only the fridge. The cabinet light's click is the
           loudest sound in the film, and the tune starts on it.
App:       scan the receipt and iEatz writes Bacon-Wrapped Chicken with Spinach & Tomato Salad,
           30 min, about 420 cal. It appears as a print lying on the counter in the pool of
           light. The receipt should plausibly hold chicken, bacon, spinach and tomatoes.
Sign-off:  a strip of label tape on the counter edge, in the light
Watch for: every frame of a time-lapse is different, so this is the most expensive film to
           render. If the budget is tight, make this the one that waits.
