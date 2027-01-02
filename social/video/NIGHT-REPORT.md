# Night report: cards of Thu Dec 31 2026, built Fri Jan 1 2027

**All three films are finished, pushed and in Buffer as drafts on Instagram and TikTok. Nothing is
scheduled.** The Dec 31 run itself made nothing, because the Mac was asleep with the lid closed.
Travis said "Build them now" on Jan 1.

| Film | File in `assets/social/animated/` | Length | Suggested slot (PT) | Instagram draft | TikTok draft |
|---|---|---|---|---|---|
| C5, the gym bag | `3d-gym-bag.mp4` | 12.6 s | Mon Jan 18, 12:00 | `6b38bc3257624d7ef739c470` | `6b38bc34392b2fb2d32cf6af` |
| C2, the egg carton | `3d-egg-carton.mp4` | 13.3 s | Tue Jan 26, 12:00 | `6b38bc3785d68a419cae7698` | `6b38bc3a5491fab3509e0bcc` |
| C3, the couch | `3d-couch.mp4` | 15.7 s (v2) | Thu Jan 28, 12:00 | `6b38bc3d5871fb99d5e3f27d` | `6b38bc3f5871fb99d5e3f28d` |

What each film shows, what was fixed and how it was rendered: `night/2026-12-31-C2.md`, `-C3.md`, `-C5.md`.

**Update, Jan 2, after Travis watched them:** "solid videos, sound works well for all 3." The couch film was
then revised at his request and is now version 2 (15.7 s, same file name, both drafts updated). Notes on the
couch film further down describe version 1. Version 2 still needs his look and listen.

## Before you schedule

- **Listen to each film.** The sound has only been measured, never heard.
- **Keep the AI-generated label on.** It is set on all six drafts. Check it is still on when you schedule.
- **TikTok:** the captions say "link in the comments". Post and pin https://onelink.to/2xynd2 by hand.
- **Gym bag cover:** both drafts are set to the frame at 3.5 seconds, where the cereal is in shot.

## Decisions for Travis

- **Are these good enough to post?** All nine blind reviews said FIX. Most points were fixed. These were left:
  - **Couch (the weakest opening):** it starts on a dim couch with no food until about 7.5 seconds. The phone looks blank, because you ruled out app screens.
  - **Gym bag:** cereal is not in the first frame. "It adjusts your meals" is your line, but the film shows only one dinner.
  - **Egg carton:** food first appears at about 6 seconds, and the potatoes and tomato sauce still look a little computer-made.
- **The slots.** The gym bag is earliest because it suits January. The other two come after the Jan 20 draft.

## Before the next run (Mon Jan 4, 10 PM)

- Lid open, charger in, and "Keep computer awake" on in the app's settings.
- **Sign in again.** In a terminal, in `~/ieatz-photo-import`, run `claude`, then `/login`. Until then
  `night-run.sh` cannot start a film: every request returned "401 OAuth access token is invalid", last
  tested Jan 1 at 6:54 PM. These three were built by agents inside the app session instead.
- Decide on the trust question `claude` asks there. Until the folder is trusted, the 20 allowed commands
  in `.claude/settings.json` are ignored.
- Point the scheduled task's folder at `~/ieatz-photo-import`. It starts in `~/Desktop/iEatz`, which is not this repo.
- Already fixed: `night-run.sh` crashed on the Mac before the first film.

## Not checked

- The sound by ear, and the films in motion. Only stills, contact sheets and loudness were checked.
- The last fixes on each film were made after its last blind review.
- The dishes. All four are made up for the films, nobody has cooked them, and the minutes are guesses.
- The gym bag's "about 40 g protein a serving" is labelled an estimate. 17 of the 123 g behind it are from memory.
- "Free on iOS and Android" was carried over from earlier films, not checked in the stores.
- Whether a film session started by `night-run.sh` can render and push.
