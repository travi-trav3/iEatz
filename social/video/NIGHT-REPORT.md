# Night report: Thu Dec 31 2026

**No film was made. Nothing was rendered and nothing was drafted in Buffer.**
C2, C3 and C5 are still kept and still unbuilt.

## Why

1. **The Mac was asleep with the lid closed, on battery (57% at 10 PM).** The power log shows it
   waking for 5 to 13 seconds at a time from 10 PM. C2 was started at 10:17 PM and its session
   died when the computer slept. It had chosen its two dishes (eggs poached in tomato sauce,
   crispy potatoes with jammy eggs) but left no files in the repo. C3 and C5 were not started.
2. **The `claude` command on the Mac is signed out in practice.** It says it is logged in, but
   every request returns "401 OAuth access token is invalid". So `night-run.sh` cannot start a
   film even with the Mac awake. C2 was started as an agent inside the scheduled session instead.

## Fixed

- `night-run.sh` crashed on the Mac before the first film ("FILE_ARGS[@]: unbound variable",
  bash 3.2). Fixed and pushed. The dry run now passes and picks C2, C3, C5.

## Before the next run (Mon Jan 4, 10 PM)

- Lid open, charger in, and "Keep computer awake" on in the app's settings.
- In a terminal, in `~/ieatz-photo-import`, run `claude` once. Sign in again with `/login`, and
  decide on the trust question: until the folder is trusted, the 20 allowed commands in
  `.claude/settings.json` are ignored.
- The scheduled task starts in `~/Desktop/iEatz`, which is not this repo. The checkout with the
  Blender films is `~/ieatz-photo-import`. Point the task's folder there.

## Decision for Travis

`pick-cards.js` only reads the card file dated today, so Monday's run will not pick these cards up
by itself. To build them, run this from the repo with the Mac open and plugged in:

    social/video/night-run.sh --file social/concepts/video-2026-12-31.md

It can take up to eight and a half hours.

## Not checked

- Whether a film session started by `night-run.sh` can render and push: sign-in failed first.
- The Buffer connector: there was nothing to draft.
- Any film that comes from these cards will need the AI-generated label when it is scheduled.
