---
name: type-talking-head
description: Recipe for a reel built from a person talking to camera (selfie, car, studio) - pause trimming in sync, voice cleanup, word-by-word captions from their script, B-roll cards and full-frame images, explainer figures, their face used where they want it. Used by the halimvideo router; use directly when the user sends a talking-head take to turn into a reel.
---

# Talking-head reel

Inputs: the take (video), the script or SRT (ask for it: captions use the user's words), the style, the brand.

Run the shared stage list in `${CLAUDE_PLUGIN_ROOT}/skills/halimvideo/references/pipeline.md`. What a talking-head
reel adds, by step:

## Additions
- **Ingest**: note the resolution. A 720p selfie looks soft full-screen → use it as a **card**.
- **Before the voice: ask where the face appears** (brand.faces default; past choice for this brand: hook + end only,
  as a card). Options: whole video full-frame / hook + end only / never (voice only).
- **Voice**: default denoise. If the user wants the raw voice on a noisy take, ALSO make `work/voice_timing.wav` with
  the denoise preset (timing only).
- **Beat sheet**: the hook (line 0 chunk 0) is `face` if the face is in the hook, otherwise the strongest image.
- **Cut**: the same segment list cuts the voice and the face video (lip sync).

## Details
- Face card crop: centre on the face, cut the car roof/ceiling (`choose face_vf "fps=30,crop=720:900:0:230,scale=580:-2"`).
- Hook: first caption word + face/image visible at frame 0; hook sound (if brand) trimmed and at 0 s.
- Never more than one face clip in a row; B-roll changes every 0.5-0.8 s median.
