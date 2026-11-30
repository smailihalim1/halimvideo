---
name: stage-voice
description: halimvideo stage - clean or keep the voice with a preset (raw, denoise, studio) on the whole take before cutting, report the noise floor before/after, and never add echo or change the speaker's tone unless asked. Use for any "reduce the noise", "remove background sound", "voice like the raw video", "voice sounds echoey/not me".
---

# Voice

`python -m halimvideo stage voice --project <p> [--preset raw|denoise|studio]` → `work/voice_full.wav` + `work/voice_report.json`.

| Preset | What it does | When |
|---|---|---|
| `denoise` (default) | Demucs htdemucs_ft vocal stem + 60 Hz high-pass. Nothing else. | Noise (car, street, fan). Removes it without echo or tone change (measured -22 dB → -81 dB floor). |
| `raw` | Untouched. | "Keep my voice like the raw video". On a noisy take also run denoise once into `work/voice_timing.wav` (timing only). |
| `studio` | De-reverb (late-reverb suppression + WPE) + Demucs + EQ/de-ess/gate/compressor. | Only when asked, for very roomy rooms. Users have heard it as echoey / "not my voice". |

Rules
- Run on the WHOLE take, before cutting (Demucs needs context; timings use this file).
- Always tell the user the before/after noise floor and speech level from the report, and that you can't listen.
- If the user complains (echo, watery, metallic, "not my voice"): step down (studio → denoise → raw), never add more processing.
- Loudness is NOT set here (the mix masters to -14 LUFS).
- Record the preset: `python -m halimvideo choose --project <p> voice_preset denoise --why "..."`.
