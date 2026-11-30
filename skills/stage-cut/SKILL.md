---
name: stage-cut
description: halimvideo stage - trim long pauses with one segment list applied to the voice AND the face video (lip sync), and cut the face clips each face shot uses. Used by the type recipes after the plan.
---

# Cut

- Segments are computed in `stage plan` (pauses longer than the style's `pace.maxPauseS`, default 0.45 s, collapse to
  0.30 s; 0.05 s lead-in; words are never cut). `work/plan.json` → `segs`, `cut_len`.
- `python -m halimvideo stage media --project <p>` → `work/voice_cut.wav` (20 ms fades at joins) and, for every `face`
  shot, `video/assets/clips/face_<n>.mp4` cut with the same segments from the take.
- Face crop: `choices.face_vf` (ffmpeg filter after the concat), e.g. `fps=30,crop=720:900:0:230,scale=580:-2`
  for a 720x1280 selfie: crop the ceiling, keep the face in the upper third. Look at one frame before building.
- If the cut feels rushed (users rarely say so, but check 165-190 wpm), raise maxPause for this project:
  `choose max_pause 0.6` and re-plan.
- Report the new length (raw → cut) to the user at checkpoint 1.
