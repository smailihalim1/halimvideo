# Atlas Plates: story / medical-history / science explainers

**Use for** talking-head or voiceover reels that tell a story with documents, engravings, photos and figures.
**Values** live in `tokens.json` (v2.0). Look in `look.css` / `look.json`. Brand sheet: `sheet.html`.

## Look
Grey graph paper (#EDEDED, 46 px grid, vignette) · Bodoni Moda (Latin, italic for captions) + Noto Sans Arabic ·
slate titles on full-frame photos (#6E6F8D) · cards with a down-left shadow · mint ghost behind cut-outs ·
purple chapter numerals · white "FIG. N." figure cards · dark VHS ending clip (85-95 % of runtime).

## Shot recipe (rhythm measured on the references)
card on the paper (caption above it) -> the same image full-frame (title / ghost word, defocus -> sharp) -> next card.
Hard cuts only. Arrivals 0.55 s (fade + blur + 28 px rise); then a slow drift (card image 1.00 -> 1.06) or settle
(full frame 1.16 -> 1.00) for the WHOLE shot. Median change 0.5-0.8 s, nothing still > 3.5 s.
Good shot kinds: face (hook/end only), card, full (+title), cut (+ghost), num (chapter "2"), mg (FIG.), dark (last).

## Captions
Word by word on the spoken time. Arabic line first (Noto Sans Arabic 70), Latin line under (Bodoni italic 84).
On the paper: ink, above the card. On photos/video: white at y 760-880; light images get the dark band (scrim) automatically.
One keyword at most (`*word`) gets the brand-blue box.

## Sound
Voice preset from the brand (default denoise). Caption ticks + short hook sound if the brand uses them.
SFX only on a few key beats if the user wants them (titles, figures, ending). Music: ask (soft melodic bed, -28 dB under voice).
-14 LUFS / -1 dBTP measured on the rendered file.

## Don't
Copy a reference's logo, handle, avatar, wording or graphics files. Put words below y 1330. Use blur/boxes behind normal captions.
