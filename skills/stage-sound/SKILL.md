---
name: stage-sound
description: halimvideo stage - mix the cut voice with caption ticks, a short hook sound at 0 s, a few key-beat SFX aligned by their hit point, optional music, and master to -14 LUFS / -1 dBTP. Use for "add sound effects", "remove the sfx", "music", "the hook sound is too long", loudness problems.
---

# Sound

`python -m halimvideo stage sound --project <p>` → `video/assets/audio/mix.wav` (two-pass loudnorm, 0.4 s fade-out).

## Layers
- **Voice**: `work/voice_cut.wav`.
- **Caption ticks**: one per caption group if the brand/user wants them (`choose ticks false` to drop).
- **Hook sound**: the brand's file trimmed automatically to its loudest hit (0.7 s before it, 0.15 s after) and placed at 0 s.
  Check any new hook file with `python -m halimvideo hit <file>` (onset / peak / duration).
- **Key-beat SFX** (`work/sfx_events.json`): `[{"file": "video/assets/sfx/x.wav", "at": 12.3, "hit": 0.55, "gain_db": -10, "max_s": 2}]`.
  `hit` = where the transient is inside the file (`halimvideo hit`), so it lands exactly on `at`. Only a few beats
  (titles, figures, the ending); ask first - some users don't want them. Sky Canvas is the exception (dense UI sounds).
- **Music**: ask every time. `choose music <path>`; style decides the level (Atlas -28 dB, Signal Board -16, Sky -19 under voice).

## Sources
Brand `sfx/`, the template's `sfx/`, Mixkit (free licence; preview URL
`https://assets.mixkit.co/active_storage/sfx/<id>/<id>-preview.mp3`), or synthesised. Log third-party sounds in credits.

## Loudness
The mix is mastered to the style target, but AAC in the render shifts it ~0.3-0.7 dB: after rendering,
`stage qa` measures the file; if off, `stage loudness-fix` then re-render.
