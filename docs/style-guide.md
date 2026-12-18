# Style guide

Items marked **(agreed)** came from the owner's own requests. The rest are defaults that worked well in the first app. See `AGENTS.md` for how to change them.

## Screens

- **The first screen shows the things themselves**, and an overview of all of them at once. Tapping one opens its full detail. **(agreed)**
- **Keep each thing small and put the words in it.** A picture of the subject should carry its own label and main figure, so more fit on the first screen. Battery-Tracker uses a speedometer dial: label in the middle, latest reading in the gap, level round the edge. Show one figure, not the same thing as a number and a percentage. **(agreed)**
- **Show real differences in the picture**, such as a black or white casing, and let the owner choose rather than guessing from other fields. **(agreed)**
- **Ask only for what can be known.** If the equipment doesn't report something in a given mode, don't show a box for it. **(agreed)**
- **Offer a plain list too**: one slim row each, sortable by the obvious columns, with a small search box. It's for finding one specific thing quickly. **(agreed)**
- **Group to help a decision.** If things get used together or compared, lay them out that way, and order the groups by the main figure (highest first) so similar groups sit side by side. Keep it to one simple grouping, without bands such as "good" and "fair". **(agreed)**
- **Let things be named exactly as they're labelled in real life.** Take whole IDs one at a time. Numbered batches are an extra, not the default. **(agreed)**
- **Adding keeps the sheet open** with settings kept, ready for the next one.
- **Logging something against an item closes its sheet** and returns to the first screen, with a short confirmation. Correcting an old entry keeps it open. **(agreed)**
- **Log several at once** when the real task does several at once.
- **Start every list with an empty state** that says what to do first.
- **Show the version** in small text under the app's name on the first screen, with the last backup beside it on the same line. **(agreed)**
- **If a button has two parts that do different things, make them look like two buttons**, with the one that changes data in a colour of its own. **(agreed)**
- **Keep Back up out of the way.** It runs by itself, so it's a quiet link at the bottom of the first screen, beside **About**. The yellow banner speaks up if it needs attention. **(agreed)**
- **Give every app an About page**, one page long: what it's for, how to use it, how to read anything that isn't obvious, where the data is, how backups work, and who made it and when. Write it for someone new, or for the owner in a year's time. **(agreed)**
- **Spend little height above the main picture.** If a figure can be drawn on the chart, don't also give it a headline. **(agreed)**
- **Remember** the last view, sort order and repeated inputs.
- Leave out search, filters and compact layouts until there's enough data to need them. **(agreed)**

## Look

- **One strong ground colour** across the whole page, taken from the subject, with white text. It needs a contrast of at least 7 with white; `new_app.py` checks.
- **One accent**, yellow, for the main action, warnings, confirmations and the focus ring. Nothing else is yellow.
- **White sheets** rise from the bottom for adding, detail and backup. On a wide screen they sit in the middle.
- **Draw the subject** simply with shapes and flat colour where it carries information, such as a battery filled to its health. No stock icons, no emoji, no logos.
- **Nunito**, bundled. Titles 34, sheet titles 26, section titles 22 or 18, text 16, never below 13. Heavy weight for names and numbers.
- **Light and dark** both follow the phone. Check both.

## Colour as information

- A scale of good to bad runs **green, lime, amber, orange, red**, in steps the owner can name ("below 1800, below 1700"), not a smooth blur. **(agreed)**
- Full green means at or above the target. Solid red starts at the point where they'd act, such as replacing it. **(agreed)**
- Scale in proportion when things differ in size, so the same colour means the same condition. **(agreed)**
- Always show a key, and the number or word beside the colour. Never colour alone.

```js
/* t from 0 (act now) to 1 (as good as new), in the steps you want */
const STOPS = [[214, 24, 31], [236, 92, 18], [247, 168, 8], [176, 204, 32], [22, 160, 72]];
const tint = (t, steps = 9) => {
  t = Math.max(0, Math.min(1, Math.floor(t * steps + 1e-6) / steps)) * 4;
  const i = Math.min(3, Math.floor(t));
  return `rgb(${STOPS[i].map((v, k) => Math.round(v + (STOPS[i + 1][k] - v) * (t - i))).join(',')})`;
};
```

## Phone first

- Design at 360 wide. Nothing scrolls sideways.
- Main actions sit in a bar at the bottom, in thumb reach.
- Tap targets are at least 44 high. Inputs are 16px text, or the phone zooms in.
- Use number keypads for numbers (`inputmode`). Turn off autocorrect and capitals on IDs and search.
- Enter submits, and the cursor goes to the next thing to type.

## Behaviour

- **Say what happened.** "Test saved", "3 cells added". A button that does nothing visible is a bug. **(agreed)**
- **Show the state of anything automatic**: what file, where, and when it last worked. **(agreed)**
- **Undo instead of "Are you sure?"** for deletes.
- **Errors sit beside the thing that's wrong**, say how to fix it, and keep what was typed.
- **Warn only when there's something to do**, with the button that does it.
- **Be honest about comparisons.** If two readings were taken differently, say so next to them.
- Optional fields are labelled "optional". Everything else is needed.
- Stamp the date when saving, not when the sheet opened, unless it was changed.

## Words

- UK English. Short, plain sentences in sentence case.
- Dates as 17 Dec 2026, times as 10:40, thousands as 1,900, with units shown.
- Use the owner's word for the thing, the same one everywhere.
- Buttons say what they do: **Save test**, not Submit.
- No "Oops", no exclamation marks, no error codes unless they help a fix.
