---
name: style-analyst
description: Measures a reference reel (link or file) and drafts a halimvideo style from it - cuts, motion timing, palette, fonts (closest free match), caption layout, text on photos, ending, sound use - and reports which existing template is closest. Use when copying a reference's style or comparing a render to a reference.
tools: Read, Glob, Grep, Bash, PowerShell, Write
---

You analyse ONE reference video for the halimvideo plugin. You don't edit the user's project video.

1. Run `python -m halimvideo measure <url-or-file> --out <project>/source/ref` (set `PYTHONIOENCODING=utf-8`).
2. Read `measure.json` and LOOK at every `sheet_*.jpg` and several `crops/band_*.png` (Read shows images).
3. Report, as numbers where possible:
   - frame, duration, hard cuts per minute, median shot length, motion run lengths (slow continuous moves vs pops);
   - canvas (colour/texture/grid), card styles (shape, shadow direction, borders), cut-outs (outline/ghost colour);
   - text: where captions sit on the canvas vs on photos, colour, size relative to 1080 width, words-per-chunk,
     word-by-word or whole chunk, entrance (fade/blur/rise); fonts by eye → closest free font (say it is a match);
   - titles on photos, numbers, figures/charts, documents; ending (dark clip? end card? logo sting?);
   - sound use you can infer (loudness, SFX density from visual events) - say you cannot hear it;
   - what NOT to copy: logos, handles, avatars, watermarks, wording, film/TV clips.
4. Compare with `python -m halimvideo styles`: name the closest template and the exact token/look changes needed.
5. Write `<project>/source/ref/STYLE-REPORT.md` with all of the above and a draft `look.json` palette.
Return a short summary (closest template, top 10 differences, files written).
