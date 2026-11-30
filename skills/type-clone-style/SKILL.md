---
name: type-clone-style
description: Recipe for copying a reference reel's style (Instagram/TikTok/YouTube link or file) onto the user's own content - measure the reference (cuts, motion timing, palette, fonts, caption layout, pace, sound), build a style template from it, make the video, and at the end ask whether to save the style as a reusable template. Use whenever the user says "same style as this reel", "copy this video's style", "like this reference", or sends a reference link with their own footage.
---

# Copy a reference style

## 1. Measure (in the background while you ingest the user's take)
- Download: `python -m halimvideo measure <url-or-file> --out <project>/source/ref` (yt-dlp + measurements +
  frames every 0.5 s + caption-band crops). Or start the **style-analyst** agent with the link and project path.
- LOOK at the frame sheets yourself. Read: canvas, card styles, how text sits on photos, caption fonts (by eye: say
  "closest free match", e.g. Didone italic → Bodoni Moda, clean Arabic sans → Noto Sans Arabic), colours, motion
  (measure.json `motion.median_run_s`, long runs = slow continuous moves), cut rate, ending, sound use.
- Check if an existing template is already close (`python -m halimvideo styles`): if yes, propose using it (+ changes).

## 2. Tell the user what you found and what you will copy
Technique and look only. Never copy the reference's logo, name, handle, avatar, watermark, script/wording, or graphics
files. Clips from films/TV in the reference are not downloaded; the user may supply their own.

## 3. Build a draft template
Copy the closest template to `<project>/style/` (`tokens.json`, `look.json`, `look.css`, fonts), change values to the
measured ones, write the reference link in tokens `sourceRefs`. Validate: `python -m halimvideo validate <project>/style/tokens.json`.
Set the project's style to it (`choose style_dir <path>`); build with it like any template.

## 4. Make the video with the right type recipe (talking-head / voiceover / motion)
Same three checkpoints.

## 5. After the user approves the final video - ASK
"You liked this style - shall I save it as a reusable template?" (AskUserQuestion: Save as template (name?) / Not now).
On yes: `python -m halimvideo style-save <name> --base <project>/style --source <reference url> --measure <project>/source/ref/measure.json`.
It lands in `~/.halimvideo/styles/<name>/` (next to the built-in templates, listed by `halimvideo styles`), version 1.0,
with the reference recorded. Also write its GUIDE.md (look, shot recipe, captions, sound, don'ts) from what you learned,
including every correction the user made during the project (DECISIONS.md).
