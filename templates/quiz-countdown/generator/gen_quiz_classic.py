"""Generate the HyperFrames quiz project (index.html + compositions/) from the question data.

Timing per question scene (seconds, local):
  0.00 whoosh, card rises in; options stagger in
  1.00 timer shows 10, one tick per second (last 3 = high tick, red)
  11.00 "Temps ecoule !" + buzzer
  11.50 answer reveal (green rows + check) + chime, hold
  15.10 card leaves; scene ends 15.50
"""
from pathlib import Path
import html, json, subprocess

Q = Path(r"D:\VideoWork\Projects\tutorat-mcq\quiz")


def _dur(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True).stdout
    return float(out.strip()) - 0.01


DUR = {f.stem: _dur(f) for f in (Q / "assets" / "sfx").glob("*.wav")}

BRAND = {
    "primary": "#087F78", "primary_dark": "#065650", "primary_soft": "#E3F1F0",
    "bg": "#F4F4F5", "card": "#FFFFFF", "ink": "#1B1C1F", "muted": "#6B6F76", "border": "#E4E4E7",
    "ok": "#16A34A", "ok_soft": "#F0FDF4", "ok_ink": "#166534",
    "bad": "#DC2626", "warn_bg": "#FFFBEB", "warn_border": "#FDE68A", "warn_ink": "#92400E",
}

QUESTIONS = [
    ("Concernant l'épiphyse distale du radius :", [
        "Sa face antérieure est parcourue par des gouttières",
        "Sa face latérale se poursuit par le processus styloïde",
        "Sa face médiale est articulaire avec le condyle carpien",
        "Sa face postérieure porte le tubercule de Lister",
        "Sa face médiale porte l'incisure ulnaire du radius"], [1, 3, 4], False),
    ("Concernant l'épiphyse proximale du radius :", [
        "Circonférence radiale", "Fossette radiale", "Col radial", "Tubérosité radiale", "Diaphyse radiale"],
     [2, 3, 4], True),
    ("Concernant l'humérus :", [
        "Sa face antéro-médiale présente la gouttière du nerf radial",
        "Sa face dorsale présente le V deltoïdien",
        "Le tubercule majeur est situé en dehors de la tête humérale",
        "Le col anatomique sépare l'épiphyse proximale de la diaphyse",
        "Son bord antérieur est le bord le plus tranchant"], [2, 4], False),
    ("Concernant l'ulna :", [
        "Son épiphyse proximale est formée par la tête ulnaire",
        "L'incisure trochléaire est articulaire avec le radius",
        "L'olécrane est le processus vertical de l'épiphyse proximale",
        "La styloïde ulnaire est plus bas située que la styloïde radiale",
        "Sa face dorsale est divisée par une crête verticale"], [2, 4], False),
    ("Tous ces os forment la première rangée du carpe sauf un, lequel ? (QCS)", [
        "Le scaphoïde", "Le lunatum (semi-lunaire)", "Le triquetrum (pyramidal)",
        "Le capitatum (grand os)", "Le pisiforme"], [3], False),
    ("Ces propositions concernent le squelette de la main :", [
        "Formé de 3 parties : carpe, métacarpe, phalanges",
        "Le triquetrum fait partie de la rangée inférieure du carpe",
        "Le condyle carpien s'articule avec les os de l'avant-bras",
        "Le capitatum présente un crochet : l'hamulus",
        "Le scaphoïde, l'hamatum et le pisiforme forment le condyle carpien"], [0, 2], False),
    ("À propos du radius :", [
        "C'est l'os médial de l'avant-bras, responsable de la prono-supination",
        "Son corps présente trois faces : antérieure, postérieure et médiale",
        "Sa face médiale s'élargit en bas",
        "L'épiphyse proximale présente la tubérosité radiale",
        "La face médiale de l'épiphyse distale porte l'incisure ulnaire"], [3, 4], False),
    ("À propos de l'humérus :", [
        "Os long, pair et symétrique",
        "Son extrémité distale offre trois surfaces articulaires",
        "Le sillon intertuberculaire parcourt sa face antéro-médiale",
        "Son extrémité proximale s'oriente en haut, en dedans et en arrière",
        "La crête du tubercule majeur se poursuit par le bord ventral"], [3, 4], True),
    ("L'extrémité proximale de l'ulna présente :", [
        "Deux saillies : l'olécrane et le processus coronoïde",
        "La face antérieure de l'olécrane forme le plan horizontal de l'incisure trochléaire",
        "La face médiale du processus coronoïde répond à la tête radiale",
        "La face supérieure du processus coronoïde s'articule avec les condyles huméraux",
        "L'olécrane et le processus coronoïde délimitent l'incisure trochléaire"], [0, 4], False),
    ("Ces propositions concernent l'humérus :", [
        "Il constitue le squelette antébrachial",
        "Os long à 3 faces : une dorsale et deux ventrales",
        "Le sillon radial se trouve sur sa face ventrale",
        "Son extrémité distale présente trois surfaces articulaires",
        "La crête du tubercule majeur se poursuit par le bord ventral"], [1, 3], True),
]

