---
name: type-talking-head
description: Recipe for a reel built from a person talking to camera (selfie, car, studio) - pause trimming in sync, voice cleanup, word-by-word captions from their script, B-roll cards and full-frame images, explainer figures, their face used where they want it. Used by the halimvideo router; use directly when the user sends a talking-head take to turn into a reel.
---

# Talking-head reel

Inputs: the take (video), the script or SRT (ask for it: captions use the user's words), the style, the brand.

## Steps
1. `stage-ingest` (copy the take, probe it). Note resolution: a 720p selfie looks soft full-screen → use it as a **card**.
2. **Ask where the face appears** (brand.faces default; past choice for this brand: hook + end only, as a card).
   Options: whole video full-frame / hook + end only / never (voice only).
3. `stage-voice` on the whole take (default denoise). If the user wants the raw voice on a noisy take, ALSO make
   `work/voice_timing.wav` with the denoise preset (timing only).
4. `stage-transcribe` (timings).
5. **Beat sheet** (`work/shots.json`): one entry per caption chunk that starts a new shot:
   `{"line": i, "chunk": j, "kind": "face"|"card"|"full"|"cut"|"mg"|"clipfull"|"num"|"dark", ...}`.
   - line 0 chunk 0 → the hook: `face` (if the face is in the hook) or the strongest image, on screen at 0 s.
   - Concepts → figures (`stage-motion-graphics`): comparisons, risks, cycles, shortages, links, percentages.
   - Rhythm from the style GUIDE (Atlas: card → same image full-frame → next card).
   - Last line → the style's ending (Atlas: dark VHS clip) then end card only if the brand/user wants it.
6. **Checkpoint 1**: show the beat sheet + asset list (what they supply / what you source).
7. `stage-captions` (plan → CAPTIONS.md) → `stage-cut` (media: cut voice + face clips with the same segments).
8. `stage-assets`, `stage-build`, `stage-sound`.
9. **Checkpoint 2** (captions) can happen as soon as CAPTIONS.md exists - don't wait for assets.
10. `stage-render-qa` → **checkpoint 3** → revisions → export.

## Details
- Pause rule from the style (Atlas maxPause 0.45 s → 0.30 s kept). The same segment list cuts audio and face video.
- Face card crop: centre on the face, cut the car roof/ceiling (`choose face_vf "fps=30,crop=720:900:0:230,scale=580:-2"`).
- Hook: first caption word + face/image visible at frame 0; hook sound (if brand) trimmed and at 0 s.
- Never more than one face clip in a row; B-roll changes every 0.5-0.8 s median.
