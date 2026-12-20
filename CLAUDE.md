# iEatz

Two things live in this repository and they must stay apart.

1. **The website** (ieatzhealthy.com). `main` is deployed by Cloudflare Pages straight from the
   repository root. Every file in the root of `main` is served to the public.
2. **The social content engine** (`social/`, `assets/social/`, `assets/pinterest/`, most of
   `assets/photos/`). It lives on the branch `add-food-photography`.

## Never merge the engine into `main`

Merging would publish the feedback logs, the playbook and about 1 GB of renders on the live site.
Engine work goes to `add-food-photography` (or a branch cut from it). Site work goes to `main`.
Never delete `add-food-photography`: older Buffer posts load their images from it, and the
scheduled routines check it out.

## Working on social content

Read these, in this order, and nothing else until you need it:

1. `social/CONTROL_CENTER.md` - the playbook: channels, formats, the weekly workflow, ids.
2. `social/feedback/RULES.md` - the current rules. Short on purpose.
3. `social/concepts/README.md` - the concept step. Nothing is rendered before Travis keeps a concept.
4. `social/README.md` - the renderer: every layout and its props.

History (the long rule write-ups, the old control center, the July handover) is in
`social/reference/archive/`. Open it when a rule's reason matters. Do not load it by default.

## Rules that never bend

- iEatz does not read, scan or recognise photos of food, a fridge or a counter. It imports a
  receipt, takes what you type, writes recipes with estimated calories and macros, and sends
  missing items to Instacart.
- Real app screens only. Never draw or invent one.
- Testimonials only from the approved names: Maya R., Leoactionz, SixSocks, Ashly H.
- Macros are labeled estimates. No invented statistics.
- New posts go into Buffer as drafts. Travis schedules them.
- Nothing is posted to Slack under Travis's name. Reminders go to his own DM only.
- The Buffer organisation is shared with another client. Touch iEatz channels only.

## People

Travis runs the account for the client. Korian Brady is the founder of iEatz. Write to Travis in
short plain sentences, hyphens instead of em dashes, and no "it's not X, it's Y" lines.
