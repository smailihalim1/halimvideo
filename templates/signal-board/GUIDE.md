# Signal Board: tool and tech tutorials

**Use for** "how to use X" / app / AI-tool reels, voiceover or talking head, with screenshots and UI.
**Values** in `tokens.json` (v1.2; in this copy pace.chapterS is renamed pace.chapterLengthS because it clashed with pace.chapters in case-insensitive readers). Look in `look.css`.

## Look
Light canvas #F2F3EE with a dot grid · Bricolage Grotesque (Latin), Readex Pro + Lalezar (Arabic), Martian Mono (labels, numbers) ·
white cards with a 4 px ink border, radius 40 and a hard 16 px offset shadow · accent blue #00B5D1 for fills only (ink text on it) ·
blue text #00788D · mint #9FEBD0 keyword marker. Banned: violet, lime, #3870E4, pure white text blocks, orange.

## Shot recipe
Headline at the top (y 320), main visual y 600-1110, captions in the bottom block (y 1150-1330). 3-6 chapters of 8-14 s.
One key line at 60-80 % of runtime on the LIGHT canvas with an animated icon (no dark beat in this style: don't use `dark`).
Arrivals 0.35 s rise; footage punch-in 12 %; median change 0.5-0.7 s; nothing still > 2.5 s; 45-75 s total.

## Captions
2-4 words per chunk, left-aligned (Arabic right-aligned), rise-in (no blur, no grey preview words, no boxes), one keyword
per chunk with the mint marker: write `*word` in the script or in work/chunks.json.

## Sound
Caption ticks on every word (brand), hook sound on the first arrival, 10-14 SFX per minute (soft tick on card arrivals,
air swish on chapter slides, two-note chime on checks), music 16 dB under the voice if the user wants it. -14 LUFS.