W, H, FPS = 1080, 1920, 30
INTRO, SCENE, OUTRO = 3.5, 15.5, 5.5
T0, TIMER = 1.0, 10
TUP = T0 + TIMER          # 11.0
TREV = TUP + 0.5          # 11.5
TOTAL = INTRO + SCENE * len(QUESTIONS) + OUTRO
LET = "ABCDE"
CIRC = 339.292            # 2*pi*54

e = html.escape

SHARED_CSS = f"""
#root {{ position:absolute; inset:0; font-family:Inter, sans-serif; color:{BRAND['ink']}; }}
.card {{ position:absolute; left:80px; top:318px; width:880px; background:{BRAND['card']};
  border:1px solid {BRAND['border']}; border-radius:30px; padding:0 44px 32px;
  box-shadow:0 24px 70px rgba(8,127,120,0.12), 0 2px 6px rgba(27,28,31,0.05); overflow:hidden; }}
.tbar {{ position:absolute; left:0; top:0; height:8px; width:100%; background:{BRAND['primary']}; transform-origin:0 50%; }}
.head {{ position:relative; height:176px; padding-top:38px; }}
.qnum {{ font-size:28px; font-weight:900; letter-spacing:0.12em; color:{BRAND['primary']}; text-transform:uppercase; }}
.l2 {{ position:absolute; left:0; top:80px; font-size:28px; font-weight:700; white-space:nowrap; }}
.l2.topic {{ color:{BRAND['muted']}; font-weight:400; }}
.l2.tup {{ color:{BRAND['bad']}; }}
.l2.ans {{ color:{BRAND['ok_ink']}; }}
.warn {{ position:absolute; left:0; top:120px; font-size:28px; font-weight:700; color:{BRAND['warn_ink']};
  background:{BRAND['warn_bg']}; border:1px solid {BRAND['warn_border']}; border-radius:999px; padding:3px 14px; }}
.ring {{ position:absolute; right:0; top:26px; width:128px; height:128px; }}
.ring svg {{ position:absolute; inset:0; }}
.num {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center;
  font-size:54px; font-weight:900; color:{BRAND['ink']}; }}
.check {{ position:absolute; right:0; top:26px; width:128px; height:128px; border-radius:50%;
  background:{BRAND['ok']}; display:flex; align-items:center; justify-content:center; }}
.qtext {{ font-size:44px; font-weight:700; line-height:1.2; letter-spacing:-0.01em; margin:4px 0 28px; }}
.opt {{ position:relative; display:flex; align-items:center; gap:22px; border:2px solid {BRAND['border']};
  background:#fff; border-radius:20px; padding:18px 22px; margin-top:14px; }}
.badge {{ position:relative; flex:0 0 54px; width:54px; height:54px; border-radius:50%; border:2px solid {BRAND['border']};
  background:#fff; }}
.badge .lt, .badge .ck {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center;
  font-size:28px; font-weight:700; color:{BRAND['muted']}; }}
.otext {{ font-size:32px; line-height:1.28; }}
.dots {{ position:absolute; left:0; right:0; top:1388px; display:flex; justify-content:center; gap:14px; }}
.dot {{ width:14px; height:14px; border-radius:50%; background:#D4D4D8; }}
.dot.done {{ background:{BRAND['primary']}; opacity:0.45; }}
.dot.cur {{ background:{BRAND['primary']}; width:40px; border-radius:7px; }}
"""

