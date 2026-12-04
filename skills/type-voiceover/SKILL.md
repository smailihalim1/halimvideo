---
name: type-voiceover
description: Recipe for a voiceover reel with no face on screen - voice over photos, engravings, documents, stock clips, screenshots and explainer figures (history / science episodes, tool tutorials). Used by the halimvideo router; use directly when the user sends a voice recording (or a script to voice) and wants it illustrated.
---

# Voiceover reel

Run the shared stage list in `${CLAUDE_PLUGIN_ROOT}/skills/halimvideo/references/pipeline.md`, with no face shots.
Differences:

1. Source = an audio file (or the audio of a video). If there is only a script, ask whether they will record it;
   generated voices only on request (media-use / HeyGen) and say so in DECISIONS.md.
2. Several takes per line: pick the best take per script line (lowest noise, no stumble), then cut.
   Record which take was used per line in DECISIONS.md.
3. The hook is the strongest image or a figure + the first caption word, at 0 s.
4. Visual density: one visual idea per chunk; reuse an image as card → full-frame (Atlas) rather than adding new ones.
5. Tutorials (Signal Board): screenshots as cards, chapter structure (3-6 chapters), the key line on the light canvas
   with an animated icon, keyword markers (`*word`) in the script.
6. Checkpoints and QA exactly as the router describes.
