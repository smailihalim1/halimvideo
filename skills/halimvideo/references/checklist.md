# Detail checklist (run before every checkpoint; the qa-reviewer agent runs it on renders)

Each item came from a real mistake or user correction. Tick them, don't skim.

## Frame and layout
- [ ] Frame 0 shows content (it is the thumbnail): the hook card/title and first caption word are visible at 0.000 s.
- [ ] 1080x1920, fps from the style (30, Sky Canvas 60). Words inside the safe area (x 96-936, y 168-1330); below 1330 decoration only.
- [ ] No text under 28 px that must be read; contrast ok (white captions on light photos get the scrim band automatically).
- [ ] Figures (mg) on screen >= 2 s; a figure under 2 s gets the next chunk too (build warns).
- [ ] Nothing still longer than the style's maxStillS; median change near the style's target.
- [ ] Cut-outs looked at (bowls, plates, hair often cut badly); ghost silhouettes present where the style uses them.

## Words
- [ ] Caption text is the user's script word for word (Whisper writes Darija as standard Arabic: timings only).
- [ ] Brand spelling fixes applied (e.g. هاكو → هاكا).
- [ ] Mixed lines: Arabic line first, Latin line second; Latin terms keep left-to-right order.
- [ ] Word starts are corrected after the last silence (Whisper starts swallow the pause before a word); on a noisy take
      the correction runs on a denoised copy (work/voice_timing.wav).
- [ ] The user approved CAPTIONS.md before the final render.

## Voice and sound
- [ ] Voice preset = the user's preference (brand default; "like the raw video" = raw; "remove noise, no echo" = denoise).
      Never the studio chain unless asked. Report noise floor before/after.
- [ ] Hook sound trimmed to its transient and starting at 0 s (long "charge" files hide the hit seconds in).
- [ ] Ticks only if the brand/user wants them; key-beat SFX only on a few beats, aligned by hit point (`halimvideo hit <file>`).
- [ ] Loudness measured on the RENDERED file: -14 LUFS ±0.3, true peak <= -1 dBTP. If off: `stage loudness-fix` + re-render.

## Assets and rights
- [ ] Every sourced file logged with its licence (work/credits.json); CC BY items need a credit line in the post caption.
- [ ] No visible brand logos/trademarks, watermarks, or TV/film clips the user didn't supply.
- [ ] Never copy a reference's logo, handle, avatar, wording, scripts or graphics files - only its technique.

## Delivery
- [ ] Each render is a new version in renders/ (never overwritten); the final is copied to the exports folder with CREDITS.
- [ ] Tell the user exactly where every version is.
- [ ] DECISIONS.md has every choice made in this project (it feeds future defaults and the brand pack).

## Windows / environment
- [ ] `$env:PYTHONIOENCODING='utf-8'` before running Python with Arabic output.
- [ ] TEMP/TMP on the work drive for renders; check system-drive free space (`halimvideo setup` prints it).
- [ ] Wikimedia API: one request every ~4 s (it rate-limits bursts). Pexels: API key in config or search in the browser.
- [ ] faster-whisper: ctranslate2 4.6.0; load audio with soundfile (av 19 decoder breaks).
- [ ] Long jobs (Whisper large-v3 ~6 min per 2 min audio, Demucs ft ~5 min, renders) run in the background.
