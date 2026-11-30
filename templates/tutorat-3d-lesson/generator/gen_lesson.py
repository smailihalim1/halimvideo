"""CPR lesson (Tutorat Santé Algérie), look A · 3D clay on light grey.

One composition: Three.js canvas (clay hero objects, drawn from time in hf-seek) + HTML/SVG flat assets, titles and
captions animated by one GSAP timeline. Times are on the cut voice (0-52.98 kept, 64.95-72.28 moved to 52.98).
Captions: the user's SRT, French runs and Darija runs shown separately, chunks of <= 4 words, word-by-word slide up.
"""
import html, json, re, subprocess
from pathlib import Path
import os, sys

APP = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LESSON_APP", "."))  # HyperFrames project dir
CUT_FROM, CUT_TO, BREATH = 53.07, 64.92, 0.15
SHIFT = CUT_TO - CUT_FROM - BREATH
VOICE_LEN = 60.58
TOTAL = 61.55
W, H = 1080, 1920


def m(t):  # original audio time -> cut timeline
    return t if t <= CUT_FROM + 1e-6 else t - SHIFT


SRT = [  # (start, end, text) from the user's script (original audio times); line 24 is the replaced take
    (0.65, 2.65, "إذا شفت واحد طاح قدامك، واش دير؟"),
    (2.95, 5.55, "أول حاجة، اهضر معاه وبوجيه"),
    (5.80, 6.85, "من كتافه، وتقول له:"),
    (6.85, 9.26, "موسيو راك تسمعني؟ موسيو راك تسمعني؟"),
    (9.60, 11.25, "ما يجاوبش، ما يحلش عينيه،"),
    (11.72, 14.32, "هادي يقولولها pas de réaction."),
    (14.70, 16.10, "عيّط بصوت عالي،"),
    (16.76, 18.10, "Il faut appeler de l'aide،"),
    (18.10, 19.72, "تسمى يليق تعيّط لهم يعاونوك."),
    (20.22, 22.52, "من بعد، il faut libérer les voies aériennes."),
    (23.00, 23.68, "كيفاش دير؟"),
    (24.00, 26.66, "ميّل راسه وطلّع le menton تاعه."),
    (27.25, 28.90, "شوف إذا راه يتنفس،"),
    (29.47, 32.13, "إذا la respiration راها anormale،"),
    (32.53, 33.52, "وإذا ما يتنفسش،"),
    (33.85, 36.37, "هنا راك قدام un arrêt cardiaque."),
    (36.66, 39.85, "قول لواحد يجيب le défibrillateur semi-automatique،"),
    (39.85, 42.15, "وعيّط لـ le 14 اللي هو le numéro"),
    (42.51, 44.34, "تاع la protection civile."),
    (44.74, 46.86, "وأنت ابدا دركا 30 compressions،"),
    (47.17, 49.80, "la réanimation cardio-pulmonaire"),
    (49.80, 51.20, "avec 2 insufflations،"),
    (51.20, 53.07, "وما تحبسش حتى يوصل"),
    (64.98, 67.17, "Le défibrillateur semi-automatique."),
    (67.72, 70.89, "هاد الثواني يقدو يسلكو حياة تاع واحد."),
]
KEY = {"pas de réaction": "k", "l'aide": "k", "aériennes": "k", "voies": "k", "menton": "k", "يتنفس": "k", "يتنفسش": "k",
       "anormale": "r", "arrêt": "r", "cardiaque": "r", "défibrillateur": "k", "14": "k", "compressions": "k",
       "insufflations": "k", "30": "k", "2": "k", "تحبسش": "k", "حياة": "k", "عيّط": "k", "réaction": "k", "pas": "k", "de": None}
LATIN = re.compile(r"[A-Za-zÀ-ÿ]")


def tokens(text):
    t = text.replace("،", " ").replace("؟", "؟ ").replace(":", " ").replace(".", " ").replace(",", " ")
    return [w for w in t.split() if w]


def lang(w):
    if LATIN.search(w): return "fr"
    if re.fullmatch(r"\d+", w): return None
    return "ar"


