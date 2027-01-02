# The concept step

The old flow built finished posts first and asked Travis afterwards. About one in eight was
worth scheduling, and each miss cost a full render, review and Buffer draft. The miss was almost
always the idea, never the pixels. So the idea is now approved before anything is built.

## How it works

1. Each week, write about 15 concept cards into `week-YYYY-MM-DD.md` in this folder. The week
   needs about 8 posts, so roughly half get killed. That is the point.
2. Travis marks each card **keep**, **kill** or **fix** with a few words. In session or as a
   comment on the plan page.
3. Only kept cards get built. A fixed card is rewritten and shown again as a card, not as a post.
4. Kills go into `rejected.md` with his words. Anything he later schedules goes into
   `approved.md`.

Before writing cards, read `approved.md` and `rejected.md`. They are the taste file. A card
that repeats a rejected pattern is not written.

## The card

Six lines. No image, no caption draft.

```
### W2-3 · carousel · Instagram
Hook:   Your resolutions, translated.
Who:    someone who said "eat better" on Jan 1 and has no plan by Jan 4
App:    add what you have, get a week of dinners with protein counted
Format: 5-slide carousel, each slide one resolution and what it means on a Tuesday
Needs:  two own photos (name the files), one real recipe screen
Why it could miss: reads as a list of jokes with the app bolted on at slide 5
```

- **Hook** is the exact headline, already a full sentence, already said out loud once.
- **App** must be something iEatz really does (rules, Truth). If this line is hard to write,
  drop the card.
- **Needs** names real files or says what has to be shot. A card that needs footage nobody has
  is marked "needs shoot" and does not count toward the week.
- **Why it could miss** is written honestly. If the answer is "it is the same idea as last
  week", drop the card.

## What makes a card worth writing

- The person in it has a real problem at a real moment (6 pm, Sunday night, after the shop).
- They could not have solved it without the app (F-025).
- It is clear the dish was made: the raw ingredients and what they became. A reasonable viewer in
  scroll mode should not be likely to read it as store-bought (F-037).
- Every component of a made-for-the-film recipe has at least 3 steps and 3 raw ingredients, spices
  included (F-038). The card lists them, component by component.
- The joke, if there is one, is about them, not about the product.
- It is not a repeat of something in `approved.md` from the last four weeks (F-024).

## After the build

The `creative-reviewer` agent looks at the rendered image with no caption and no brief, and
writes what it reads in two seconds. If that sentence is not the card's hook, the post goes back.
The builder never writes that sentence.
