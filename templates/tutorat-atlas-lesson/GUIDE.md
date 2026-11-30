# Tutorat Atlas lesson: medical lessons as an illustrated atlas

**Use for** Tutorat Santé Algérie lessons (first aid, clinical topics, medical history) narrated by the user's own voice in
Darija with French terms, when the user wants the "documentary / atlas" feel instead of 3D clay (`tutorat-3d-lesson`).
**Values** in `tokens.json` (v1.0). CSS in `look.css`. 1080×1920, **30 fps**. Built from the CPR lesson
(Exports/tutorat_rcp_atlas.mp4, 56 s, 2026-12-01). `example_strip.jpg` shows the shot types.
Look = Atlas Plates v2.0 values with the rhythm of a reference reel the user picked (technique only) and **Tutorat teal**
`#087F78` / mint `#5EEAD4` instead of the brand blue.

## Look
Grey graph paper `#EDEDED` (46 px grid, vignette, grain 10 %) · archive plates, engravings, watercolours and a few modern
stock clips · cards with the down-left shadow · Bodoni Moda italic for French, Noto Sans Arabic for Darija · hard cuts.

## Shot recipe (about 23 cuts a minute, median shot 2 s)
| kind | what | motion |
|---|---|---|
| card | plate on the paper, caption above it in ink | arrive 0.55 s (fade + blur 10 + 28 px rise), drift 1.00→1.06 |
| full | same image full frame, a big word (Arabic 190 px, French uppercase Bodoni 150, number 380 mint), dark veil when a caption sits under it | settle 1.16→1.00 from blur 14 |
| clip | modern stock clip, white caption on a scrim band | — |
| fig | white rounded card "FIG. n. *subtitle*" with a diagram plate | page-turn SFX, slow zoom 1.05 |
| paper | empty paper, caption alone (short questions: « كيفاش دير؟ ») | — |
| num | huge teal Bodoni number (« 14 ») | arrive 0.55 s |
| vhs | one dark VHS beat on the key instruction (RGB split, scanlines, noise baked with ffmpeg) | glitch SFX |
| end | teal tile « Tutorat / Santé Algérie » + URL, 2.5 s | tape-stop SFX |
The usual chain is card → full frame of the same image with the big word → next card. The first card has no entrance, so
frame 0 is never blank.

## Captions (user rules)
- Text = the user's SRT, never Whisper's (large-v3 writes Darija as standard Arabic; timings only).
- Arabic line and French Bodoni italic line build word by word (blur 6→0, 0.16 s) on the spoken time; digits go with the
  French side when a neighbour is French; one keyword per line in a teal box with white text.
- Places: `above` (bottom 1290, ink), `alone` (top 800), `photo` (top 760, white), `photolow` (top 860, under big titles).
- Bodoni at large sizes needs `font-variation-settings:"opsz" 16` or the numerals disappear.

## Voice and timing
- The user's own voice, polish chain from `Brand/scripts/voice_fx.py`. **Cut at the word's real end** (read the loudness
  envelope, Whisper's word end clipped « يوصل »), 30 ms fades, room-tone bridge, never digital silence.
- If the user hands a voice that is already mixed in a video (music under it), take the vocal stem with Demucs
  (`python -m demucs --two-stems vocals -n htdemucs`), never keep someone else's music.
- Swapping in a new take of the same script: `generator/align_tg.py` maps old times to new ones (DTW on MFCCs); then
  `snap()` moves any word that lands in a pause to the next voice onset, and the key phrase is pinned from the envelope.

## Sound
No music (user choice). Real recorded SFX (`sfx/`): paper slide on cards, page turn on FIG. cards, soft whoosh on
full-frame/clip cuts, glitch on the VHS beat, tape stop on the end tile. Credit the CC BY glitch (nkzelula).
Master −14 LUFS, peak ≤ −1 dB (volume +X dB then `alimiter=limit=0.8`).

## Media
Wellcome Collection (public domain / CC BY, `get_wellcome.py`, `search_wellcome.py`) and Pexels (`get_pexels.py`), every
file logged in `assets/media_log.json` → `Exports/<name>_CREDITS.txt`. Pinterest only when the pin leads to a licensed
original. Never the reference's logo, handle, wording, film clips or graphics files.

## Make a new one
1. `npx hyperframes init <project>/atlas/app`; copy `fonts/` → app/assets/fonts and `sfx/` → app/assets/sfx.
2. Voice: cut + clean; `generator/transcribe.py` for word timings.
3. Media: search/download with the generator scripts into `atlas/assets/src`, then `prep_atlas_media.py` (clips at 30 fps,
   VHS bake, grain, sizes).
4. Copy `generator/gen_atlas.py` into work/; set `APP`, `SRT` (user's script + times), `KW`, the shot list `SH`, any `PIN`
   times; drop the `_WARP` map when the voice is not a re-take (make `T(t)` return `t`).
5. Show the shot plan (PLAN_atlas.md table: time, line, shot) and wait for approval → `python gen_atlas.py` →
   `npx hyperframes check` → render `-q delivery` → master loudness → Exports + CREDITS.
