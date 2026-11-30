---
name: brand-and-style
description: halimvideo - create or edit brand packs (handle, language, spelling, voice preset, sounds, badge, end card) and style templates (tokens, look, fonts), validate tokens, bump versions with a changelog, and save a liked style as a reusable template. Use for "save this style", "make it my default", "new brand", "change the style", "update the brand sheet".
---

# Brands and styles

## Where things live
- Built-in templates: `${CLAUDE_PLUGIN_ROOT}/templates/<style>/` (tokens.json, look.json, look.css, fonts/, GUIDE.md, sheet.html).
- User templates: `~/.halimvideo/styles/<style>/` (same files; a user template with a built-in's name wins).
- Brand packs: `~/.halimvideo/brands/<brand>/` (brand.json, badge.png, profile.png, sfx/). `brands/example` shows the format.
- List: `python -m halimvideo styles`, `python -m halimvideo brands`.

## Rules for tokens
- Read tokens before any edit and take values from them. A request that conflicts → say which value it breaks and ASK.
- Change a template only when the user asks: edit, then `python -m halimvideo validate <tokens.json>` (catches invalid JSON,
  duplicate keys, keys differing only in case, missing frame/audio values, bad hex colours), then bump the version
  with a changelog line (`halimvideo.tokens.bump(path, "what changed")`). Update GUIDE.md and sheet.html if they show it.

## Save a style (after a clone-style video the user liked, or "save this look")
1. Ask for a name (lowercase-with-dashes).
2. `python -m halimvideo style-save <name> --base <project>/style|<template> --source "<reference url>" --measure <measure.json>`
   → `~/.halimvideo/styles/<name>/` v1.0 (refuses to overwrite without --force; keeps a .bak).
3. Write its GUIDE.md: look, shot recipe, captions, sound, don'ts + every correction the user made (from DECISIONS.md).
4. Confirm with `python -m halimvideo styles` and tell the user the path.

## Brand pack (`/hv-brand`)
Ask: handle, spoken language(s), spelling fixes, voice preference, caption ticks, hook sound file, badge on/off,
end card on/off (+ profile screenshot), music default. Copy their files in, write brand.json, set it as default
(`python -m halimvideo setup --brand <name>`). When a user repeats the same choice across projects, offer to make it the
brand default.
