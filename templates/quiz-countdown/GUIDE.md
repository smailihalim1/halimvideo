# Quiz Countdown: QCM quiz reels with a 3-second timer

**Use for** quiz / QCM reels (med-school MCQs, any multiple-choice topic): the viewer tries to answer before the buzzer,
then sees the answer and a short explanation. **Values** in `tokens.json` (v1.0). Exact CSS in `look.css`.
Built from the Tutorat Santé Algérie anatomy quiz reel v2 (2026-11-30). 45 s, 1080×1920, **30 fps**.

## Structure (45.0 s)
| Part | Time | What happens |
| --- | --- | --- |
| Hook | 0–4.6 s | Female VO + bold captions (frame 0 already shows the first caption). A phone mockup peeks at the bottom, rises at 3.85 s, and the camera **dives into its screen** (scale 2.4 + fade) into question 1. |
| Question ×4 | 8.9 s each | 0.0 card in · 0.45 timer **3 → 2 → 1** · 3.45 « Temps écoulé ! » + shutter + ring shake · 3.60 reveal (green rows + check, ring → green check) + correct sound · 4.15 teal **explanation card slides down from the top** over the question · 8.50 out. |
| Outro | 40.2–45 s | Phone rises again with a « ?/N Ton score » screen; teal card with VO captions "What's your score? / Comment below!" + site URL. |

## Look
Light grey **#F4F4F5** background with a faint teal dot grid (never a dark/green background) · Inter 400/700/800/900 ·
brand teal #087F78 (dark #065650, soft #E3F1F0) · white cards, 2 px #E4E4E7 borders, soft shadows ·
correct = green #16A34A on #ECFDF3 with a white check chip · last 1.2 s of the timer: ring and number turn red #DC2626 with a red edge glow.
Questions are **full-screen cards, not inside a phone**; the phone (graphite body, dynamic island, side buttons, glass glare)
appears only in the hook and the outro.

## Captions (hook + outro only)
Bold uppercase Inter 900 (108 px hook, 74 px outro), key words in brand teal (mint #5EEAD4 on the teal card).
Animation: **slide up + blur in** (y 46 → 0, blur 14 → 0, 0.20 s) and slide up + blur out just before the next chunk.
Chunks of 1–3 words timed from the VO word timestamps (`npx hyperframes transcribe`); spell names from the script, not
from the transcript (Whisper heard "Oran" as "or in").

## Questions
- Use real questions from the source the user names; never invent questions or claim an exam/faculty source the source doesn't show
  (an audience like "Oran med students" is fine). Prefer questions whose answer key isn't disputed.
- 3 s is short: shorten option wording (≤ 58 chars) without changing the meaning; question ≤ 3 lines.
- Explanation ≤ 130 chars, French, written from the course facts. UI text in the platform's language (French here),
  with a non-breaking space before « : ? ! ».

## Sound
Only these (user choice): `sfx/timer3.wav` (3 s camera-timer beeps that speed up) at timer start,
`sfx/shutter.wav` at time-up, `sfx/correct.wav` (Duolingo-style) on the reveal. **No whoosh.** No music unless asked.
VO: Kokoro `af_heart`, speed ~1.1 (venv `D:/VideoWork/venvs/kokoro`, `HYPERFRAMES_PYTHON` pointing at it; keep onnxruntime 1.20.1).
Master: +10 dB then `alimiter limit=0.72` → about −14 LUFS, true peak ≤ −1 dBTP; check with ffmpeg ebur128.

## Make a new one
1. `npx hyperframes init <project>/app` (and `<project>/cover`).
2. Copy `generator/` into the project's `work/`; edit `QS` (question, 5 options, correct indexes, explanation),
   `HOOK_CHUNKS` / `OUTRO_CHUNKS`, and the topic strings.
3. VO: `npx hyperframes tts "<hook line>" -v af_heart -s 1.12 -o app/assets/voice/hook.wav` (same for `outro.wav`), then
   transcribe for word timings and set the caption chunk times. Keep the hook ≤ 4.6 s.
4. `python generator/gen_quiz.py <project>/app` → `npx hyperframes check`, snapshot (hook, each timer/reveal/explanation, outro), render
   `-q delivery`, master the loudness, copy to Exports.
5. Cover: `python generator/gen_cover.py <project>/app <project>/cover` → `npx hyperframes snapshot --at 0` (unanswered question, no spoiler;
   title inside the centred square).

## Don'ts (user corrections)
- No dark or green background; no phone around the questions; no whoosh; timer 3 s, not 10 s.
- The explanation card must never cover a correct answer (it comes from the top and the question header fades).
- No grey-preview caption style here: captions slide up + blur.
- Cover must not reveal an answer.