CHECK_SVG = ('<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.2" '
             'stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>')


def scene_question(i, q):
    sid = f"q{i + 1:02d}"
    text, opts, ans, disputed = q
    p = sid + "-"
    nums = "".join(f'<div id="{p}n{k}" class="num">{TIMER - k}</div>' for k in range(TIMER + 1))
    rows = []
    for j, o in enumerate(opts):
        rows.append(
            f'<div id="{p}o{j}" class="opt"><div id="{p}b{j}" class="badge">'
            f'<div id="{p}lt{j}" class="lt">{LET[j]}</div>'
            f'<div id="{p}ck{j}" class="ck" style="opacity:0">{CHECK_SVG.format(s=30)}</div></div>'
            f'<div class="otext">{e(o)}</div></div>')
    letters = " · ".join(LET[j] for j in ans)
    ans_label = ("Réponse : " if len(ans) == 1 else "Réponses : ") + letters
    warn = (f'<div id="{p}warn" class="warn">Correction de la plateforme · discutée</div>' if disputed else "")
    dots = "".join(
        f'<div class="dot{" done" if k < i else ""}{" cur" if k == i else ""}"></div>' for k in range(len(QUESTIONS)))

    # ---- timeline
    js = [f'const tl = gsap.timeline({{ paused: true }});',
          f'const P = "#{p}";',
          f'tl.fromTo("#{p}card", {{ opacity: 0, y: 90 }}, {{ opacity: 1, y: 0, duration: 0.55, ease: "power3.out" }}, 0);',
          f'tl.fromTo("#{p}qt", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "power2.out" }}, 0.2);']
    for j in range(5):
        js.append(f'tl.fromTo("#{p}o{j}", {{ opacity: 0, x: 40 }}, {{ opacity: 1, x: 0, duration: 0.35, ease: "power2.out" }}, {0.32 + 0.07 * j:.2f});')
    js.append(f'tl.fromTo("#{p}ringwrap", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2)" }}, 0.55);')
    # countdown numbers
    for k in range(TIMER + 1):
        t = T0 + k
        js.append(f'tl.set("#{p}n{k}", {{ opacity: 1 }}, {t:.2f});')
        if k > 0:
            js.append(f'tl.set("#{p}n{k - 1}", {{ opacity: 0 }}, {t:.2f});')
        if k >= TIMER - 3:
            js.append(f'tl.fromTo("#{p}n{k}", {{ scale: 1.45, color: "{BRAND["bad"]}" }}, {{ scale: 1, color: "{BRAND["bad"]}", duration: 0.35, ease: "power3.out" }}, {t:.2f});')
    js.append(f'tl.fromTo("#{p}arc", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: {CIRC}, duration: {TIMER}, ease: "none" }}, {T0});')
    js.append(f'tl.fromTo("#{p}bar", {{ scaleX: 1 }}, {{ scaleX: 0, duration: {TIMER}, ease: "none" }}, {T0});')
    js.append(f'tl.to(["#{p}arc", "#{p}bar"], {{ stroke: "{BRAND["bad"]}", backgroundColor: "{BRAND["bad"]}", duration: 0.3 }}, {T0 + TIMER - 3});')
    # ring shake on time-up
    js.append(f'tl.to("#{p}ringwrap", {{ keyframes: [{{ x: -10 }}, {{ x: 10 }}, {{ x: -6 }}, {{ x: 0 }}], duration: 0.35 }}, {TUP});')
    js.append(f'tl.to("#{p}topic", {{ opacity: 0, duration: 0.15 }}, {TUP});')
    js.append(f'tl.fromTo("#{p}tup", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.2 }}, {TUP});')
    # reveal
    js.append(f'tl.to("#{p}tup", {{ opacity: 0, duration: 0.15 }}, {TREV});')
    js.append(f'tl.fromTo("#{p}ans", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }}, {TREV});')
    js.append(f'tl.to("#{p}ringwrap", {{ opacity: 0, scale: 0.6, duration: 0.2 }}, {TREV});')
    js.append(f'tl.fromTo("#{p}check", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2.2)" }}, {TREV + 0.05});')
    if disputed:
        js.append(f'tl.fromTo("#{p}warn", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {TREV + 0.4});')
    for j in range(5):
        if j in ans:
            t = TREV + 0.1 * ans.index(j)
            js.append(f'tl.to("#{p}o{j}", {{ backgroundColor: "{BRAND["ok_soft"]}", borderColor: "{BRAND["ok"]}", duration: 0.25 }}, {t:.2f});')
            js.append(f'tl.to("#{p}b{j}", {{ backgroundColor: "{BRAND["ok"]}", borderColor: "{BRAND["ok"]}", duration: 0.25 }}, {t:.2f});')
            js.append(f'tl.to("#{p}lt{j}", {{ opacity: 0, duration: 0.1 }}, {t:.2f});')
            js.append(f'tl.fromTo("#{p}ck{j}", {{ opacity: 0, scale: 0.3 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.5)" }}, {t:.2f});')
            js.append(f'tl.to("#{p}o{j}", {{ keyframes: [{{ scale: 1.025 }}, {{ scale: 1 }}], duration: 0.35 }}, {t:.2f});')
        else:
            js.append(f'tl.to("#{p}o{j}", {{ opacity: 0.38, duration: 0.3 }}, {TREV:.2f});')
    js.append(f'tl.to("#{p}check", {{ keyframes: [{{ scale: 1.08 }}, {{ scale: 1 }}, {{ scale: 1.08 }}, {{ scale: 1 }}], duration: 3.0, ease: "sine.inOut" }}, {TREV + 0.55:.2f});')
    js.append(f'tl.to("#{p}ans", {{ keyframes: [{{ x: 6 }}, {{ x: 0 }}], duration: 1.4, ease: "sine.inOut" }}, {TREV + 1.4:.2f});')
    js.append(f'tl.to("#{p}card", {{ opacity: 0, y: -60, duration: 0.35, ease: "power2.in" }}, {SCENE - 0.4:.2f});')
    js.append(f'window.__timelines["{sid}"] = tl;')

    body = f"""<div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
  <div id="{p}card" class="card" data-layout-allow-overlap>
    <div id="{p}bar" class="tbar"></div>
    <div class="head" data-layout-allow-overlap>
      <div class="qnum">Question {i + 1:02d} / {len(QUESTIONS)}</div>
      <div id="{p}topic" class="l2 topic">Ostéologie · membre supérieur</div>
      <div id="{p}tup" class="l2 tup" style="opacity:0">Temps écoulé !</div>
      <div id="{p}ans" class="l2 ans" style="opacity:0">{ans_label}</div>
      {warn.replace('class="warn"', 'class="warn" style="opacity:0"') if warn else ''}
      <div id="{p}ringwrap" class="ring" data-layout-allow-overlap>
        <svg width="128" height="128" viewBox="0 0 128 128">
          <circle cx="64" cy="64" r="54" fill="none" stroke="{BRAND['primary_soft']}" stroke-width="11"/>
          <circle id="{p}arc" cx="64" cy="64" r="54" fill="none" stroke="{BRAND['primary']}" stroke-width="11"
            stroke-linecap="round" stroke-dasharray="{CIRC}" stroke-dashoffset="0" transform="rotate(-90 64 64)"/>
        </svg>
        {nums.replace('class="num"', 'class="num" style="opacity:0"')}
      </div>
      <div id="{p}check" class="check" style="opacity:0">{CHECK_SVG.format(s=70)}</div>
    </div>
    <div id="{p}qt" class="qtext">{e(text)}</div>
    {''.join(rows)}
  </div>
  <div class="dots">{dots}</div>
</div>"""
    return sid, wrap(sid, body, js)