def chunks():
    out = []
    for s, e, text in SRT:
        if 52.99 < s < 64.0:
            continue
        s, e = m(s), m(e)
        toks = tokens(text)
        langs = [lang(w) for w in toks]
        for i, l in enumerate(langs):  # numbers join the French word after them, else the run before
            if l is None:
                nxt = next((x for x in langs[i + 1:] if x), None)
                langs[i] = "fr" if nxt == "fr" or (i and langs[i - 1] == "fr") else "ar"
        runs, cur = [], []
        for w, l in zip(toks, langs):
            if cur and cur[-1][1] != l:
                runs.append(cur); cur = []
            cur.append((w, l))
        if cur: runs.append(cur)
        weights = [len(w) + 3 for w in toks]
        tot = sum(weights); acc = 0; times = []
        for wt in weights:
            times.append(s + (e - s) * acc / tot); acc += wt
        k = 0
        for run in runs:
            n = len(run); groups = []
            if n <= 4: groups = [run]
            else:
                g = -(-n // 4); size = -(-n // g)
                groups = [run[i:i + size] for i in range(0, n, size)]
            for gr in groups:
                ws = [{"w": w, "t": round(times[k + j], 2)} for j, (w, _) in enumerate(gr)]
                out.append({"lang": gr[0][1], "words": ws, "start": ws[0]["t"]})
                k += len(gr)
    for i, c in enumerate(out):
        nxt = out[i + 1]["start"] if i + 1 < len(out) else TOTAL - 0.4
        c["end"] = round(min(nxt - 0.06, c["words"][-1]["t"] + 1.6), 2)
    return out


# ---------------- beats (cut timeline) ----------------
BEATS = [  # id, start, chip, title html, chip colour
    ("b0", 0.00, "Premiers secours", "5 gestes qui<br>sauvent une vie", "teal"),
    ("b1", 2.95, "Étape 01 / 05", "Pas de<br>réaction", "teal"),
    ("b2", 14.70, "Étape 02 / 05", "Appeler<br>à l'aide", "teal"),
    ("b3", 20.22, "Étape 03 / 05", "Libérer les voies<br>aériennes", "teal"),
    ("b4", 29.47, "Alerte", "Respiration<br><span class='r'>anormale ?</span>", "red"),
    ("b4b", 33.85, "Alerte", "Arrêt<br><span class='r'>cardiaque</span>", "red"),
    ("b5", 36.66, "Étape 04 / 05", "DSA +<br>appeler le 14", "teal"),
    ("b6", 44.74, "Étape 05 / 05", "RCP<br><span class='t'>30 : 2</span>", "teal"),
    ("b7", 51.20, "Important", "Ne vous<br>arrêtez pas", "teal"),
    ("b8", m(67.72), "Tutorat Santé Algérie", "Chaque seconde<br>compte", "teal"),
]
STEP_OF = {"b1": 1, "b2": 2, "b3": 3, "b4": 3, "b4b": 3, "b5": 4, "b6": 5, "b7": 5, "b8": 5}

HB = [29.60 + 1.485 * k for k in range(4)]   # heartbeat audio beats
FLAT = 35.10
PRESS0, PRESS_DT, PRESS_N = 44.95, 0.545, 11

# 3D objects: id -> (in, out)
OBJ = {"person": (0.15, 14.55), "mega": (14.80, 20.10), "lungs": (27.25, 29.35), "heart": (29.50, 36.50),
       "dsa": (36.70, 44.60), "phone": (39.85, 44.60), "chest": (44.80, 51.05), "dsa2": (53.28, 55.85), "heart2": (56.05, TOTAL)}

e = html.escape


def css():
    return """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#F4F4F5}
@font-face{font-family:'Plex Arabic';src:url('assets/fonts/IBMPlexSansArabic-Bold.ttf');font-weight:700}
#root{position:relative;width:100%;height:100%;font-family:Inter,sans-serif;color:#1B1C1F;overflow:hidden}
#bg{position:absolute;inset:0;background:radial-gradient(1000px 760px at 50% 44%,#FFFFFF 0%,rgba(255,255,255,0) 72%),#F4F4F5}
#grid{position:absolute;inset:0;opacity:.5;background-image:radial-gradient(rgba(8,127,120,.15) 1.6px,transparent 1.7px);background-size:40px 40px}
#redglow{position:absolute;inset:0;opacity:0;background:radial-gradient(1300px 1100px at 50% 45%,transparent 55%,rgba(220,38,38,.22) 100%)}
#gl{position:absolute;left:0;top:0;width:1080px;height:1920px}
#top{position:absolute;left:96px;width:840px;top:196px}
.chip{position:absolute;left:0;top:0;font-size:28px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;padding:10px 22px;border-radius:999px;white-space:nowrap}
.chip.teal{color:#065650;background:#E3F1F0}.chip.red{color:#fff;background:#DC2626}
#segs{position:absolute;right:0;top:20px;display:flex;gap:8px}
.seg{width:58px;height:10px;border-radius:5px;background:#DADDE1}
.seg i{display:block;height:100%;width:100%;border-radius:5px;background:#087F78;transform-origin:0 50%}
.title{position:absolute;left:0;top:76px;width:840px;font-size:92px;font-weight:900;line-height:1.0;letter-spacing:-.035em}
.title .r{color:#DC2626}.title .t{color:#087F78}
/* flat assets */
.fa{position:absolute}
.pill{position:absolute;font-size:30px;font-weight:700;padding:12px 24px;border-radius:999px;white-space:nowrap}
.pill.teal{background:#087F78;color:#fff}.pill.soft{background:#fff;color:#065650;box-shadow:0 10px 24px rgba(27,28,31,.08),0 0 0 2px #E3F1F0}
.pill.red{background:#DC2626;color:#fff}.pill.ink{background:#1B1C1F;color:#fff}
.bubble{position:absolute;background:#fff;border-radius:28px;padding:22px 28px;box-shadow:0 16px 40px rgba(27,28,31,.10),0 0 0 2px #E3F1F0}
.bubble .fr{font-size:34px;font-weight:800;color:#087F78}
.bubble .ar{font-family:'Plex Arabic',sans-serif;font-size:40px;font-weight:700;direction:rtl;text-align:right;margin-top:4px}
.icon{position:absolute;width:150px;height:150px;border-radius:40px;background:#fff;box-shadow:0 14px 34px rgba(27,28,31,.09),0 0 0 2px #E3F1F0;display:flex;align-items:center;justify-content:center}
.count{position:absolute;text-align:center}
.count b{display:block;font-size:170px;font-weight:900;color:#087F78;line-height:.9;letter-spacing:-.04em}
.count span{display:block;font-size:30px;font-weight:700;color:#6B6F76;margin-top:6px}
/* captions */
.cap{position:absolute;left:96px;width:840px;top:1172px;display:flex;flex-wrap:wrap;justify-content:center;gap:0 18px;line-height:1.15}
.cap.ar{direction:rtl;font-family:'Plex Arabic',sans-serif;font-weight:700;font-size:70px}
.cap.fr{font-family:Inter,sans-serif;font-weight:900;font-size:64px;letter-spacing:-.02em}
.cap .w{display:inline-block}
.cap .k{color:#087F78}.cap .r{color:#DC2626}
"""


def svg_icon(kind):
    if kind == "eye":
        return ('<svg width="96" height="96" viewBox="0 0 96 96" fill="none" stroke="#1B1C1F" stroke-width="7" stroke-linecap="round">'
                '<path d="M12 44c10 14 22 20 36 20s26-6 36-20"/><path d="M26 58l-7 10M40 63l-3 12M56 63l3 12M70 58l7 10"/></svg>')
    if kind == "check":
        return ('<svg width="80" height="80" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" '
                'stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>')
    if kind == "person":
        return ('<svg width="110" height="130" viewBox="0 0 110 130"><circle cx="55" cy="34" r="24" fill="#087F78"/>'
                '<path d="M12 126c0-30 19-50 43-50s43 20 43 50z" fill="#087F78"/></svg>')
    return ""


def flat_assets():
    """Every flat asset with its id; positions on the layout grid (x 96-936, hero zone y 560-1100)."""
    a = []
    # b0 alert rings + "!" badge (centre of hero 540,860)
    a.append('<svg id="rings" class="fa" style="left:140px;top:460px;width:800px;height:800px" viewBox="0 0 800 800" data-layout-ignore>'
             + "".join(f'<circle id="ring{i}" cx="400" cy="400" r="{180 + 90 * i}" fill="none" stroke="#DC2626" stroke-width="6" opacity="0"/>' for i in range(3))
             + "</svg>")
    a.append('<div id="bang" class="icon" style="left:740px;top:560px;width:120px;height:120px;border-radius:60px;background:#DC2626;opacity:0">'
             '<span style="color:#fff;font-size:76px;font-weight:900">!</span></div>')
    # b1 taps, bubble, eye, X
    a.append('<svg id="taps" class="fa" style="left:0;top:0;width:1080px;height:1920px" viewBox="0 0 1080 1920" data-layout-ignore>'
             '<g id="tapL"><circle cx="0" cy="0" r="26" fill="#087F78" opacity=".9"/><circle id="tapLr" cx="0" cy="0" r="48" fill="none" stroke="#087F78" stroke-width="5"/></g>'
             '<g id="tapR"><circle cx="0" cy="0" r="26" fill="#087F78" opacity=".9"/><circle id="tapRr" cx="0" cy="0" r="48" fill="none" stroke="#087F78" stroke-width="5"/></g></svg>')
    a.append('<div id="bubble" class="bubble" style="left:470px;top:560px;width:466px;opacity:0"><div class="fr">Monsieur,</div>'
             '<div class="ar">راك تسمعني؟</div></div>')
    a.append(f'<div id="eye" class="icon" style="left:96px;top:580px;opacity:0">{svg_icon("eye")}</div>')
    a.append('<div id="eyepill" class="pill soft" style="left:96px;top:752px;opacity:0;font-size:28px">Yeux fermés</div>')
    a.append('<div id="xchip" class="pill red" style="left:316px;top:1060px;width:448px;text-align:center;opacity:0">✕ Pas de réaction</div>')
    # b2 sound arcs + people
    a.append('<svg id="arcs" class="fa" style="left:620px;top:600px;width:316px;height:420px" viewBox="0 0 316 420" data-layout-ignore>'
             + "".join(f'<path id="arc{i}" d="M{40 + 70 * i} {130 - 40 * i} Q{110 + 90 * i} 210 {40 + 70 * i} {290 + 40 * i}" fill="none" stroke="#087F78" '
                       f'stroke-width="10" stroke-linecap="round" opacity="0"/>' for i in range(3)) + "</svg>")
    for i, x in enumerate((300, 485, 670)):
        a.append(f'<div id="pp{i}" class="fa" style="left:{x}px;top:1030px;opacity:0">{svg_icon("person")}</div>')
    # b3 head-tilt diagram (left half) + airway
    a.append('''<svg id="headdia" class="fa" style="left:96px;top:560px;width:460px;height:520px;opacity:0" viewBox="0 0 460 520" data-layout-ignore>
  <rect x="10" y="10" width="440" height="500" rx="40" fill="#fff"/><rect x="10" y="10" width="440" height="500" rx="40" fill="none" stroke="#E3F1F0" stroke-width="3"/>
  <line x1="60" y1="430" x2="400" y2="430" stroke="#DADDE1" stroke-width="6" stroke-linecap="round"/>
  <g id="headg">
    <path d="M150 400 C 150 330 150 300 170 270 C 140 250 120 210 125 170 C 132 110 180 80 235 82 C 300 85 340 130 338 190 C 337 215 350 225 362 245 C 368 256 358 262 346 262 L 342 285 C 340 300 325 305 305 303 L 280 300 C 278 330 280 370 284 400 Z" fill="#F2C9A8" stroke="#1B1C1F" stroke-width="5" stroke-linejoin="round"/>
    <path id="airway" d="M300 250 C 280 260 255 270 240 300 C 230 330 228 370 228 400" fill="none" stroke="#DC2626" stroke-width="12" stroke-linecap="round"/>
  </g>
  <path id="chinarrow" d="M372 300 C 400 260 398 210 372 175" fill="none" stroke="#087F78" stroke-width="9" stroke-linecap="round" opacity="0"/>
  <path id="chinhead" d="M352 186 L 372 170 L 386 194" fill="none" stroke="#087F78" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>
</svg>''')
    a.append('<div id="tiltpill" class="pill teal" style="left:126px;top:1100px;opacity:0;font-size:28px">Tête en arrière · menton levé</div>')
    a.append('<div id="breathpill" class="pill soft" style="left:716px;top:1100px;opacity:0;font-size:28px">Il respire ?</div>')
    # b4 ECG + vitals
    a.append('<svg id="ecg" class="fa" style="left:96px;top:1020px;width:840px;height:120px" viewBox="0 0 840 120" data-layout-ignore>'
             '<path id="ecgp" d="" fill="none" stroke="#087F78" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    a.append('<div id="vit" class="pill soft" style="left:716px;top:580px;opacity:0;font-size:30px">♥ <span id="bpm">72</span> bpm</div>')
    # b5 labels + phone rings
    a.append('<div id="dsapill" class="pill teal" style="left:96px;top:1030px;opacity:0;font-size:28px">Défibrillateur semi-automatique</div>')
    a.append('<div id="civpill" class="pill red" style="right:144px;top:1098px;opacity:0;font-size:28px">14 · Protection civile</div>')
    a.append('<svg id="callrings" class="fa" style="left:620px;top:560px;width:316px;height:460px" viewBox="0 0 316 460" data-layout-ignore>'
             + "".join(f'<circle id="cr{i}" cx="158" cy="230" r="{120 + 30 * i}" fill="none" stroke="#DC2626" stroke-width="5" opacity="0"/>' for i in range(3))
             + "</svg>")
    # b6 counter + rhythm bar
    a.append('<div id="cnt30" class="count" style="left:676px;top:600px;width:260px;opacity:0"><b>30</b><span>compressions</span></div>')
    a.append('<div id="cnt2" class="count" style="left:676px;top:860px;width:260px;opacity:0"><b>2</b><span>insufflations</span></div>')
    a.append('<svg id="bar" class="fa" style="left:96px;top:1085px;width:840px;height:40px;opacity:0" viewBox="0 0 840 40" data-layout-ignore>'
             '<rect x="0" y="14" width="840" height="12" rx="6" fill="#DADDE1"/><rect id="barfill" x="0" y="14" width="840" height="12" rx="6" fill="#087F78" transform="scale(0 1)"/></svg>')
    # b7 loop + recap
    a.append('<svg id="loop" class="fa" style="left:280px;top:560px;width:520px;height:520px;opacity:0" viewBox="0 0 600 600" data-layout-ignore>'
             '<g id="loopg"><path d="M300 40 A 260 260 0 1 1 72 175" fill="none" stroke="#087F78" stroke-width="12" stroke-linecap="round" stroke-dasharray="26 22"/>'
             '<polygon points="86,154 89,186 55,168" fill="#087F78"/></g></svg>')
    recap = ["Réaction", "Aide", "Voies", "DSA · 14", "RCP"]
    for i, r in enumerate(recap):
        a.append(f'<div id="rc{i}" class="pill soft" style="left:{96 + i * 170}px;top:1080px;width:158px;text-align:center;padding:10px 6px;font-size:24px;opacity:0">'
                 f'<span style="color:#087F78">0{i + 1}</span> {e(r)}</div>')
    # b8 check badge + url
    a.append(f'<div id="okbadge" class="icon" style="left:700px;top:600px;width:130px;height:130px;border-radius:65px;background:#16A34A;opacity:0">{svg_icon("check")}</div>')
    a.append('<div id="url" class="pill teal" style="left:310px;top:1080px;width:460px;text-align:center;opacity:0">tutoratsantealgerie.com</div>')
    return "\n  ".join(a)


def ecg_path(t_draw_end=None):
    return ""


def gsap_js(caps):
    L = ['const tl = gsap.timeline({ paused: true });', 'const Y = (s) => s;']
    a = L.append
    # titles + chips
    prev = None
    for i, (bid, t, chip, title, col) in enumerate(BEATS):
        if prev:
            a(f'tl.to(["#ch_{prev}", "#ti_{prev}"], {{ opacity: 0, y: -40, filter: "blur(10px)", duration: 0.22, ease: "power2.in" }}, {t - 0.22:.2f});')
        if i == 0:
            a(f'tl.fromTo("#ti_{bid}", {{ opacity: 1, y: 0 }}, {{ opacity: 1, y: 0, duration: 0.01 }}, 0);')
        else:
            a(f'tl.fromTo("#ch_{bid}", {{ opacity: 0, y: 30, filter: "blur(10px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.3, ease: "power3.out" }}, {t:.2f});')
            a(f'tl.fromTo("#ti_{bid}", {{ opacity: 0, y: 46, filter: "blur(14px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.38, ease: "power3.out" }}, {t + 0.06:.2f});')
        prev = bid
    # progress segments
    for st, t in ((1, 2.95), (2, 14.70), (3, 20.22), (4, 36.66), (5, 44.74)):
        a(f'tl.fromTo("#sg{st}", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "power2.out" }}, {t + 0.1:.2f});')
    a('tl.fromTo("#segs", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 2.95);')
    # captions word by word
    for i, c in enumerate(caps):
        for j, w in enumerate(c["words"]):
            a(f'tl.fromTo("#c{i}w{j}", {{ opacity: 0, y: 44, filter: "blur(10px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.24, ease: "power3.out" }}, {w["t"]:.2f});')
        a(f'tl.to("#c{i}", {{ opacity: 0, y: -36, filter: "blur(8px)", duration: 0.12, ease: "power2.in" }}, {c["end"] - 0.12:.2f});')

    def pop(sel, t, out=None, fromY=30, sc=0.7):
        a(f'tl.fromTo("{sel}", {{ opacity: 0, y: {fromY}, scale: {sc} }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "back.out(1.8)" }}, {t:.2f});')
        if out is not None:
            a(f'tl.to("{sel}", {{ opacity: 0, scale: 0.85, duration: 0.25, ease: "power2.in" }}, {out:.2f});')
    # b0
    for i in range(3):
        a(f'tl.fromTo("#ring{i}", {{ opacity: 0.0, scale: 0.6, transformOrigin: "400px 400px" }}, {{ keyframes: [{{ opacity: 0.55, scale: 0.85 }}, {{ opacity: 0, scale: 1.15 }}], duration: 1.4, repeat: 0, ease: "none" }}, {0.25 + 0.35 * i:.2f});')
    pop("#bang", 0.9, 2.7)
    # b1
    for side, t0 in (("L", 3.35), ("R", 3.55)):
        a(f'tl.fromTo("#tap{side}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, {t0:.2f});')
        a(f'tl.fromTo("#tap{side}r", {{ scale: 0.5, opacity: 1, transformOrigin: "50% 50%" }}, {{ scale: 1.5, opacity: 0, duration: 0.6, repeat: 3, ease: "power2.out" }}, {t0:.2f});')
        a(f'tl.to("#tap{side}", {{ opacity: 0, duration: 0.25 }}, 6.6);')
    pop("#bubble", 6.85, 11.5, fromY=40)
    pop("#eye", 9.6, 14.45); pop("#eyepill", 9.8, 14.45)
    pop("#xchip", 13.2, 14.45, fromY=40, sc=0.6)
    # b2
    for i in range(3):
        a(f'tl.fromTo("#arc{i}", {{ opacity: 0, x: -20 }}, {{ keyframes: [{{ opacity: 1, x: 0 }}, {{ opacity: 0, x: 30 }}], duration: 0.9, repeat: 4, ease: "none" }}, {15.0 + 0.22 * i:.2f});')
    for i in range(3):
        pop(f"#pp{i}", 18.15 + 0.15 * i, 20.0)
    # b3
    pop("#headdia", 20.35, 29.3, fromY=40, sc=0.9)
    a('tl.fromTo("#headg", { rotation: 0, svgOrigin: "215 400" }, { rotation: -16, svgOrigin: "215 400", duration: 1.1, ease: "power2.inOut" }, 24.1);')
    a('tl.fromTo(["#chinarrow", "#chinhead"], { opacity: 0 }, { opacity: 1, duration: 0.3 }, 24.9);')
    a('tl.to("#airway", { stroke: "#087F78", duration: 0.4 }, 25.6);')
    pop("#tiltpill", 24.6, 29.3)
    a('tl.fromTo(["#headdia", "#tiltpill"], { x: 214 }, { x: 214, duration: 0.01 }, 20.3);')
    a('tl.to(["#headdia", "#tiltpill"], { x: 0, duration: 0.55, ease: "power3.inOut" }, 26.85);')
    pop("#breathpill", 27.4, 29.3)
    # b4 ECG + vitals + red glow
    a('tl.fromTo("#ecg", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 29.5);')
    a('tl.to("#ecg", { opacity: 0, duration: 0.3 }, 36.45);')
    pop("#vit", 29.7, 36.45)
    a(f'tl.to("#ecgp", {{ stroke: "#DC2626", duration: 0.2 }}, {FLAT:.2f});')
    a(f'tl.to("#vit", {{ backgroundColor: "#DC2626", color: "#FFFFFF", duration: 0.2 }}, {FLAT:.2f});')
    a(f'tl.fromTo("#redglow", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5 }}, {FLAT:.2f});')
    a('tl.to("#redglow", { opacity: 0, duration: 0.5 }, 36.4);')
    # b5
    pop("#dsapill", 37.1, 44.55); pop("#civpill", 42.55, 44.55)
    for i in range(3):
        a(f'tl.fromTo("#cr{i}", {{ opacity: 0, scale: 0.7, transformOrigin: "158px 230px" }}, {{ keyframes: [{{ opacity: 0.7, scale: 0.9 }}, {{ opacity: 0, scale: 1.2 }}], duration: 1.0, repeat: 2, ease: "none" }}, {40.35 + 0.25 * i:.2f});')
    # b6
    pop("#cnt30", 45.75, 51.0, fromY=50, sc=0.5)
    pop("#cnt2", 49.85, 51.0, fromY=50, sc=0.5)
    a('tl.fromTo("#bar", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 44.9);')
    a(f'tl.to("#barfill", {{ scaleX: 1, duration: {PRESS_DT * PRESS_N:.2f}, ease: "none" }}, {PRESS0:.2f});')
    a('tl.to("#bar", { opacity: 0, duration: 0.25 }, 51.0);')
    # b7
    a('tl.fromTo("#loop", { opacity: 0, scale: 0.85, transformOrigin: "50% 50%" }, { opacity: 1, scale: 1, duration: 0.45, ease: "power3.out" }, 51.3);')
    a('tl.fromTo("#loopg", { rotation: 0, svgOrigin: "300 300" }, { rotation: 300, svgOrigin: "300 300", duration: 4.2, ease: "none" }, 51.3);')
    a('tl.to("#loop", { opacity: 0, duration: 0.3 }, 55.75);')
    for i in range(5):
        pop(f"#rc{i}", 51.45 + 0.12 * i, 55.75, fromY=24)
    # b8
    pop("#okbadge", 56.55, None, sc=0.4)
    pop("#url", 56.85, None, fromY=30)
    a('window.__timelines["main"] = tl;')
    return "\n".join(L)


THREE_JS = r"""
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
const P = __PARAMS__;
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(1080, 1920, false); renderer.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(30, 1080 / 1920, 0.1, 100); camera.position.set(0, 0.2, 16); camera.lookAt(0, 0.2, 0);
scene.add(new THREE.HemisphereLight(0xFFFFFF, 0xCFE7E4, 1.15));
const key = new THREE.DirectionalLight(0xFFF4E6, 2.2); key.position.set(4, 8, 7); scene.add(key);
const rim = new THREE.DirectionalLight(0x9FE1CB, 0.8); rim.position.set(-6, 3, -4); scene.add(rim);
const clay = (hex, r = 0.5, cc = 0.35) => new THREE.MeshPhysicalMaterial({ color: hex, roughness: r, clearcoat: cc, clearcoatRoughness: 0.4 });
const M = { teal: clay(0x087F78), tealD: clay(0x065650), skin: clay(0xE9B48F, 0.55, 0.2), shirt: clay(0x0E9F94), pants: clay(0x4A5563, 0.6, 0.1),
  shoe: clay(0x2A2D34), hair: clay(0x3B2A22, 0.6, 0.1), red: clay(0xE5484D, 0.35, 0.6), white: clay(0xF7F7F7, 0.45, 0.3), yellow: clay(0xFFD43B),
  pink: clay(0xF29A9A, 0.5, 0.3), pinkD: clay(0xE07B85, 0.5, 0.3), grey: clay(0x2A2D34, 0.35), floor: clay(0xE3F1F0, 0.8, 0.0) };
// soft contact shadow sprite
const sc = document.createElement("canvas"); sc.width = sc.height = 128; const sg = sc.getContext("2d");
const gr = sg.createRadialGradient(64, 64, 4, 64, 64, 64); gr.addColorStop(0, "rgba(27,28,31,0.30)"); gr.addColorStop(1, "rgba(27,28,31,0)");
sg.fillStyle = gr; sg.fillRect(0, 0, 128, 128);
const shTex = new THREE.CanvasTexture(sc);
function shadow(w, d) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: shTex, transparent: true, depthWrite: false })); m.rotation.x = -Math.PI / 2; return m; }
const mesh = (g, m, p) => { const x = new THREE.Mesh(g, m); p.add(x); return x; };
const cap = (r, l) => new THREE.CapsuleGeometry(r, l, 8, 16);
const objs = {};
function group(id, x, y, z) { const g = new THREE.Group(); g.position.set(x, y, z); g.userData.base = new THREE.Vector3(x, y, z); scene.add(g); objs[id] = g; return g; }
// person lying (seen 3/4 from above)
{ const g = group("person", -0.3, 0.3, 0); const b = new THREE.Group(); b.rotation.set(0.55, -0.25, 0); g.add(b); g.userData.noSway = true;
  g.userData.anchors = [["tapL", new THREE.Vector3(-0.95, 0.3, -0.42), b], ["tapR", new THREE.Vector3(-0.95, 0.3, 0.42), b]];
  const s = shadow(5.2, 2.2); s.position.y = -0.42; b.add(s);
  const torso = mesh(new RoundedBoxGeometry(1.7, 0.55, 0.95, 6, 0.24), M.shirt, b); torso.position.set(-0.2, 0, 0);
  const head = mesh(new THREE.SphereGeometry(0.4, 32, 24), M.skin, b); head.position.set(-1.45, 0.1, 0);
  const hair = mesh(new THREE.SphereGeometry(0.42, 32, 24, 0, Math.PI * 2, 0, Math.PI / 2.2), M.hair, b); hair.position.set(-1.5, 0.12, 0); hair.rotation.z = Math.PI / 2;
  for (const zz of [-0.25, 0.25]) { const l = mesh(cap(0.2, 1.4), M.pants, b); l.rotation.z = Math.PI / 2; l.position.set(1.45, -0.05, zz);
    const sh = mesh(new RoundedBoxGeometry(0.32, 0.36, 0.26, 4, 0.1), M.shoe, b); sh.position.set(2.35, 0.02, zz); }
  for (const zz of [-0.62, 0.62]) { const ar = mesh(cap(0.14, 1.3), M.skin, b); ar.rotation.z = Math.PI / 2; ar.position.set(-0.1, -0.05, zz); }
  g.userData.scale = 0.95; }
// megaphone
{ const g = group("mega", -0.45, 0.95, 0); const b = new THREE.Group(); b.rotation.set(0.15, 0.55, -0.12); g.add(b);
  const cone = mesh(new THREE.CylinderGeometry(0.32, 1.0, 1.7, 48, 1, false), M.teal, b); cone.rotation.z = -Math.PI / 2; cone.position.x = 0.4;
  const rimg = mesh(new THREE.TorusGeometry(1.0, 0.09, 16, 64), M.white, b); rimg.rotation.y = Math.PI / 2; rimg.position.x = 1.25;
  const bodyc = mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.9, 32), M.white, b); bodyc.rotation.z = -Math.PI / 2; bodyc.position.x = -0.85;
  const hdl = mesh(new RoundedBoxGeometry(0.32, 0.9, 0.32, 4, 0.12), M.grey, b); hdl.position.set(-0.75, -0.6, 0); hdl.rotation.z = 0.25;
  const s = shadow(3.6, 1.6); s.position.y = -1.25; g.add(s); g.userData.scale = 0.78; }
// lungs
{ const g = group("lungs", 1.3, 0.6, 0); const b = new THREE.Group(); g.add(b); g.userData.breath = true;
  for (const sx of [-1, 1]) { const l = mesh(new THREE.SphereGeometry(0.62, 40, 32), sx < 0 ? M.pink : M.pinkD, b); l.scale.set(0.95, 1.55, 0.7); l.position.set(sx * 0.66, -0.25, 0); }
  const tr = mesh(new THREE.CylinderGeometry(0.13, 0.13, 1.0, 24), M.white, b); tr.position.set(0, 0.95, 0.05);
  for (const sx of [-1, 1]) { const br = mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.6, 20), M.white, b); br.position.set(sx * 0.24, 0.38, 0.12); br.rotation.z = sx * 0.75; }
  const s = shadow(3, 1.2); s.position.y = -1.4; g.add(s); g.userData.scale = 0.58; }
// heart (clay)
function heartGeo() { const hs = new THREE.Shape(); hs.moveTo(0, -1.1);
  hs.bezierCurveTo(-0.2, -0.9, -1.25, -0.25, -1.25, 0.35); hs.bezierCurveTo(-1.25, 0.95, -0.55, 1.2, 0, 0.65);
  hs.bezierCurveTo(0.55, 1.2, 1.25, 0.95, 1.25, 0.35); hs.bezierCurveTo(1.25, -0.25, 0.2, -0.9, 0, -1.1);
  const g = new THREE.ExtrudeGeometry(hs, { depth: 0.55, bevelEnabled: true, bevelThickness: 0.28, bevelSize: 0.22, bevelSegments: 10, curveSegments: 40 }); g.center(); return g; }
const HG = heartGeo();
for (const id of ["heart", "heart2"]) { const g = group(id, 0, 0.95, 0); const b = new THREE.Group(); g.add(b);
  const h = mesh(HG, clay(0xE5484D, 0.35, 0.6), b); h.scale.setScalar(0.74); g.userData.heart = h;
  const s = shadow(2.6, 1.0); s.position.y = -1.15; g.add(s); g.userData.scale = 1.0; }
// DSA
function dsa(id, x, y) { const g = group(id, x, y, 0); const b = new THREE.Group(); b.rotation.set(0.1, 0.45, 0); g.add(b);
  mesh(new RoundedBoxGeometry(2.0, 1.5, 0.7, 6, 0.22), M.teal, b);
  const bolt = new THREE.Shape(); bolt.moveTo(0.1, 0.55); bolt.lineTo(-0.28, -0.05); bolt.lineTo(0.0, -0.05); bolt.lineTo(-0.12, -0.55); bolt.lineTo(0.3, 0.08); bolt.lineTo(0.02, 0.08); bolt.lineTo(0.1, 0.55);
  const bm = mesh(new THREE.ExtrudeGeometry(bolt, { depth: 0.08, bevelEnabled: false }), M.yellow, b); bm.position.z = 0.36;
  const hd = mesh(new THREE.TorusGeometry(0.42, 0.09, 12, 32, Math.PI), M.tealD, b); hd.position.y = 0.75;
  const s = shadow(3, 1.2); s.position.y = -0.95; g.add(s); return g; }
dsa("dsa", -1.05, 0.7).userData.scale = 0.9; dsa("dsa2", 0, 0.8).userData.scale = 0.88;
// phone 14
{ const g = group("phone", 1.3, 0.85, 0); const b = new THREE.Group(); b.rotation.set(0.05, -0.4, -0.08); g.add(b);
  mesh(new RoundedBoxGeometry(1.15, 2.2, 0.16, 6, 0.14), M.grey, b);
  const c = document.createElement("canvas"); c.width = 256; c.height = 480; const x = c.getContext("2d");
  x.fillStyle = "#FFFFFF"; x.fillRect(0, 0, 256, 480); x.fillStyle = "#DC2626"; x.font = "900 150px Inter, sans-serif"; x.textAlign = "center"; x.fillText("14", 128, 270);
  x.fillStyle = "#1B1C1F"; x.font = "700 30px Inter, sans-serif"; x.fillText("Protection", 128, 340); x.fillText("civile", 128, 376);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const scr = mesh(new THREE.PlaneGeometry(1.0, 1.95), new THREE.MeshBasicMaterial({ map: t }), b); scr.position.z = 0.085;
  const s = shadow(2.2, 0.9); s.position.y = -1.25; g.add(s); g.userData.scale = 0.95; }
// chest + hands (CPR)
{ const g = group("chest", -0.42, 0.45, 0); const b = new THREE.Group(); b.rotation.set(0.6, -0.25, 0); g.add(b);
  const torso = mesh(new RoundedBoxGeometry(2.4, 0.6, 1.5, 6, 0.26), M.shirt, b); g.userData.torso = torso;
  const head = mesh(new THREE.SphereGeometry(0.42, 32, 24), M.skin, b); head.position.set(-1.65, 0.05, 0);
  const hands = new THREE.Group(); b.add(hands); g.userData.hands = hands;
  const h1 = mesh(new RoundedBoxGeometry(0.62, 0.2, 0.5, 4, 0.09), M.skin, hands); h1.position.set(0.05, 0.42, 0);
  const h2 = mesh(new RoundedBoxGeometry(0.6, 0.2, 0.48, 4, 0.09), M.skin, hands); h2.position.set(0.05, 0.6, 0.02);
  for (const zz of [-0.3, 0.3]) {
    const fore = mesh(cap(0.12, 0.8), M.skin, hands); fore.position.set(0.12, 1.15, zz * 0.75); fore.rotation.set(zz * 0.35, 0, -0.12);
    const up = mesh(cap(0.15, 0.85), M.tealD, hands); up.position.set(0.26, 2.05, zz * 1.15); up.rotation.set(zz * 0.4, 0, -0.18); }
  const s = shadow(4.4, 2.2); s.position.y = -0.4; b.add(s); g.userData.scale = 0.8; }
// ---------- time -> frame
const clamp = (x) => Math.min(1, Math.max(0, x));
const backOut = (x) => { const c1 = 1.70158, c3 = c1 + 1; x = clamp(x); return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const easeIn = (x) => clamp(x) * clamp(x);
function lub(t) { let k = 0; for (const b of P.hb) { const d = t - b; if (d >= 0 && d < 0.6) k = Math.max(k, Math.exp(-Math.pow(d / 0.06, 2)) + 0.6 * Math.exp(-Math.pow((d - 0.22) / 0.06, 2))); } return k; }
function renderAt(t) {
  for (const [id, g] of Object.entries(objs)) {
    const [t0, t1] = P.obj[id]; const base = g.userData.base; const sc0 = g.userData.scale || 1;
    if (t < t0 - 0.01 || t > t1 + 0.35) { g.visible = false; continue; }
    g.visible = true;
    const inn = backOut((t - t0) / 0.55), out = 1 - easeIn((t - t1) / 0.32);
    let s = sc0 * Math.max(0.0001, Math.min(inn, out));
    g.position.set(base.x, base.y + (1 - clamp((t - t0) / 0.55)) * -0.6 + Math.sin(t * 1.3) * 0.05, base.z);
    g.rotation.y = g.userData.noSway ? 0 : Math.sin(t * 0.6 + base.x) * 0.12;
    if (g.userData.breath) g.children[0].scale.setScalar(1 + 0.06 * Math.sin((t - t0) * 2.2));
    if (id === "heart") {
      const stopped = t >= P.flat;
      const k = stopped ? 0 : (t < P.hb[0] ? 0.4 * (0.5 + 0.5 * Math.sin(t * 7)) : lub(t));
      s *= 1 + 0.1 * k;
      g.userData.heart.material.color.setHex(stopped ? 0xB9A2A4 : 0xE5484D);
      g.rotation.y = stopped ? 0 : Math.sin(t * 1.2) * 0.3;
    }
    if (id === "heart2") { s *= 1 + 0.06 * Math.max(0, Math.sin((t - t0) * 7.5)); g.rotation.y = Math.sin(t * 1.0) * 0.35; }
    if (id === "chest") {
      let press = 0; for (let i = 0; i < P.pressN; i++) { const d = t - (P.press0 + i * P.pressDt); if (d >= 0 && d < P.pressDt) press = Math.sin(Math.PI * d / P.pressDt); }
      g.userData.hands.position.y = -0.22 * press; g.userData.torso.scale.y = 1 - 0.1 * press;
    }
    if (id === "dsa2") g.position.x = base.x + (1 - clamp((t - t0) / 0.6)) * 3.5;
    g.scale.setScalar(s);
  }
  renderer.render(scene, camera);
  for (const g of Object.values(objs)) { for (const [id, local, parent] of (g.userData.anchors || [])) {
    const v = local.clone(); parent.updateMatrixWorld(true); parent.localToWorld(v); v.project(camera);
    const el = document.getElementById(id); if (el) el.setAttribute("transform", `translate(${((v.x + 1) / 2 * 1080).toFixed(1)} ${((1 - v.y) / 2 * 1920).toFixed(1)})`); } }
}
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
renderAt(0);
"""

ECG_JS = r"""
(function(){
  const HB = __HB__, FLAT = __FLAT__, T0 = 29.5, PX = 160; // px per second scroll
  const path = document.getElementById("ecgp");
  function y(t){ // ECG value at time t (beats at HB, flat after FLAT)
    if (t >= FLAT) return 60;
    let v = 60; for (const b of HB.concat([HB[0]-1.485, HB[0]-2.97])) { const d = t - b;
      v -= 4*Math.exp(-Math.pow((d+0.12)/0.03,2)) - 46*Math.exp(-Math.pow(d/0.018,2)) + 14*Math.exp(-Math.pow((d-0.04)/0.02,2)); v -= 8*Math.exp(-Math.pow((d-0.3)/0.06,2)); }
    return Math.max(6, Math.min(114, v)); }
  function draw(t){ if (t < T0 || t > 36.8) { path.setAttribute("d",""); return; }
    const pts=[]; const span = 840/PX; for (let i=0;i<=420;i++){ const x=i*2; const tt = t - span + x/PX; if (tt < T0) continue; pts.push((pts.length?"L":"M")+x+" "+y(tt).toFixed(1)); }
    path.setAttribute("d", pts.join(" ")); }
  window.addEventListener("hf-seek", (e)=>draw(e.detail.time)); draw(0);
})();
(function(){ const el=document.getElementById("bpm"); const F=__FLAT__;
  window.addEventListener("hf-seek",(e)=>{ el.textContent = e.detail.time >= F ? "0" : "72"; }); })();
"""


def audio_tags():
    dur = {}
    for f in list((APP / "assets" / "sfx").glob("*.wav")) + list((APP / "assets" / "voice").glob("*.wav")):
        dur[f.stem] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                           capture_output=True, text=True).stdout) - 0.01
    tags, n = [], 0

    def add(name, t, vol, folder="sfx", track=3):
        nonlocal n; n += 1
        tags.append(f'<audio id="a{n:02d}" class="clip" src="assets/{folder}/{name}.wav" data-start="{t:.3f}" data-duration="{dur[name]:.3f}" '
                    f'data-track-index="{track}" data-volume="{vol}"></audio>')
    add("voice", 0.0, 1.0, "voice", 2)
    for _, t, *_ in BEATS[1:]:
        add("click", t, 0.5)
    for t in (0.2, 14.8, 20.35, 27.25, 29.5, 36.7, 39.85, 44.8, 53.28, 56.05):
        add("pop", t, 0.55, track=4)
    for t in (0.9, 6.85, 9.6, 18.15, 18.3, 18.45, 45.75, 49.85, 56.55):
        add("pop", t, 0.35, track=5)
    add("thump", 13.2, 0.6, track=5)
    add("heartbeat4", HB[0] - 0.02, 0.55, track=6)
    tags[-1] = tags[-1].replace(f'data-duration="{dur["heartbeat4"]:.3f}"', f'data-duration="{FLAT - HB[0] + 0.02:.3f}"')
    add("flatline", FLAT, 0.45, track=6)
    add("ring", 40.35, 0.5, track=6)
    for i in range(PRESS_N):
        add("thump", PRESS0 + i * PRESS_DT, 0.22, track=7)
    add("chime", 56.55, 0.5, track=6)
    return "\n  ".join(tags)


