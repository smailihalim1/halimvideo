# Tutorat 3D lesson: step-by-step medical explainers in 3D clay

**Use for** Tutorat Santé Algérie lessons (first aid, clinical-years topics) narrated by the user's own voice in Darija
with French medical terms. **Values** in `tokens.json` (v1.0). CSS in `look.css`. 1080×1920, **30 fps**.
Built from the CPR lesson (Exports/tutorat_rcp_lesson_3d.mp4, 61 s, 2026-11-30). `example_strip.jpg` shows every beat.

## Look (user picked look A of 3: clay, comic, isometric)
Light grey #F4F4F5 + faint teal dot grid (never dark) · Inter 900 titles in French, sentence case, 2 lines max ·
teal #087F78, red #DC2626 for danger · **one 3D clay object per beat** (soft physical material, clearcoat, warm key +
mint rim light, soft contact shadow) · **flat vector assets** around it (pills, icons in white cards, rings, arcs, ECG,
counters) placed on the grid, never floating randomly.

## Layout grid (every beat; the user asked for "professional, clean positioning")
- y 196: step chip (`ÉTAPE 0n / 0N`, red `ALERTE` for danger beats) + 5-segment progress bar on the right
- y 272: French title (92 px)
- y 560–1100: hero zone: the 3D object centred (or in one column when a flat diagram/counter takes the other)
- y 1030–1150: label pills row (two rows when two pills don't fit 840 px side by side)
- y 1172: caption; x 96–936 for every word; nothing readable below 1330
- Flat markers that point at a 3D part (taps on shoulders...) are **projected from the 3D point each frame**, never guessed.

## Captions (user rules)
- Text = the user's SRT, never Whisper's (large-v3 writes Darija as standard Arabic; use it only for timings).
- **French and Darija never share the screen**: each run is its own chunk; chunks of 3–4 words max.
- Word-by-word slide up + blur at the spoken time; key terms teal, danger terms red; IBM Plex Sans Arabic Bold for Darija.

## Sound
User's voice only (light cleanup) + SFX: click on step chips, pop on objects/badges, heartbeat synced to the 3D heart,
flatline when it stops, phone ring on « 14 », soft thump per compression, chime at the end. No music, no whoosh.
Credit CC BY sounds in the post (heartbeat: urupin). Master −14 LUFS, ≤ −1 dBTP.

## Edit
Cut long silences; when the user re-says a line, keep the corrected take and cut the first one. Cut at the word's real end
(check the loudness envelope, not Whisper's word end: it clipped «يوصل»), 30 ms fades, and bridge with ~0.15 s of the
user's own room tone, never digital silence.

## Make a new one
1. `npx hyperframes init <project>/app`; copy `fonts/` to app/assets/fonts and `sfx/` to app/assets/sfx (or run prep_sfx.py).
2. Voice: cut + clean with ffmpeg; `generator/transcribe.py` for word timings (faster-whisper large-v3, no VAD).
3. Copy `generator/gen_lesson.py` into the project's work/; edit `SRT` (the user's script), the cut points, `BEATS`
   (chip, French title), `OBJ` (3D object windows), the 3D builders, `flat_assets()` and the SFX schedule.
4. `python gen_lesson.py <project>/app` → snapshot every beat, fix overlaps → render `-q delivery` → master loudness → Exports + CREDITS.
5. Before building: show the user the beat plan (PLAN.md) and wait for approval; show look options when the 3D look is new.
