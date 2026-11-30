# Sky Canvas: one-take motion-graphics explainers

**Use for** apps, tools and workflows shown as UI cards, chips, connectors and numbers. No footage, no face.
**Values** in `tokens.json` (v1.0). Look in `look.css`. Renders at **60 fps**.

## Look
White canvas with sky-blue corner gradients (centre band white) · Inter Display 600 tight (-4 %) + IBM Plex Sans Arabic ·
ink #171517 · reel blue #2491EA (as text only >= 56 px, #1178CE below) · white cards with soft shadows and a 2 px #E3E8EF border.

## Shot recipe
One continuous canvas: every new element joins the last one; pull-backs (scale 0.65-0.78) and push-ins (1.17-1.56) instead of
cuts (<= 2 hard cuts, only into a different world). New graphic every 1.5-2.5 s, nothing ever fully still (1-2 % drift).
Use `mg` figures (steps, counter, compare, timeline, loop) and `card` for screenshots; avoid `full` photos.
For true one-take camera moves, extend the generated story with a camera wrapper (see skills/type-motion).

## Captions = kinetic headline
Only the words that carry the idea (2-8), mid-screen, word by word: grey #8A8B8E + blur + scale 0.7 -> ink; key words in blue (`*word`).
Shorten script lines to their key words in work/chunks.json; the graphics tell the rest. Show the on-screen word list before the final render.

## Sound
Dense SFX from `sfx/` (thump on every card ~30-40/min, pop on chips, click runs on typing, swoosh on moves, chime on the CTA).
No caption ticks, no camera hook sound in this style. Music: ask (quiet pad ~115 BPM, -19 dB under voice).
