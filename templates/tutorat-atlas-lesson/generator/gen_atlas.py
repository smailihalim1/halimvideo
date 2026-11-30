"""CPR lesson in Atlas Plates (tuned to the @faroozy.aq reel), Tutorat teal accents.
Shots are hard cuts; cards arrive (fade + blur + 28 px rise, 0.55 s) then drift 1.00->1.06; full frames settle
1.16->1.00 from a defocus; captions build word by word on the spoken time (blur-in 0.16 s), Arabic line + Bodoni italic line.
Times are on the cut voice (same cut as the 3D version)."""
import html, json, re, subprocess
from pathlib import Path

APP = Path(r"D:\VideoWork\Projects\tutorat-3d-lesson\atlas\app")
SIZES = json.loads((APP.parent / "work_sizes.json").read_text(encoding="utf-8"))
CUT_FROM, CUT_TO, BREATH = 53.07, 64.92, 0.15
SHIFT = CUT_TO - CUT_FROM - BREATH
TOTAL = 61.5  # old timeline; remapped below
TEAL, INK = "#087F78", "#171717"
# v3: voice = the user's Telegram voiceover (Demucs vocals, « حتى يوصل » complete). Old cut-voice times -> new times
# through the DTW map from work/align_tg.py.
_WARP = json.loads((Path(__file__).parent / "tg_warp.json").read_text())
END_HOLD = 2.5


def T(t):
    import numpy as np
    return round(float(np.interp(t, _WARP["old"], _WARP["new"])), 3)


def m(t):
    return T(t if t <= CUT_FROM + 1e-6 else t - SHIFT)


SRT = [
    (0.65, 2.65, "إذا شفت واحد طاح قدامك واش دير؟"), (2.95, 5.55, "أول حاجة اهضر معاه وبوجيه"),
    (5.80, 6.85, "من كتافه وتقول له"), (6.85, 9.26, "موسيو راك تسمعني؟ موسيو راك تسمعني؟"),
    (9.60, 11.25, "ما يجاوبش ما يحلش عينيه"), (11.72, 14.32, "هادي يقولولها pas de réaction"),
    (14.70, 16.10, "عيّط بصوت عالي"), (16.76, 18.10, "Il faut appeler de l'aide"),
    (18.10, 19.72, "تسمى يليق تعيّط لهم يعاونوك"), (20.22, 22.52, "من بعد il faut libérer les voies aériennes"),
    (23.00, 23.68, "كيفاش دير؟"), (24.00, 26.66, "ميّل راسه وطلّع le menton تاعه"),
    (27.25, 28.90, "شوف إذا راه يتنفس"), (29.47, 32.13, "إذا la respiration راها anormale"),
    (32.53, 33.52, "وإذا ما يتنفسش"), (33.85, 36.37, "هنا راك قدام un arrêt cardiaque"),
    (36.66, 39.85, "قول لواحد يجيب le défibrillateur semi-automatique"), (39.85, 42.15, "وعيّط لـ le 14 اللي هو le numéro"),
    (42.51, 44.34, "تاع la protection civile"), (44.74, 46.86, "وأنت ابدا دركا 30 compressions"),
    (47.17, 49.80, "la réanimation cardio-pulmonaire"), (49.80, 51.20, "avec 2 insufflations"),
    (51.20, 53.07, "وما تحبسش حتى يوصل"), (64.98, 67.17, "Le défibrillateur semi-automatique"),
    (67.72, 70.89, "هاد الثواني يقدو يسلكو حياة تاع واحد"),
]
LATIN = re.compile(r"[A-Za-zÀ-ÿ]")


