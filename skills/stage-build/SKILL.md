---
name: stage-build
description: halimvideo stage - generate the HyperFrames project (story, captions, optional end card, audio track) from the timed plan, the style template's look and the brand pack; then check it and snapshot key moments. Used by the type recipes; use directly to rebuild after a change.
---

# Build

`python -m halimvideo stage build --project <p>` → `video/index.html`, `video/compositions/story.html`,
`captions.html`, `endcard.html` (only if the brand/user wants an end card), fonts copied from the style.

## Shot kinds (work/shots.json)
| kind | fields | look |
|---|---|---|
| `face` | (src filled by `stage media`) | the talking-head clip as a card |
| `card` | img, type photo/portrait/illustration | picture card on the canvas; slow zoom inside |
| `full` | img, title?, ghost? | full-frame, defocus → sharp + slow settle; title on top; dark band if light |
| `cut` | img (`*-cut.png`) | cut-out with ghost silhouette, slow rise |
| `split` | a, b | two cards side by side |
| `clipfull` / `clipcard` | src (assets/clips) | footage full-frame / as a card |
| `num` | text | big chapter numeral |
| `mg` | mg, params | figure card (stage-motion-graphics) |
| `dark` | src | ending clip on the dark background (styles that have a dark ending) |

## After building
1. `npx hyperframes check --json` in `video/`: fix every error; weigh warnings (dense tracks and nested media starts are expected).
2. Snapshots of every figure at its fully drawn moment and of 6-10 key beats:
   `npx hyperframes snapshot --at "t1,t2,..." --no-end -o <project>/work/snap` → LOOK at the contact sheets.
3. Check: frame 0 not empty, captions readable on every background, nothing outside the safe area, figure labels fit.
Never hand-edit generated compositions for content changes: edit shots.json / chunks.json / the style, then rebuild.
Hand edits for one-off effects go in a separate composition so a rebuild doesn't erase them.
