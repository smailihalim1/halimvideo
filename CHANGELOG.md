# Changelog

## 0.2.0 (2026-11-30)
- Renamed reel-studio -> **halimvideo** (plugin, Python package, CLI `python -m halimvideo`, commands `/hv-*`,
  user data in `~/.halimvideo`).
- New **clients/** layer: client -> series -> style. Clients: tutorat (9 series), halim (4), dr-frih (3),
  dental-client (empty slot + checklist). CLI `clients --series`, `client-new`; command `/hv-client`.
- New template **quiz-countdown** 1.0 (Tutorat quiz reel v2) with its generators (`gen_quiz.py`, `gen_cover.py`,
  `gen_quiz_classic.py`) and the user's timer / shutter / correct sounds.
- Vendored **reanimate** (MIT, Niaz Morshed) under skills/reanimate; `tools/update_reanimate.ps1` pulls upstream.

## 0.1.0 (2026-11-26)
- First version. halimvideo library + CLI (ingest, voice presets raw/denoise/studio, Whisper timings with onset
  correction, pause cutting in sync, script chunking + word-by-word caption alignment, token-driven HyperFrames build,
  11 explainer figures, mix/master with hook trimming and hit-aligned SFX, render versions, QA, reference measurement,
  style save, asset sourcing with credits).
- Templates: atlas-plates 2.0, signal-board 1.2 (pace.chapterS renamed chapterLengthS), sky-canvas 1.0.
- Skills: router, 4 type recipes, 10 stage skills, brand-and-style; detail checklist.
- Agents: style-analyst, asset-scout, qa-reviewer. Commands: 8. Hook: source guard + low-disk warning.
- Golden test: the "ultra-processed food" reel rebuilt end to end from a fresh project.
