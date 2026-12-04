# Reel pipeline (the one stage list)

Every type recipe (`type-talking-head`, `type-voiceover`, `type-motion`, `type-clone-style`) runs these steps in this
order. A recipe only lists what it adds or changes; when a recipe says nothing about a step, do it as written here.
Change the order or a step here, never inside a recipe. Quiz-type series don't use this list: they are built by the
style's `generator/` scripts (see the router).

## Steps
1. `stage-ingest`: copy the source into the project and probe it.
2. `stage-voice` on the whole take or recording, before any cut (Demucs needs the context, and the timings use the result).
3. `stage-transcribe`: word timings.
4. **Beat sheet** (`work/shots.json`): one entry per caption chunk that starts a new shot:
   `{"line": i, "chunk": j, "kind": "face"|"card"|"full"|"cut"|"mg"|"clipfull"|"num"|"dark", ...}`.
   - line 0 chunk 0 → the hook, on screen at 0 s (the recipe says what the hook is).
   - Concepts → figures (`stage-motion-graphics`): comparisons, risks, cycles, shortages, links, percentages.
   - Rhythm from the style GUIDE (Atlas: card → same image full-frame → next card).
   - Last line → the style's ending (Atlas: dark VHS clip), then the end card only if the brand/user wants it.
5. **Checkpoint 1**: show the beat sheet + asset list (what the user supplies / what you source).
6. `stage-captions` (plan → CAPTIONS.md) → `stage-cut` (media). The pause rule comes from the style
   (Atlas maxPause 0.45 s → 0.30 s kept).
7. `stage-assets` → `stage-motion-graphics` → `stage-build` → `stage-sound`.
8. **Checkpoint 2** (captions) can happen as soon as CAPTIONS.md exists: don't wait for the assets.
9. `stage-render-qa` → **checkpoint 3** → revisions → export.

Record every user choice on the way: `python -m halimvideo choose --project <p> <key> <value> --why "..."`.
