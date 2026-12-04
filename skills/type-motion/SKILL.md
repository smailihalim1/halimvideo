---
name: type-motion
description: Recipe for a graphics-only explainer (no footage, no face) - apps, tools, workflows, numbers shown as UI cards, chips, connectors, counters and figures with a kinetic headline, usually in the Sky Canvas style at 60 fps. Used by the halimvideo router; use directly for "explain this app/tool/workflow with motion graphics".
---

# Motion-graphics explainer

Run the shared stage list in `${CLAUDE_PLUGIN_ROOT}/skills/halimvideo/references/pipeline.md`. The points below are
what changes for a graphics-only explainer.

1. Voice: the user's recording (preferred) or none (music + text). Script → only the key words go on screen
   (kinetic headline, 2-8 words): write the shortened chunks in `work/chunks.json`.
2. Beat sheet = a list of graphics, one every 1.5-2.5 s: `mg` figures (steps, counter, compare, timeline, loop, pie,
   gauge, bars), `card` for real screenshots (the product's own UI only), `num` for a big number.
3. The style's motion: Sky Canvas is one continuous canvas (pull-backs / push-ins, <= 2 hard cuts). The generated story
   uses cuts between shots; for a true one-take, wrap the story in a camera layer in the HyperFrames project
   (scale/translate a world container between shots) - see the hyperframes skill (`references/motion.md`) - and keep
   every graphic on one canvas. Record that in DECISIONS.md.
4. Sound: dense SFX from the template's `sfx/` (`thump` on each card, `pop` on chips, `swoosh` on moves) written to
   `work/sfx_events.json`; no caption ticks or camera hook sound in Sky Canvas.
5. 60 fps render (from tokens). Checkpoint 2 shows the on-screen word list instead of full captions.