def page():
    caps = chunks()
    (APP.parent / "work" / "captions_chunks.json").write_text(json.dumps(caps, ensure_ascii=False, indent=1), encoding="utf-8")
    chips = "".join(f'<div id="ch_{b}" class="chip {col}" style="opacity:{1 if i == 0 else 0}">{e(chip)}</div>' for i, (b, t, chip, title, col) in enumerate(BEATS))
    titles = "".join(f'<div id="ti_{b}" class="title" style="opacity:{1 if i == 0 else 0}">{title}</div>' for i, (b, t, chip, title, col) in enumerate(BEATS))
    segs = "".join(f'<div class="seg"><i id="sg{i}" style="transform:scaleX(0)"></i></div>' for i in range(1, 6))
    caph = []
    for i, c in enumerate(caps):
        ws = []
        for j, w in enumerate(c["words"]):
            cls = KEY.get(w["w"].lower().strip("'"), None) or KEY.get(w["w"], None) or ""
            ws.append(f'<span id="c{i}w{j}" class="w {cls}" style="opacity:0">{e(w["w"])}</span>')
        caph.append(f'<div id="c{i}" class="cap {c["lang"]}" data-layout-allow-overlap>{"".join(ws)}</div>')
    params = json.dumps({"obj": OBJ, "hb": HB, "flat": FLAT, "press0": PRESS0, "pressDt": PRESS_DT, "pressN": PRESS_N})
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<script type="importmap">{{"imports":{{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}}}</script>
<style>{css()}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
  <div id="bg"></div><div id="grid"></div><div id="redglow"></div>
  <canvas id="gl" width="1080" height="1920"></canvas>
  <div id="top" data-layout-allow-overlap>{chips}<div id="segs">{segs}</div>{titles}</div>
  {flat_assets()}
  {"".join(caph)}
  {audio_tags()}
</div>
<script>
{gsap_js(caps)}
</script>
<script>{ECG_JS.replace("__HB__", json.dumps(HB)).replace("__FLAT__", str(FLAT))}</script>
<script type="module">{THREE_JS.replace("__PARAMS__", params)}</script>
</body></html>
"""


if __name__ == "__main__":
    (APP / "index.html").write_text(page(), encoding="utf-8")
    print("written", APP / "index.html", "total", TOTAL)
