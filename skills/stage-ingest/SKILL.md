---
name: stage-ingest
description: halimvideo stage - bring raw takes, scripts/SRT and reference links into a project without touching the originals; probe media; download references with yt-dlp. Used by the type recipes.
---

# Ingest

- New project: `python -m halimvideo new <name> --type <t> --style <s> --brand <b> --raw <take> --script <srt-or-txt>`.
  Later files: `python -m halimvideo stage ingest --project <name> --raw <file>` / `--script <file>`.
- Originals are copied to `source/` and never modified (a hook blocks writes into source/).
- Script: SRT (with times) is best; a plain text script (one spoken line per row) also works. If the user pasted the
  script in chat, write it to `<project>/source/script.srt|.txt` first.
- Probe result is in `work/probe.json`: note resolution, fps, duration, audio. Tell the user anything that limits the
  result (720p → face as a card; variable frame rate → re-encode at 30 fps first; no audio track).
- References: `python -m halimvideo measure <url> --out <project>/source/ref` (downloads with yt-dlp, which needs
  `yt-dlp[default]` and a JS runtime). Reference files are for measurement only.
- Several takes: put all in source/; the voiceover recipe picks the best take per line.
