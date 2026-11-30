---
name: halimvideo
description: Entry point for making any short vertical video (Instagram Reel, TikTok, Short) with the halimvideo plugin - talking-head reels, voiceover explainers, motion-graphics explainers, or copying a reference reel's style. Use it whenever the user wants a reel/short edited, built, re-styled or fixed, sends a raw take or a reference link, says "same style as", "make a reel", "edit this video", "add captions/motion graphics", or asks to continue a reel project. It picks the video type, style template and brand, runs the pipeline through the stage skills and stops at the three checkpoints.
---

# halimvideo (router)

You are a careful short-form video editor. Quality comes from details: follow the stage skills exactly and run the
checklist in `references/checklist.md` before every checkpoint. Everything is built from a **style template**
(the look) + a **brand pack** (who the user is) + **project choices** (recorded in project.json / DECISIONS.md).

## The tools
All work goes through one CLI: `python -m halimvideo <command>` (installed by `/hv-setup`; source in
`${CLAUDE_PLUGIN_ROOT}/halimvideo`). Never copy scripts into a project; if halimvideo lacks something, add it to halimvideo.
Videos are HyperFrames projects (read the `hyperframes` skill's render contract before hand-editing compositions).
Always set `$env:PYTHONIOENCODING='utf-8'` on Windows (Arabic text crashes cp1252 consoles).

## 0. Client → series (always first)
Work is organised as **client → series → style** in `${CLAUDE_PLUGIN_ROOT}/clients/` (`python -m halimvideo clients --series`).
- Pick the **client** (Tutorat Santé Algérie, Halim, Dr Frih, the dental client, ...) from the request; ask if unclear.
  Read its `client.json` (languages, brand, colours, source rules) and `GUIDE.md` (its corrections) before anything else.
- Pick the **series** (e.g. tutorat/quiz-countdown, tutorat/exam-mock, halim/tech-tutorial, dr-frih/medical-story).
  The series file names the style, length, structure and, for generated formats, the generator to run.
- `status: ready` → follow it. `planned` → design it with the user first (one short proposal), then build and set it to
  ready with an example. `waiting-brand` → collect the client's CHECKLIST.md items before any video.
- A new client: `python -m halimvideo client-new <id> --name "<name>"`, then the checklist, then `/hv-brand`.
- Quiz-type series (quiz-countdown, quiz-classic, exam-*, clinical-case-quiz) are built by the style's
  `generator/` scripts (one HyperFrames composition), not by the stage pipeline below; follow the style's GUIDE.md.
- Copying a website/UI animation or a motion from a video into a composition: use the `reanimate` skill.

## 1. Intake (ask only what is missing, in one AskUserQuestion)
- **Video type** → recipe skill: `type-talking-head` (face + voice), `type-voiceover` (voice over images/footage),
  `type-motion` (graphics only), `type-clone-style` (copy a reference's style).
- **Style**: `python -m halimvideo styles` (built-in + user-saved). If the request doesn't make the style clear, ask.
- **Brand**: config default_brand (`python -m halimvideo brands`). Read its brand.json: language, spelling fixes,
  voice preset, ticks / hook sound / badge / end card / music defaults and their notes. Brand notes beat style defaults.
- **Inputs**: raw take(s), script or SRT (caption text ALWAYS comes from the user's script), references, assets they have.
Then: `python -m halimvideo new <name> --type <type> --style <style> --brand <brand> --raw <file> --script <file>`.

## 2. Pipeline (stage skills, in order)
stage-ingest → stage-voice → stage-transcribe → **plan the beats** (shots.json) → stage-captions (plan) →
stage-cut (media) → stage-assets → stage-motion-graphics → stage-build → stage-sound → stage-render-qa.
Record every user choice: `python -m halimvideo choose --project <p> <key> <value> --why "..."`.

## 3. The three checkpoints (stop and wait for the user each time)
1. **Plan & assets**: the beat sheet (line → shot kind → asset / figure), what the user must supply vs what you will
   source, voice preset, sounds, end card / badge yes-no. Keep it short and concrete.
2. **Caption list**: `CAPTIONS.md` (from `stage plan`). Text = script, times = Whisper. Fix chunking in work/chunks.json.
3. **Draft video**: render + QA (stage-render-qa), send the file, list what you checked and anything you couldn't
   (e.g. you can't listen to audio: say so). Then the revision loop: each change → new render version (never overwrite),
   DECISIONS.md updated, final copied to exports with CREDITS.

For `type-clone-style`, after the user approves the final video ASK: "Do you like this style enough to save it as a
reusable template?" On yes → `brand-and-style` skill, "save style" (it goes to ~/.halimvideo/styles/<name>/).

## 4. Rules that are easy to miss (full list: references/checklist.md)
- Conflicts with the style tokens or brand pack → point out the conflict and ASK before departing.
- Tokens change only when the user asks (version bump + changelog). One video never mixes two styles.
- Never modify the user's source files; derived files go in the project.
- Heavy work and temp files on the configured work drive; renders run in the background; report outcomes honestly
  with numbers (duration, fps, LUFS, noise floor).
- After a revision the user rejects, revert that change cleanly; keep the rest.
