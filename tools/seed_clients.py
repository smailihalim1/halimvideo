"""Seed clients/ with the current clients and series (run once; safe to re-run, it overwrites the seed files)."""
import json, os, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
C = ROOT / "clients"


def w(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def series(cid, sid, name, summary, style, status, **kw):
    d = {"id": sid, "client": cid, "name": name, "summary": summary, "style": style, "status": status}
    d.update(kw)
    w(C / cid / "series" / f"{sid}.json", d)


# ---------------- Tutorat Santé Algérie ----------------
w(C / "tutorat" / "client.json", {
    "id": "tutorat", "name": "Tutorat Santé Algérie", "kind": "platform", "status": "ready",
    "site": "https://tutoratsantealgerie.com", "brand": "tutorat",
    "languages": {"ui": "fr", "hook_voice": "en", "options": ["fr", "en", "dz"]},
    "colors": {"primary": "#087F78", "primary_dark": "#065650", "bg": "#F4F4F5", "ink": "#1B1C1F", "correct": "#16A34A", "danger": "#DC2626"},
    "font": "Inter", "default_style": "quiz-countdown",
    "source_rules": "Questions come from the platform (user's subscription, built-in browser pane, signed in). Never invent questions or claim an exam/faculty source; prefer undisputed keys; the platform key is sometimes inconsistent (Ostéologie MS Q8 vs Q10).",
})
T = "tutorat"
series(T, "quiz-countdown", "Quiz countdown (45 s)", "VO hook, 4 QCM full-screen, 3 s timer, reveal, explanation, score outro",
       "quiz-countdown", "ready", length_s=45, generator="templates/quiz-countdown/generator/gen_quiz.py",
       example="Exports/tutorat_anatomy_quiz_reel_45s_v2.mp4")
series(T, "quiz-classic", "Quiz classic (10 questions, 10 s)", "10 QCM, 10 s countdown with ticks + buzzer, reveal; 2:44",
       "quiz-countdown", "ready", length_s=164, timer_s=10, generator="templates/quiz-countdown/generator/gen_quiz_classic.py",
       example="Exports/tutorat_quiz_anatomie_1re_annee.mp4", note="first version (light cards, ticks); long for a reel")
series(T, "exam-mock", "Mock exam (examen blanc)", "Question n/N with one global countdown, fast flips, final score + correction screen",
       "quiz-countdown", "planned")
series(T, "exam-fastfire", "Fast-fire exam recap", "10-20 questions at 1-2 s each, all answers at the end, revision before exams",
       "quiz-countdown", "planned")
series(T, "exam-walkthrough", "Past-exam walkthrough", "A real past exam explained question by question with the correction (source must be named by the user)",
       "quiz-countdown", "planned")
series(T, "ui-showcase", "Platform UI showcase", "Features on a real phone/laptop mockup (QCM, cours PDF, examens blancs, classement, chat) with a CTA",
       "quiz-countdown", "planned", uses=["reanimate (copy a UI motion)", "registry: device-frame-stage, screen-flow-carousel"])
series(T, "lesson-explainer", "Clinical / first-aid lesson (3D clay)", "User's Darija voice, French step titles, one 3D clay object per step + flat animated assets, word-by-word captions",
       "tutorat-3d-lesson", "ready", length_s=61, generator="templates/tutorat-3d-lesson/generator/gen_lesson.py", example="Exports/tutorat_rcp_lesson_3d.mp4")
series(T, "clinical-case-quiz", "Clinical case quiz", "Patient case (history, exam, labs) -> question -> timer -> answer -> explanation",
       "quiz-countdown", "planned")
series(T, "pdf-highlights", "Course PDF highlights", "Pages from the platform's PDF courses with zooms, highlights and annotations",
       "quiz-countdown", "planned")
(C / T / "GUIDE.md").write_text("""# Tutorat Santé Algérie

Medical-education platform (médecine, médecine dentaire, pharmacie). Brand values sampled from the site's CSS:
teal #087F78, Inter, light grey #F4F4F5, white cards, green #16A34A for correct, red #DC2626 for wrong.

## Rules and corrections so far
- Light grey background, never dark/green. Questions full-screen, no phone around them (phone only in hook/outro).
- Timer 3 s for reels; captions slide up + blur; no whoosh; sounds = the user's camera-timer beeps, shutter, Duolingo correct.
- The explanation card must never cover a correct answer. The cover never shows an answer.
- UI text in French like the platform; hooks may be English (female Kokoro af_heart) or another language the user picks.
- Questions only from the platform; don't invent, don't claim an exam source; say when the platform's key is disputed.
- Public comments on the platform are posted only after the user approves the drafts.
- Lessons (3D clay, tutorat-3d-lesson): captions from the user's SRT; French and Darija never share the screen; 3-4 words, word-by-word slide up + blur; show look options before a new 3D look; plan approved before building.

## Series
See series/*.json (`python -m halimvideo clients --series`).
""", encoding="utf-8")

# ---------------- Halim (tech presenter) ----------------
w(C / "halim" / "client.json", {
    "id": "halim", "name": "Halim Smaili", "kind": "presenter", "status": "ready", "handle": "@halimsmaili1",
    "brand": "halim", "languages": {"voice": "dz", "terms": "en", "captions": "dz-arabic + en spans"},
    "default_style": "signal-board",
    "notes": "Darija spelling «هاكا» (not «هاكو»). Voice chain: de-reverb + Demucs + polish, AAC 320. Caption key ticks + camera-charge hook sound (Signal Board).",
})
series("halim", "tech-tutorial", "Tool / tech tutorial", "Talking head or voiceover with Signal Board cards, 45-75 s", "signal-board", "ready")
series("halim", "motion-explainer", "Motion explainer", "One-take UI-card motion graphics, 60 fps", "sky-canvas", "ready")
series("halim", "intro", "Personal intro", "1:1 recreation of a reference intro with Halim's name and footage", "signal-board", "ready",
       example="Projects/halim-reel-clone")
series("halim", "comic-3d", "3D comic explainer", "Comic panels / 3D cartoon / cel-shaded 3D look (test looks pending)", None, "planned")

# ---------------- Dr Frih (medical presenter) ----------------
w(C / "dr-frih" / "client.json", {
    "id": "dr-frih", "name": "Dr Frih", "kind": "presenter", "status": "waiting-brand", "brand": "dr-frih",
    "languages": {"voice": ["dz", "fr", "en"]}, "default_style": "atlas-plates",
    "notes": "Medical content. Brand pack not built yet (handle, photo, colours to collect). Styles can be shared with Halim.",
})
series("dr-frih", "medical-advice", "Medical advice talking head", "Talking head with lime-bar captions, inserts, corner chips (Pinterest-copied look, see Projects/medical-advice v13)",
       None, "ready", example="Projects/medical-advice", note="look not saved as a template yet")
series("dr-frih", "medical-story", "Medical history / story episode", "Atlas Plates: graph paper, Bodoni captions, cards, VHS ending", "atlas-plates", "ready",
       example="Projects/ultra-processed-reel")
series("dr-frih", "comic-3d", "3D comic medical explainer", "Shares the 3D comic look once it is chosen", None, "planned")
for cid in ("dr-frih",):
    (C / cid / "GUIDE.md").write_text("# Dr Frih\n\nMedical presenter (Darija, French, English). Brand pack to build: see the "
                                      "client checklist in clients/dental-client/CHECKLIST.md for what to collect.\n", encoding="utf-8")
(C / "halim" / "GUIDE.md").write_text("# Halim Smaili\n\nTech presenter, @halimsmaili1, Algerian Darija with English tech terms. "
                                      "House rules live in the brand pack (~/.halimvideo/brands/halim) and the Signal Board / Sky Canvas templates.\n",
                                      encoding="utf-8")
print("seeded", [p.name for p in C.iterdir()])
