# Overnight report, Dec 30 2026

All three films are finished, with sound, and pushed. Nothing was scheduled or posted.
**Nobody has heard the sound.** I checked levels and timing on a spectrogram only. Listen before you schedule.

| Film | File | Length |
|---|---|---|
| P1 Sauce shelf | `assets/social/animated/3d-sauce-shelf.mp4` | 13.0 s |
| P2 Plan on the fridge | `assets/social/animated/3d-fridge-plan.mp4` | 13.5 s |
| P3 Since noon | `assets/social/animated/3d-since-noon.mp4` | 13.8 s |

My pick to post first is P3. The clock and the changing light explain it in a second with no sound.

**Each film needs the AI-generated label when you schedule it.**

## Not checked

- The sound, by ear.
- The films in motion. I looked at stills, contact sheets and frame-by-frame brightness. Watch each one once on a phone.
- The dolly in P1 and the falling notes in P2 are where a motion problem would show first.
- "Free on iOS and Android" is carried over from the brief. I did not check the stores.
- The last changes to each film came after its last blind review. I checked those frames myself.

## Decisions you might have made differently

**P1**
- Pickles and jam became smoky BBQ and chili crisp. The hook says nine sauces and those two are not sauces.
- The jars stand on a fridge shelf with a rail, not in the door. The spinach is in a clear box, not a bag.
- Added a counter that names each jar, and the line "Type what's past the jars into iEatz."

**P2**
- The seven notes: pizza?, cereal, leftovers, toast, too tired, eggs again, and a takeout menu.
- The seven planned dinners can all be cooked from the receipt beside them. A reviewer noticed when they could not.
- Added "You still have the receipt. Scan it."
- A reviewer said seven notes by Wednesday is too many. I kept seven, one for each dinner.

**P3**
- Copy rewritten after Travis reviewed it. The "cold stuff" line made the story less clear, so it is gone. It now reads: "You bought groceries at noon." / "You still don't know what's for dinner." / "Scan the receipt. iEatz writes the recipe." The picture did not change.
- Added a running clock, noon to 7:45 pm.
- The dinner print stands against a bag instead of lying flat, so it can be read. The dish name and numbers are set as type.
- The window is out of frame. You see only its light. The label tape appears once the lamp is on.
- Reviewers doubted 30 minutes for bacon-wrapped chicken. It is what the app's card says, so it stays. Expect a comment.

**The run**
- The reviewer was a general agent told to follow `creative-reviewer.md`. That agent type was not available here.
- The scene-video skill waits for your yes before a full render. `OVERNIGHT-RUN.md` said not to stop, so I followed that.
- You now have two Blender kits: yours in the Desktop `kit/` folder and `blender/bkit.py` here. I did not touch yours. Merge them into yours and put it on the branch. Mine adds 24 fps, motion blur, printed paper and resumable renders.

## Reviews

Two blind rounds per film. No film had an error of fact, legibility or product truth in its last round.
Faults found and fixed, by the reviewers or by me:

- P1: a tomato cut through the rail.
- P2: "ITEMS 9" on a receipt that adds up to 14, one note poking through another, papers crossing as they fell, the headline sliding over the plan.
- P3: tiles sunk into the wall, a score mark on the bread that looked like a shard.

## Render times

M4 MacBook Air, Cycles on the GPU, 64 samples, 24 fps. Median per frame in the final render.

| Film | Rendered at | Per frame | Frames rendered |
|---|---|---|---|
| P1 | 1080x1920 | 23 to 25 s, 10 s for the door | 169 |
| P2 | 1440x2560 | 17 to 20 s | 93 |
| P3 | 1080x1920 | 13 to 14 s | 160 |

Frames where nothing moves are held, with grain added in the edit. No upscaling. Every film was rendered in full twice, because of the faults above. P2's falling papers were rendered a third time.

All three files: 1080x1920, 24 fps, -14.1 LUFS, true peak at or under -1.9 dBFS measured on the MP4.

Old frames are still in `social/video/out/` on the Mac. Git ignores them. Delete the folder when you no longer need re-edits.
