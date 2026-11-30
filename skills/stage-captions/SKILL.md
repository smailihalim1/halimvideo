---
name: stage-captions
description: halimvideo stage - turn the user's script into caption chunks (1-3 words, Arabic line first, Latin line second), align them to the corrected word timings word by word, colour them by background, and produce CAPTIONS.md for the user to approve (checkpoint 2). Use for any caption request.
---

# Captions

`python -m halimvideo stage plan --project <p>` → `work/plan.json` (segments, caption groups with per-word times, shots
with times) + `CAPTIONS.md` (the approval list).

## Chunking (automatic, then fix by hand)
- From the script: runs of Arabic vs Latin words; chunks of <= 3 words, broken at punctuation; a short Arabic piece
  followed by a short Latin run becomes one bilingual chunk (Arabic line on top, Latin under, both spoken in that order).
- Fix any line in `work/chunks.json`: `{"<line index>": [["ar text", "latin text"], ...]}` then re-run plan.
- Keyword: prefix one word with `*` (style decides the look: mint marker, blue box, blue word).
- Spelling fixes from the brand (e.g. هاكو → هاكا) are applied to the script before chunking.

## Timing
- Each chunk opens on its first word's corrected start; each word appears on its own time (word-by-word build).
- First chunk at 0.000 s (thumbnail). Every word lands >= 0.1 s before its chunk ends; chunks >= 0.3 s apart.

## Look (from the style)
- Position by what's behind: on the paper/canvas → the style's block (above the card / bottom block / mid headline);
  on photos & video → white (light images get a dark band automatically). Never boxes/outlines unless the style says.
- Arabic: right-to-left, Latin terms keep left-to-right order.

## Checkpoint 2
Send CAPTIONS.md content (numbered, time + text). Apply corrections to the script / chunks.json, never to plan.json.