def _env():
    import numpy as np, soundfile as sf
    x, sr = sf.read(APP / "assets" / "voice" / "voice.wav", dtype="float32")
    if x.ndim > 1: x = x.mean(1)
    hop = sr // 100
    return 20 * np.log10(np.sqrt(np.mean(x[: len(x) // hop * hop].reshape(-1, hop) ** 2, axis=1)) + 1e-9)


ENV = _env()


def snap(t):
    """A word that lands in a pause moves forward to the next voice onset (within 0.6 s)."""
    i = int(t * 100)
    if i >= len(ENV) or ENV[i] > -40: return t
    for k in range(i, min(len(ENV), i + 60)):
        if ENV[k] > -30: return round(k / 100, 2)
    return t


# measured on the new voice's envelope (the user's key phrase)
PIN = {2: [5.08, 5.24, 5.64, 5.86], 3: [6.02, 6.24, 6.52, 6.88, 7.10, 7.44],
       22: [45.78, 45.98, 46.30, 46.96], 23: [47.80, 47.95, 48.87]}
SHOT_FIX = {"s03": (None, 6.00), "s04": (6.00, None)}  # cut to the floor clip on « Monsieur »


def words_of(i):
    s, e, text = SRT[i]
    s, e = snap(m(s)), m(e)
    toks = text.split()
    wts = [len(w) + 3 for w in toks]; tot = sum(wts); acc = 0; out = []
    for k, (w, wt) in enumerate(zip(toks, wts)):
        t = PIN[i][k] if i in PIN else snap(round(s + (e - s) * acc / tot, 2))
        out.append({"w": w, "t": t, "lat": bool(LATIN.search(w)) or (w.isdigit() and False)})
        acc += wt
    for j, x in enumerate(out):  # numbers go with the French words around them
        if x["w"].isdigit():
            x["lat"] = (j > 0 and out[j - 1]["lat"]) or (j + 1 < len(out) and out[j + 1]["lat"])
    return out


W = [words_of(i) for i in range(len(SRT))]
KW = {"réaction", "l'aide", "aériennes", "menton", "anormale", "cardiaque", "défibrillateur", "14", "compressions", "insufflations"}

# shots: (id, t0, t1, kind, opts)
SH = [
    ("s01", 0.00, 2.00, "card", dict(img="drowned_boat_watercolour.jpg", caps=[(0, 0, 5, "above")])),
    ("s02", 2.00, 2.95, "full", dict(img="drowned_boat_watercolour.jpg", big=dict(ar="واش دير؟", at=W[0][5]["t"]))),
    ("s03", 2.95, 6.85, "card", dict(img="boat_artificial_respiration.jpg", caps=[(1, 0, 5, "above"), (2, 0, 4, "above")])),
    ("s04", 6.85, 9.45, "clip", dict(src="floor.mp4", caps=[(3, 0, 3, "photo"), (3, 3, 6, "photo")])),
    ("s05", 9.45, 11.60, "card", dict(img="body_blanket_1790.jpg", caps=[(4, 0, 5, "above")])),
    ("s06", 11.60, 14.50, "full", dict(img="body_blanket_1790.jpg", caps=[(5, 0, 2, "photolow")], dark=True, big=dict(lat="Pas de<br>réaction", at=W[5][2]["t"]))),
    ("s07", 14.50, 16.70, "card", dict(img="family_shore_engraving.jpg", caps=[(6, 0, 3, "above")])),
    ("s08", 16.70, 18.10, "full", dict(img="family_shore_engraving.jpg", caps=[(7, 0, 5, "photolow")], big=dict(ar="عيّط", at=16.72))),
    ("s09", 18.10, 20.10, "card", dict(img="drowned_boat_watercolour.jpg", crop=True, caps=[(8, 0, 5, "above")])),
    ("s10", 20.10, 22.90, "fig", dict(img="sylvester_method_1.jpg", fig="FIG. 1.", sub="voies aériennes", caps=[(9, 0, 8, "above")])),
    ("s11", 22.90, 23.90, "paper", dict(caps=[(10, 0, 2, "alone")])),
    ("s12", 23.90, 27.20, "card", dict(img="sylvester_method_2.jpg", caps=[(11, 0, 6, "above")])),
    ("s13", 27.20, 29.40, "full", dict(img="sylvester_method_2.jpg", caps=[(12, 0, 3, "photolow")], dark=True, big=dict(ar="يتنفس؟", at=W[12][3]["t"]))),
    ("s14", 29.40, 32.40, "card", dict(img="heart_coloured_1834.jpg", caps=[(13, 0, 5, "above")])),
    ("s15", 32.40, 33.75, "paper", dict(caps=[(14, 0, 3, "alone")])),
    ("s16", 33.75, 36.55, "full", dict(img="heart_anatomy_1686.jpg", caps=[(15, 0, 3, "photolow")], dark=True, big=dict(lat="Arrêt<br><span class='t'>cardiaque</span>", at=W[15][4]["t"]))),
    ("s17", 36.55, 38.30, "card", dict(img="resuscitation_chest.jpg", caps=[(16, 0, 3, "above")])),
    ("s18", 38.30, 39.85, "full", dict(img="aed_closeup.jpg", dark=True, caps=[(16, 3, 6, "photo")])),
    ("s19", 39.85, 42.30, "num", dict(num="14", caps=[(17, 0, 8, "alone")])),
    ("s20", 42.30, 44.60, "card", dict(img="crimean_ambulance.jpg", caps=[(18, 0, 4, "above")])),
    ("s21", 44.60, 47.00, "full", dict(img="howard_artificial_respiration.jpg", caps=[(19, 0, 5, "photolow")], big=dict(num="30", at=W[19][3]["t"]))),
    ("s22", 47.00, 51.15, "fig", dict(img="apparent_death_book.jpg", fig="FIG. 2.", sub="RCP · 30 : 2", caps=[(20, 0, 3, "above"), (21, 0, 3, "above")])),
    ("s23", 51.15, 55.75, "vhs", dict(src="cpr_vhs.mp4", caps=[(22, 0, 4, "photo"), (23, 0, 3, "photo")])),
    ("s24", 55.75, 59.20, "card", dict(img="drowned_boat_watercolour.jpg", caps=[(24, 0, 7, "above")])),
    ("s25", 59.20, TOTAL, "end", dict()),
]
NEW_TOTAL = round(T(59.20) + END_HOLD, 2)
for _s in SH:
    if "big" in _s[4] and _s[0] == "s08": _s[4]["big"]["at"] = T(_s[4]["big"]["at"])  # literal old time
SH = [(sid, T(t0), NEW_TOTAL if t1 == TOTAL else T(t1), kind, o) for sid, t0, t1, kind, o in SH]
SH = [(sid, (SHOT_FIX.get(sid, (None, None))[0] or t0), (SHOT_FIX.get(sid, (None, None))[1] or t1), kind, o)
      for sid, t0, t1, kind, o in SH]
TOTAL = NEW_TOTAL
e = html.escape


def card_box(img, maxw=803, maxh=640, top=650):
    w, h = SIZES[img]
    s = min(maxw / w, maxh / h)
    cw, ch = round(w * s), round(h * s)
    return (1080 - cw) // 2, top + (maxh - ch) // 2, cw, ch


def caps_html(sid, caps, t1):
    out, js = [], []
    for gi, (li, a, b, place) in enumerate(caps):
        ws = W[li][a:b]
        gid = f"{sid}g{gi}"
        ar = [(j, w) for j, w in enumerate(ws) if not w["lat"]]
        la = [(j, w) for j, w in enumerate(ws) if w["lat"]]
        def line(items, cls):
            if not items: return ""
            spans = "".join(f'<span id="{gid}w{j}" class="w{" kw" if w["w"].strip("،.؟?").lower() in KW else ""}" style="opacity:0">{e(w["w"])}</span> ' for j, w in items)
            return f'<div class="{cls}">{spans}</div>'
        out.append(f'<div id="{gid}" class="grp {place}" style="opacity:0">{line(ar, "ar")}{line(la, "lat")}</div>')
        g0 = ws[0]["t"]
        nxt = caps[gi + 1] if gi + 1 < len(caps) else None
        g1 = W[nxt[0]][nxt[1]]["t"] - 0.02 if nxt else t1
        js.append(f'tl.set("#{gid}", {{ opacity: 1 }}, {g0 - 0.01:.2f}); tl.set("#{gid}", {{ opacity: 0 }}, {g1:.2f});')
        for j, w in enumerate(ws):
            js.append(f'tl.fromTo("#{gid}w{j}", {{ opacity: 0, filter: "blur(6px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.16, ease: "power1.out" }}, {w["t"]:.2f});')
    return "".join(out), js


def shot_html(s):
    sid, t0, t1, kind, o = s
    d = t1 - t0
    h, js = [], []
    js.append(f'tl.set("#{sid}", {{ opacity: 1 }}, {t0:.2f}); tl.set("#{sid}", {{ opacity: 0 }}, {t1:.2f});')
    if kind in ("card", "fig"):
        img = o["img"]
        if kind == "card":
            x, y, w, hh = card_box(img)
            crop = 'style="transform-origin:30% 40%"' if o.get("crop") else ""
            h.append(f'<div id="{sid}c" class="card photo" style="left:{x}px;top:{y}px;width:{w}px;height:{hh}px"><div class="cardin" style="width:100%;height:100%">'
                     f'<img id="{sid}i" src="assets/img/{img}" style="width:100%;height:100%;object-fit:cover" {crop}></div></div>')
            js.append(f'tl.fromTo("#{sid}i", {{ scale: {1.35 if o.get("crop") else 1.0} }}, {{ scale: {1.42 if o.get("crop") else 1.06}, duration: {d:.2f}, ease: "none" }}, {t0:.2f});')
        else:
            x, y, w, hh = card_box(img, maxw=660, maxh=500, top=720)
            h.append(f'<div id="{sid}c" class="figcard" style="left:150px;top:640px;width:780px;height:660px">'
                     f'<div class="fig">{e(o["fig"])} <i>{e(o["sub"])}</i></div>'
                     f'<img id="{sid}i" src="assets/img/{img}" style="position:absolute;left:{x - 150}px;top:{y - 640 + 20}px;width:{w}px;height:{hh}px;object-fit:contain"></div>')
            js.append(f'tl.fromTo("#{sid}i", {{ scale: 1.0 }}, {{ scale: 1.05, duration: {d:.2f}, ease: "none" }}, {t0:.2f});')
        if t0 > 0: js.append(f'tl.fromTo("#{sid}c", {{ opacity: 0, y: 28, filter: "blur(10px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.55, ease: "power2.out" }}, {t0:.2f});')
    if kind == "full":
        h.append(f'<img id="{sid}i" class="fullimg" src="assets/img/{o["img"]}">')
        h.append('<div class="scrim"></div>' + ('<div class="veil"></div>' if o.get("dark") else ''))
        js.append(f'tl.fromTo("#{sid}i", {{ scale: 1.16, filter: "blur(14px)" }}, {{ scale: 1.0, filter: "blur(0px)", duration: {d:.2f}, ease: "power2.out" }}, {t0:.2f});')
    if kind in ("clip", "vhs"):
        h.append(f'<video id="{sid}v" class="fullvid clip" src="assets/video/{o["src"]}" data-start="{t0:.2f}" data-duration="{d:.2f}" muted playsinline></video>')
        if kind == "clip":
            h.append('<div class="scrim"></div>')
    if kind == "num":
        h.append(f'<div id="{sid}n" class="chapnum">{e(o["num"])}</div>')
        js.append(f'tl.fromTo("#{sid}n", {{ opacity: 0, y: 30, filter: "blur(10px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.55, ease: "power2.out" }}, {t0:.2f});')
    if kind == "end":
        h.append('<div id="endt" class="endtile">Tutorat<br>Santé Algérie</div><div id="endu" class="endurl">tutoratsantealgerie.com</div>')
        js.append(f'tl.fromTo("#endt", {{ opacity: 0, y: 28, filter: "blur(10px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.55, ease: "power2.out" }}, {t0:.2f});')
        js.append(f'tl.fromTo("#endu", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, {t0 + 0.4:.2f});')
    if "big" in o:
        b = o["big"]
        cls = "bigar" if "ar" in b else ("bignum" if "num" in b else "biglat")
        h.append(f'<div id="{sid}b" class="{cls}">{e(b["ar"]) if "ar" in b else (e(b["num"]) if "num" in b else b["lat"])}</div>')
        js.append(f'tl.fromTo("#{sid}b", {{ opacity: 0, scale: 0.92, filter: "blur(10px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.35, ease: "power2.out" }}, {b["at"]:.2f});')
    if "caps" in o:
        ch, cj = caps_html(sid, o["caps"], t1)
        h.append(ch); js += cj
    return f'<div id="{sid}" class="shot" style="opacity:0" data-layout-allow-overlap>{"".join(h)}</div>', js


CSS = f"""
@font-face{{font-family:"Bodoni Moda";src:url("assets/fonts/BodoniModa.ttf");font-weight:400 900;font-style:normal}}
@font-face{{font-family:"Bodoni Moda";src:url("assets/fonts/BodoniModa-Italic.ttf");font-weight:400 900;font-style:italic}}
@font-face{{font-family:"Noto Sans Arabic";src:url("assets/fonts/NotoSansArabic.ttf");font-weight:100 900}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;overflow:hidden;background:#EDEDED}}
#root{{position:relative;width:100%;height:100%;overflow:hidden;background:#EDEDED}}
#paper{{position:absolute;inset:0;background-image:radial-gradient(ellipse 75% 70% at 50% 50%,rgba(194,195,195,0) 55%,#C2C3C3 100%),
 linear-gradient(#E5E5E5 1px,transparent 1px),linear-gradient(90deg,#E5E5E5 1px,transparent 1px);
 background-size:100% 100%,46px 46px,46px 46px;background-position:0 0,-7px -12px,-7px -12px}}
.shot{{position:absolute;inset:0}}
.card{{position:absolute;box-shadow:-14px 22px 44px rgba(0,0,0,0.45);overflow:hidden}}
.cardin{{overflow:hidden}}
.figcard{{position:absolute;background:#FAFAFA;border-radius:36px;box-shadow:-14px 22px 44px rgba(0,0,0,0.45);overflow:hidden}}
.figcard .fig{{position:absolute;left:0;right:0;top:30px;text-align:center;font:700 40px/1 "Bodoni Moda",serif;color:{INK}}}
.figcard .fig i{{font-weight:400;font-size:30px;color:{TEAL}}}
.fullimg{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.fullvid{{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover}}
.scrim{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 22%,rgba(0,0,0,0.42) 38%,rgba(0,0,0,0.42) 58%,rgba(0,0,0,0) 74%)}}
.veil{{position:absolute;inset:0;background:rgba(0,0,0,.36)}}
.bigar{{position:absolute;left:96px;right:96px;top:560px;text-align:center;font:900 190px/1.1 "Noto Sans Arabic",sans-serif;color:#F2F2F2;direction:rtl;text-shadow:0 6px 30px rgba(0,0,0,.35)}}
.biglat{{position:absolute;left:96px;right:96px;top:540px;text-align:center;font:700 150px/0.95 "Bodoni Moda",serif;color:#F2F2F2;text-transform:uppercase;text-shadow:0 6px 30px rgba(0,0,0,.35)}}
.biglat .t,.bigar .t{{color:#5EEAD4}}
.chapnum{{position:absolute;left:0;right:0;top:500px;text-align:center;font:700 260px/1 "Bodoni Moda",serif;color:{TEAL}}}
.bignum{{position:absolute;left:96px;right:96px;top:420px;text-align:center;font:700 380px/1 "Bodoni Moda",serif;color:#5EEAD4;text-shadow:0 8px 40px rgba(0,0,0,.45)}}
.chapnum,.bignum,.biglat,.grp .lat{{font-optical-sizing:none;font-variation-settings:"opsz" 16}}
.grp{{position:absolute;left:96px;right:96px;display:flex;flex-direction:column;align-items:center;text-align:center;color:{INK}}}
.grp .ar{{font:400 70px/1.3 "Noto Sans Arabic",sans-serif;direction:rtl}}
.grp .lat{{font:italic 400 84px/1.0 "Bodoni Moda",serif;letter-spacing:-.01em}}
.grp .w{{display:inline-block}}
.grp .kw{{background:linear-gradient(transparent 8%,{TEAL} 8%,{TEAL} 92%,transparent 92%);padding:0 6px;color:#FFFFFF}}
.grp.above{{bottom:1290px}}
.grp.alone{{top:800px}}
.grp.photo{{top:760px;color:#F2F2F2}}
.grp.photolow{{top:860px;color:#F2F2F2}}
.endtile{{position:absolute;left:240px;top:700px;width:600px;padding:44px 0;text-align:center;background:{TEAL};color:#FFFFFF;
 font:italic 400 84px/1.05 "Bodoni Moda",serif;box-shadow:-14px 22px 44px rgba(0,0,0,0.45)}}
.endurl{{position:absolute;left:0;right:0;top:1010px;text-align:center;font:italic 400 44px/1 "Bodoni Moda",serif;color:{INK}}}
#grain{{position:absolute;inset:-64px;background:url("assets/img/grain.png");opacity:.10;mix-blend-mode:overlay;z-index:30;pointer-events:none}}
"""


def audio_tags():
    dur = {}
    for f in list((APP / "assets" / "sfx").glob("*.wav")) + list((APP / "assets" / "voice").glob("*.wav")):
        dur[f.stem] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                           capture_output=True, text=True).stdout) - 0.01
    tags, n = [], 0

    def add(name, t, vol, folder="sfx", track=3):
        nonlocal n; n += 1
        tags.append(f'<audio id="a{n:02d}" class="clip" src="assets/{folder}/{name}.wav" data-start="{max(0, t):.3f}" '
                    f'data-duration="{dur[name]:.3f}" data-track-index="{track}" data-volume="{vol}"></audio>')
    add("voice", 0.0, 1.0, "voice", 2)
    for sid, t0, t1, kind, o in SH:
        if kind == "card" and t0 > 0: add("paper", t0 - 0.2, 0.55)
        if kind == "fig": add("page", t0 - 0.1, 0.5, track=4)
        if kind == "full" or kind == "clip": add("whoosh", t0 - 0.05, 0.35, track=4)
        if kind == "num": add("paper", t0 - 0.2, 0.45)
        if kind == "vhs": add("glitch", t0 - 0.02, 0.45, track=5)
        if kind == "end": add("tape", t0 - 0.3, 0.4, track=5)
    return "\n  ".join(tags)


def page():
    shots, js = [], ['const tl = gsap.timeline({ paused: true });']
    for s in SH:
        hh, jj = shot_html(s); shots.append(hh); js += jj
    js.append('window.__timelines["main"] = tl;')
    return f"""<!doctype html><html lang="fr"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
  <div id="paper"></div>
  {chr(10).join(shots)}
  <div id="grain"></div>
  {audio_tags()}
</div>
<script>
{chr(10).join(js)}
</script></body></html>"""


if __name__ == "__main__":
    (APP / "index.html").write_text(page(), encoding="utf-8")
    print("written", APP / "index.html")