def wrap(sid, body, js):
    return f"""<template>
<style>{SHARED_CSS}{EXTRA_CSS}</style>
{body}
<script>
{chr(10).join(js)}
</script>
</template>
"""


EXTRA_CSS = f"""
.hook {{ position:absolute; left:124px; right:124px; top:320px; }}
.h1 {{ font-size:86px; font-weight:900; line-height:1.02; letter-spacing:-0.03em; }}
.h1 .t {{ color:{BRAND['primary']}; }}
.sub {{ margin-top:26px; font-size:34px; color:{BRAND['muted']}; line-height:1.3; }}
.sub b {{ color:{BRAND['ink']}; }}
.phone {{ position:absolute; left:372px; top:760px; width:336px; height:598px; border-radius:40px; overflow:hidden;
  border:10px solid {BRAND['ink']}; box-shadow:0 30px 80px rgba(8,127,120,0.25); background:#fff; }}
.phone img {{ width:100%; height:100%; object-fit:cover; }}
.rules {{ position:absolute; left:124px; top:660px; display:flex; gap:14px; }}
.pill {{ font-size:28px; font-weight:700; padding:10px 22px; border-radius:999px; background:{BRAND['primary_soft']}; color:{BRAND['primary_dark']}; }}
.o-wrap {{ position:absolute; left:124px; right:124px; top:420px; text-align:center; }}
.o-big {{ font-size:104px; font-weight:900; letter-spacing:-0.03em; }}
.o-score {{ font-size:230px; font-weight:900; color:{BRAND['primary']}; line-height:1; margin-top:10px; letter-spacing:-0.04em; }}
.o-score span {{ color:#C7C9CE; }}
.o-txt {{ font-size:40px; color:{BRAND['muted']}; margin-top:26px; }}
.o-cta {{ display:inline-block; margin-top:60px; font-size:32px; font-weight:700; color:#fff; background:{BRAND['primary']};
  padding:24px 40px; border-radius:20px; box-shadow:0 16px 40px rgba(8,127,120,0.3); }}
"""


