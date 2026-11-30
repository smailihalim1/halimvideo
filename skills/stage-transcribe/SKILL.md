---
name: stage-transcribe
description: halimvideo stage - word timings with faster-whisper large-v3 (transcribe, never translate) for caption timing and pause cutting; the caption TEXT always comes from the user's script. Used by the type recipes.
---

# Transcribe (timings)

`python -m halimvideo stage transcribe --project <p> [--language ar|fr|en] [--prompt "terms, names"]` → `work/words.json`.
Run in the background (large-v3 int8 on CPU ≈ 6 min per 2 min of audio).

- Language from the brand (Darija → `ar`). Never `task=translate`.
- Prompt: the French/English terms and names in the script (helps the timing of those words).
- large-v3 writes Darija as standard Arabic and mangles French in Arabic letters: that's fine, only the times are used.
- Whisper's word START swallows the silence before the word. `stage plan` corrects every start on the clean voice
  (first sound after the last >= 150 ms silence). Don't hand-time words.
- If Whisper misses a whole line (music, mumble): split the take, run again on that part, or time it by hand in
  `work/words.json` and note it in DECISIONS.md.
- Environment: ctranslate2 4.6.0 (4.8.x crashes on load on some CPUs), soundfile for audio (av 19 decoder breaks),
  UTF-8 console.
