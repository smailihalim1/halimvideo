---
name: stage-assets
description: halimvideo stage - list the pictures/clips each beat needs, ask what the user has, source the rest from Pexels and Wikimedia Commons with licences logged, prepare them (resize, cut-outs with ghosts, vertical crops, VHS ending look) and show a contact sheet. Use for "what footage do you need", "find pictures", B-roll, stock images.
---

# Assets

## 1. The list (checkpoint 1)
Per beat: time, script line, what the picture shows, format (card photo / full-frame / cut-out / clip 2-4 s).
Ask what the user can supply; offer to source the rest. Prefer old engravings/paintings (public domain) for history and
science, real product UIs for tools, stock photos for everyday scenes.

## 2. Sourcing
- Delegate big lists to the **asset-scout** agent (it searches, picks unbranded options, downloads, logs licences,
  makes a contact sheet). For a few files do it here:
- Pexels photos: with an API key `python -m halimvideo assets pexels-search --project <p> --query "..."`; without one,
  search pexels.com in the browser (server-rendered search pages; read `article a[href*="/photo/"]` ids + alt texts),
  then `python -m halimvideo assets pexels --project <p> --query <id> --name 03_chips`.
- Pexels videos: open the video page, take the `videos.pexels.com/video-files/...hd_1920_1080...mp4` URL.
- Wikimedia: `assets wikimedia-search --query "..."`, then `assets wikimedia --query "File:..." --name 08_artery
  --licence "CC BY 4.0" --credit "Wellcome Collection"`. One API call every ~4 s (rate limit).
- Name files `<beat>_<what>` (e.g. `07_unwell.jpg`) so beats and files match.
- Reject: visible brand logos/trademarks, watermarks, AI-looking fakes for real people, TV/film clips (user supplies them).

## 3. Preparation
- `assets prepare` → resized copies in video/assets/img; `assets cutout --name <file>` → `*-cut.png` + `*-ghost.png`.
  LOOK at every cut-out (bowls, plates and hair cut badly) and fall back to a card when it fails.
- Clips: `halimvideo.assets.clip_vertical` (centre 9:16 crop, 30 fps, no audio, 5-8 s); ending look: `halimvideo.assets.vhs`.
- `assets sheet` → `work/assets_sheet.jpg`; look at it and send it with the list of what came from where.
- `assets credits` → CREDITS.txt (copied next to the export). Tell the user which credit lines go in the post caption.