def scene_intro():
    body = f"""<div id="root" data-composition-id="intro" data-width="{W}" data-height="{H}">
  <div id="in-hook" class="hook">
    <div class="h1">Tu as <span class="t">10 secondes</span><br>par question.</div>
    <div class="sub"><b>10 QCM d'anatomie · 1re année</b><br>Ostéologie du membre supérieur</div>
  </div>
  <div id="in-rules" class="rules">
    <div class="pill">Réponds avant le buzzer</div><div class="pill">Note ton score</div>
  </div>
  <div id="in-phone" class="phone"><img src="assets/img/platform.jpg" alt=""></div>
</div>"""
    js = ['const tl = gsap.timeline({ paused: true });',
          'tl.fromTo("#in-hook", { scale: 0.97 }, { scale: 1, duration: 1.2, ease: "power2.out" }, 0);',
          'tl.fromTo("#in-rules", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, 0.35);',
          'tl.fromTo("#in-phone", { opacity: 0, y: 160 }, { opacity: 1, y: 0, duration: 0.7, ease: "power3.out" }, 0.55);',
          'tl.to("#in-phone", { y: -14, duration: 1.6, ease: "sine.inOut" }, 1.3);',
          'tl.to(["#in-hook", "#in-rules", "#in-phone"], { opacity: 0, y: -50, duration: 0.35, ease: "power2.in", stagger: 0.04 }, 3.05);',
          'window.__timelines["intro"] = tl;']
    return "intro", wrap("intro", body, js)


def scene_outro():
    body = f"""<div id="root" data-composition-id="outro" data-width="{W}" data-height="{H}">
  <div class="o-wrap">
    <div id="ou-q" class="o-big">Ton score ?</div>
    <div id="ou-s" class="o-score">?<span>/10</span></div>
    <div id="ou-t" class="o-txt">Écris-le en commentaire</div>
    <div id="ou-c" class="o-cta">Plus de QCM sur tutoratsantealgerie.com</div>
  </div>
</div>"""
    js = ['const tl = gsap.timeline({ paused: true });',
          'tl.fromTo("#ou-q", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, 0.05);',
          'tl.fromTo("#ou-s", { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(2)" }, 0.45);',
          'tl.fromTo("#ou-t", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.4 }, 0.95);',
          'tl.fromTo("#ou-c", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.45, ease: "back.out(1.8)" }, 1.5);',
          'window.__timelines["outro"] = tl;']
    return "outro", wrap("outro", body, js)


