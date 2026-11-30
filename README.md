# halimvideo

Halim Smaili's Claude Code plugin for short-form vertical video (Reels, TikTok, Shorts): talking-head reels, voiceover explainers,
motion-graphics explainers, and copying a reference reel's style - built from **style templates** + your **brand pack**
with HyperFrames, faster-whisper, Demucs and FFmpeg. It stops at three checkpoints: **plan & assets → caption list →
draft video**.

## Install
```powershell
claude plugin marketplace add C:\path\to\halimvideo        # the unzipped folder (or a git URL once published)
claude plugin install halimvideo@halimvideo-marketplace
```
Then in Claude Code: `/hv-setup` (installs the `halimvideo` Python package, checks ffmpeg / Node / HyperFrames /
Whisper / Demucs, sets the work folders) and `/hv-brand` (your handle, language, voice preference, sounds, end card).

Requirements: Python 3.10+, FFmpeg, Node 20+ with `npx hyperframes`, Chrome (HyperFrames renders), yt-dlp (references).
CPU is fine (Whisper large-v3 int8 ≈ 6 min per 2 min of audio).

## Use
```
/hv-new talking-head reel from D:\takes\study.mp4 with this SRT, Atlas Plates style
/hv-new copy the style of https://www.instagram.com/reel/... for my raw video D:\takes\x.mp4
/hv-captions my-project      /hv-render my-project      /hv-qa my-project      /hv-status my-project
/hv-style-save my-new-look   /hv-brand
```
Or just describe what you want; the `halimvideo` skill routes it.

## Architecture
```
skills/      halimvideo (router) → type-talking-head | type-voiceover | type-motion | type-clone-style
             stage-ingest → stage-voice → stage-transcribe → stage-captions → stage-cut → stage-assets
             → stage-motion-graphics → stage-build → stage-sound → stage-render-qa ; brand-and-style
             halimvideo/references/checklist.md = the detail checklist run at every checkpoint
agents/      style-analyst (measure a reference) · asset-scout (source + license assets) · qa-reviewer (check renders)
commands/    /hv-new /hv-status /hv-captions /hv-render /hv-qa /hv-style-save /hv-brand /hv-setup
hooks/       never modify a project's source/ originals · warn on low system-drive space before renders
templates/   atlas-plates · signal-board · sky-canvas  (tokens.json, look.json, look.css, fonts, GUIDE.md, sheet.html)
brands/      example brand pack (yours lives in ~/.halimvideo/brands/<name>/)
halimvideo/     the one Python library + CLI every skill uses (python -m halimvideo ...)
tests/       unit tests (python -m pytest tests)
```

### Style = look, brand = you, project = this video
- **Template** (`templates/<style>` or `~/.halimvideo/styles/<style>`): every value of the look. A new style needs no
  code: `tokens.json` (values) + `look.json` (palette, caption modes, motion) + `look.css` (how shots look) + fonts.
- **Brand pack** (`~/.halimvideo/brands/<name>/brand.json` + files): handle, language, spelling fixes, voice preset,
  caption ticks, hook sound, badge, end card, music default.
- **Project** (`<work_root>/projects/<name>/`): `project.json` (type, style@version, brand, choices, stage status),
  `DECISIONS.md`, `source/` (read-only originals), `assets/`, `work/` (words, plan, captions, credits), `video/`
  (HyperFrames), `renders/v1..vN.mp4`.

### Beat sheet (`work/shots.json`)
One entry per caption chunk that starts a new shot: `{"line": 3, "chunk": 0, "kind": "card", "img": "03_chips.jpg"}`.
Kinds: face, card, full (+title/ghost), cut, split, clipfull, clipcard, num, mg (figure), dark.
Figures: compare, gauge, loop, bars, axis, pie, timeline, steps, counter, before_after, quote (`python -m halimvideo mg-list`).

## CLI (halimvideo)
```
python -m halimvideo setup | styles | brands | mg-list | validate [tokens.json...]
python -m halimvideo new <name> --type talking-head|voiceover|motion|clone-style --style <s> --brand <b> --raw <f> --script <f>
python -m halimvideo stage ingest|voice|transcribe|plan|media|build|sound|render|qa|loudness-fix|export --project <name>
python -m halimvideo choose --project <name> <key> <value> --why "..."
python -m halimvideo measure <url|file> --out <dir>          # reference analysis
python -m halimvideo style-save <name> --base <dir|template> --source <url> --measure <measure.json>
python -m halimvideo assets wikimedia-search|wikimedia|pexels-search|pexels|prepare|cutout|sheet|credits --project <name> ...
python -m halimvideo hit <sound file>                         # where a sound's transient is (to align SFX)
```

## Licence
MIT for the code. Bundled fonts are SIL OFL (Bodoni Moda, Noto Sans Arabic, Bricolage Grotesque, Readex Pro, Lalezar,
Martian Mono, Inter, IBM Plex Sans Arabic). Sourced media keeps its own licence (logged per project in CREDITS).


## Clients, series and styles (0.2)
```
clients/<client>/client.json     languages, brand pack name, colours, source rules
clients/<client>/series/*.json   one video format each: style, length, structure, generator, status
clients/<client>/GUIDE.md        the client's rules and corrections
templates/<style>/               the looks (atlas-plates, signal-board, sky-canvas, quiz-countdown)
~/.halimvideo/brands/<brand>/    logos, photos, voices, sounds (local only, never committed)
```
`python -m halimvideo clients --series` lists everything; `/hv-client new <id> "<name>"` adds a client slot.

## Third-party
`skills/reanimate` is reanimate by Niaz Morshed (MIT), https://github.com/NiazMorshed2007/reanimate - see THIRD_PARTY.md.
