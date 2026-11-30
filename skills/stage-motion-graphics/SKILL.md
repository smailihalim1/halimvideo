---
name: stage-motion-graphics
description: halimvideo stage - explain concepts with animated figures (compare A vs B, gauge/risk, loop/cycle, bars draining or growing, axis/link between two things, pie/percent, timeline, steps, counter, before/after, quote) drawn in the style's figure look. Use whenever the user asks for motion graphics, infographics, "explain this concept", charts or diagrams in a reel.
---

# Motion graphics (explainer figures)

`python -m halimvideo mg-list` shows every figure and its parameters. A figure is a shot in `work/shots.json`:
```json
{"line": 18, "chunk": 0, "kind": "mg", "mg": "gauge", "params": {"subtitle": "risque de dépression", "low": "bas", "high": "élevé", "to": 0.85}}
```

## Choosing figures (spot the concept in the script)
| The script says | Figure |
|---|---|
| a study compared two groups / X vs Y | `compare` (a_label, b_label) |
| raises the risk / more likely / danger | `gauge` (to 0.8-0.9) |
| makes you want more / vicious circle / cycle | `loop` (nodes in the script's language, arabic=true for Arabic) |
| shortage / deficiency / drops / runs out | `bars` (items with labels; `at` = time of the word, grow=false) |
| affects / linked to / A acts on B | `axis` (top/bottom with img + label) |
| half / 30 % / one in three | `pie` (percent, label) |
| dates / history | `timeline` (events) |
| how-to steps / list | `steps` (items; `at` per item for word sync) |
| a number / price / count | `counter` (value, prefix/suffix) |
| before vs after | `before_after` (images) |
| a quote / a study sentence | `quote` (text, highlight, source) |

## Rules
- On screen >= 2 s: put the figure on the chunk that starts the idea and give it the following chunk(s) too
  (no new shot on those chunks). The build warns under 2 s.
- Labels short (1-3 words), in the language the viewer reads; numbers from the script only (never invent data).
- Max ~5 figures per minute; never two figures back to back without an image between (except steps → counter).
- Figures are numbered FIG. 1, 2... in order automatically.
- A new figure type: add a function to `halimvideo/mg/` (SVG 640x480 + GSAP tweens, ink lines 1.5 px, one accent) and a
  row in this table.