def audio_tags():
    tags, n = [], 0

    def add(name, t, vol):
        nonlocal n
        n += 1
        tags.append(f'<audio id="a{n:03d}" class="clip" src="assets/sfx/{name}.wav" data-start="{t:.3f}" '
                    f'data-duration="{DUR[name]:.3f}" data-track-index="{2 + (n % 3)}" data-volume="{vol}"></audio>')

    add("pop", 0.33, 0.9)
    add("whoosh", 0.55, 0.8)
    for i in range(len(QUESTIONS)):
        s = INTRO + SCENE * i
        add("whoosh", s, 0.8)
        for k in range(TIMER):
            name = "tick_hi" if k >= TIMER - 3 else ("tick" if k % 2 == 0 else "tock")
            add(name, s + T0 + k, 1.0)
        add("timeup", s + TUP, 0.9)
        add("correct", s + TREV - 0.2, 1.0)
    o = INTRO + SCENE * len(QUESTIONS)
    add("whoosh", o, 0.8)
    add("pop", o + 0.45, 0.9)
    add("pop", o + 1.5, 0.9)
    return tags


def index_html(scenes):
    hosts = []
    t = 0.0
    for sid, dur in scenes:
        hosts.append(f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
                     f'data-start="{t:.2f}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" '
                     f'data-width="{W}" data-height="{H}"></div>')
        t += dur
    b = BRAND
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:{b['bg']}; }}
#root {{ width:100%; height:100%; position:relative; font-family:Inter, sans-serif; }}
#bg {{ position:absolute; inset:0; background:
  radial-gradient(900px 700px at 105% -5%, rgba(8,127,120,0.16), transparent 60%),
  radial-gradient(800px 700px at -10% 105%, rgba(8,127,120,0.10), transparent 60%),
  linear-gradient(180deg, {b['bg']} 0%, #EEF4F3 100%); }}
#grid {{ position:absolute; inset:0; opacity:0.5;
  background-image: radial-gradient(rgba(8,127,120,0.18) 1.5px, transparent 1.6px); background-size:36px 36px; }}
#brand {{ position:absolute; left:124px; right:124px; top:214px; display:flex; justify-content:space-between; align-items:center; }}
#brand .nm {{ font-size:32px; font-weight:900; color:{b['primary']}; letter-spacing:-0.01em; }}
#brand .dm {{ font-size:28px; color:{b['muted']}; margin-top:2px; }}
#brand .chip {{ font-size:28px; font-weight:700; color:{b['primary_dark']}; background:{b['primary_soft']};
  padding:10px 20px; border-radius:999px; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
  <div id="bg"></div>
  <div id="grid"></div>
  <div id="brand" data-layout-allow-safe-zone><div><div class="nm">Tutorat Santé Algérie</div><div class="dm">tutoratsantealgerie.com</div></div>
    <div class="chip">QCM · Médecine 1re année</div></div>
  {chr(10).join('  ' + h for h in hosts)}
  {chr(10).join('  ' + a for a in audio_tags())}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""


def main():
    (Q / "compositions").mkdir(exist_ok=True)
    scenes = []
    sid, src = scene_intro()
    (Q / "compositions" / f"{sid}.html").write_text(src, encoding="utf-8")
    scenes.append((sid, INTRO))
    for i, q in enumerate(QUESTIONS):
        sid, src = scene_question(i, q)
        (Q / "compositions" / f"{sid}.html").write_text(src, encoding="utf-8")
        scenes.append((sid, SCENE))
    sid, src = scene_outro()
    (Q / "compositions" / f"{sid}.html").write_text(src, encoding="utf-8")
    scenes.append((sid, OUTRO))
    (Q / "index.html").write_text(index_html(scenes), encoding="utf-8")
    meta = json.loads((Q / "meta.json").read_text(encoding="utf-8")) if (Q / "meta.json").exists() else {}
    print("scenes:", len(scenes), "total:", TOTAL, "s")


if __name__ == "__main__":
    main()
