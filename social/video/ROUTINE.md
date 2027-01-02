# The video routine: six shorts a week

Set up Dec 30 2026 at Travis's request. Two nights a week, three films a night, every film
drafted on Instagram and TikTok. Each film is built in its own fresh session.

| When (Pacific) | Where | What |
|---|---|---|
| Mon and Thu morning | Cloud session on Fable 5.2 | Stage 1: design five concept cards for three slots |
| Same day, by 9 PM | Travis | Keep or kill. No answer means the top three run |
| Mon and Thu, 10 PM | Travis's Mac | Stage 2: render three films, one new session each, then draft them in Buffer |
| Tue and Fri morning | Travis | Read the night report, listen, schedule |

Read `BLENDER-BRIEF.md` for how a film is made and `../feedback/RULES.md` for the rules. This file
is only the routine.

## Stage 1: the designer (cloud, Fable 5.2)

You are designing tonight's three films. Nobody renders anything in this stage.

1. Check out `add-food-photography` and pull. Read `../feedback/RULES.md`,
   `../concepts/approved.md`, `../concepts/rejected.md`, `BLENDER-BRIEF.md` and `COVERAGE.json`.
   If a night report exists from the last run (`NIGHT-REPORT.md`), read what it learned.
2. Write five cards to `social/concepts/video-YYYY-MM-DD.md` (today's date, Pacific), in the card
   format of `social/concepts/week-2027-01-03.md` plus these lines on every card:
   `Benefit:`, `Audience:`, `Structure:`, `Counts by:`, `Sound:`, `Sign-off:`, `Rank:` and an empty
   `Status:`. Ids are `C1` to `C5`. Rank 1 is the one you would build first.
3. Obey the coverage limits below. Say at the top of the file, in three lines, what this batch
   covers that the last eight films did not.
4. Commit and push.
5. Your last reply is the notice: Travis gets it as a Claude notification on his phone. So keep
   it able to stand alone. For each card give the hook, what happens on screen, how the answer
   appears and the main risk, in two or three short lines (Travis, Dec 31: "In the future I need
   to know more about the concepts to choose"). Then your top three, how to answer,
   and that the top three run at 10 PM if he has not answered by 9 PM. He answers by replying in
   your session ("keep C1 C3 C4", "kill C2", or a note), or by filling in `Status:` in the file.
   When he replies in your session, write his words into the file and push.
6. Stop. Do not render, do not write to Buffer, and do not use Slack: a message to his own DM
   never shows as unread, so he would not see it (his words, Dec 30).

### Coverage limits

`COVERAGE.json` is the record of every film. Read it before you write, and design against it.

- **A batch of three has three different benefits and three different audiences.** Five cards
  must make that possible whichever three run.
- **No structure repeated within the last eight films.** A structure is the shape of the film
  (a scroll down one receipt, a dolly along a shelf, a held time-lapse), not its topic.
- **F-036 (Dec 31): dishes and food pictures may be made for the film, and no app screen or app
  photo is used until the new app is recorded.** Read F-036 before the limits below.
- **It is obvious the dish was made (F-037).** Each card says how the film makes the raw ingredients
  and what they became clear on one quick view. No dish is ruled out for looking store-bought good.
- **Each component has at least 3 steps and 3 raw ingredients, spices included (F-038).** The card
  lists them by component, and says how the film makes clear that iEatz gave the recipe.
- **No recipe repeated within the last six films.** If the real recipes run out, say so at the
  top of the file. Do not invent one and do not reuse one quietly.
- **At most one "good intentions fail" story per batch.** Six of the first seven films are that
  story. The others should be a win, a surprise, a how-it-works, or a small true observation.
- **One wild card per week.** One card in the Thursday batch breaks a pattern on purpose: a
  different tone, a different place than a kitchen, a different length, or no words until the end.
- **Benefits and audiences are real.** Use only what `COVERAGE.json` lists under `benefits`, and
  only as far as the `proof` we hold lets a film show it. The audience can be anyone who cooks,
  but the claim about what the app does for them must be true.

A card whose `App:` line is hard to write is dropped, as always. A card that is a previous film
with the props swapped is dropped (F-035).

## Stage 2: the night run (Travis's Mac)

The scheduled Desktop session is a runner. It does no creative work.

1. Pull the branch. Run `node social/video/pick-cards.js` to get tonight's three cards. It takes
   the cards Travis kept. If he kept fewer than three and killed none of the rest, it fills up by
   rank. Cards he killed never run. If there is no card file for today, stop and say so.
2. Run `social/video/night-run.sh`. It starts one fresh headless session per card, one after
   another, each with a time limit. Each film session follows `BLENDER-BRIEF.md` and
   `OVERNIGHT-RUN.md` (the loop, the stop rule, two blind reviews), commits and pushes its film to
   `assets/social/animated/`, and adds its entry to `COVERAGE.json`.
3. When all three sessions have ended, for every film that finished: create a draft on Instagram
   and one on TikTok through the Buffer connector, with a caption, an Instagram first comment and
   a suggested slot, and add the rows to `social/manifest/animated-shorts.json`. Drafts only.
   Skip a film whose last review says a scrolling viewer would likely read the food as store-bought
   (F-037), and name it in the report.
   Travis schedules. If the Buffer connector is not available, say so in the report and leave the
   files: any cloud session can draft them.
4. Write `NIGHT-REPORT.md` (state first, then decisions, then what was not checked), commit and
   push. End with a short reply that says what finished and what did not. That reply is the notice.

Rules for the night: no Slack at all, never touch `main`, never schedule a post.
Every film needs the AI-generated label when it is scheduled: say so in the report.

## The Desktop scheduled task (Travis creates this once)

In the Claude Desktop app: Scheduled tasks, new task.

- **Name:** iEatz night run
- **Folder:** the local iEatz checkout
- **Only on this computer:** on
- **Schedule:** custom, `0 22 * * 1,4` (10 PM Monday and Thursday, local time)
- **Prompt:** `Pull the add-food-photography branch. Read social/video/ROUTINE.md and do Stage 2, the night run. I am asleep: do not ask me anything.`
- **Permissions:** a mode that will not stop to ask. The runner needs to run shell commands, git
  and the Buffer connector without a prompt.
- In the app's settings turn on **Keep computer awake**. Leave the lid open and the Mac plugged in.

A run the Mac sleeps through is skipped. On waking, the app runs the latest missed one, which can
mean a render starting in the daytime.

## Setup status (Dec 31 2026)

- **Stage 1 works.** Cloud scheduled task "iEatz video concepts" (`trig_01XZ2698VB9Zr4bERNHEaexw`),
  Mondays and Thursdays 8:41 AM Pacific, a new session each time, on Fable 5.2. The first run on
  Dec 31 wrote five cards in four minutes and Travis kept C2, C3 and C5 the same day. The task's
  page lists every run: https://claude.ai/code/routines/trig_01XZ2698VB9Zr4bERNHEaexw
- **Stage 2 is created.** Travis made the Desktop task "iEatz night run" on Dec 31 (local folder,
  only on this computer, `0 22 * * 1,4`). Its first run is Dec 31 at 10 PM.
- `night-run.sh` has passed a syntax check and a dry run in the cloud. It has never run on the
  Mac. It checks for `claude`, `node`, `git`, `caffeinate` and the Blender Python before any film
  starts. To test without rendering: `social/video/night-run.sh --dry-run`.

## What only a person can supply

The app's real content is the limit on variety. Every two weeks, ten minutes of screen recording
from Korian or Travis: the meal bundles list, the goals screen, twenty recipe cards with their
photos, and three or four recipe screens with macros. Put it in the Drive library. The next
designer run turns it into proof the films can use.

## Checking it is working

- After the first two weeks, read the numbers for every film that went out (reach, watch time,
  shares, saves) and decide whether six a week is worth keeping.
- If Travis schedules fewer than one in three for two weeks running, the concepts are the
  problem, not the renders: stop the night runs and fix the designer.
