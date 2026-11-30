"""45 s quiz reel v2: light grey background (platform #F4F4F5), questions full-screen (no phone),
phone mockup only for the hook (it rises, then the camera dives into its screen) and the outro score.
Girl VO + bold synced captions, 3 s timers with the user's camera-timer beeps, user's correct sound,
teal explanation cards.
"""
from pathlib import Path
import html, os, shutil, subprocess, sys

APP = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("QUIZ_APP", "."))  # HyperFrames project dir
SFX_SRC = Path(__file__).resolve().parent.parent / "sfx"  # template sfx/


def e(t):
    return html.escape(t).replace(" :", "&nbsp;:").replace(" ?", "&nbsp;?").replace(" !", "&nbsp;!")


B = dict(primary="#087F78", primary_dark="#065650", primary_soft="#E3F1F0", mint="#5EEAD4", ink="#1B1C1F",
         muted="#6B6F76", border="#E4E4E7", surface="#F4F4F5", ok="#16A34A", ok_soft="#ECFDF3", ok_ink="#166534",
         bad="#DC2626")

QS = [
    ("1re rangée du carpe : tous ces os en font partie sauf un. Lequel ?",
     ["Le scaphoïde", "Le lunatum (semi-lunaire)", "Le triquetrum (pyramidal)", "Le capitatum (grand os)", "Le pisiforme"],
     [3], "1re rangée : scaphoïde, lunatum, triquetrum, pisiforme. Le capitatum fait partie de la 2e rangée."),
    ("Concernant l'ulna :",
     ["Épiphyse proximale formée par la tête ulnaire", "Incisure trochléaire articulée avec le radius",
      "Olécrane : processus vertical de l'épiphyse proximale", "Styloïde ulnaire plus basse que la radiale",
      "Face dorsale divisée par une crête verticale"],
     [2, 4], "La tête ulnaire est distale, l'incisure trochléaire répond à l'humérus, et la styloïde radiale descend plus bas."),
    ("À propos du radius :",
     ["Os médial de l'avant-bras", "Corps à 3 faces : antérieure, postérieure, médiale", "Face médiale élargie en bas",
      "Épiphyse proximale : tubérosité radiale", "Incisure ulnaire sur la face médiale de l'épiphyse distale"],
     [3, 4], "Le radius est l'os latéral de l'avant-bras : son corps a des faces antérieure, postérieure et latérale."),
    ("Épiphyse distale du radius :",
     ["Face antérieure parcourue de gouttières", "Face latérale prolongée par la styloïde",
      "Face médiale articulée avec le condyle carpien", "Face postérieure : tubercule de Lister",
      "Face médiale : incisure ulnaire"],
     [1, 3, 4], "En arrière : tubercule de Lister et gouttières. En dedans : incisure ulnaire. Le carpe s'articule avec la face inférieure."),
]

W, H = 1080, 1920
HOOK, QD, N = 4.6, 8.9, len(QS)
OUTRO_AT = HOOK + QD * N          # 40.2
TOTAL = 45.0
T_TIMER, T_UP, T_REV, T_EXP, T_OUT = 0.45, 3.45, 3.60, 4.15, 8.50
SCALE = 540 / 360
LET = "ABCDE"
RC = 2 * 3.14159265 * 58          # timer ring circumference (r=58 canvas px)

HOOK_CHUNKS = [
    (0.00, 0.50, 'ORAN <span class="k">MED</span>'), (0.52, 1.18, "STUDENTS,"),
    (1.20, 1.63, "CAN YOU PASS"), (1.65, 2.40, 'THIS <span class="k">ANATOMY</span>'), (2.42, 2.72, '<span class="k">QUIZ?</span>'),
    (2.76, 3.46, '<span class="k">3 SECONDS</span>'), (3.48, 3.96, "EACH."), (3.98, 4.40, '<span class="k">GO!</span>')]
OUTRO_CHUNKS = [(0.10, 1.20, 'WHAT\'S YOUR <span class="k">SCORE</span>?'), (1.24, 4.8, 'COMMENT <span class="k">BELOW!</span>')]

CHECK = ('<svg viewBox="0 0 24 24" width="{s}" height="{s}" fill="none" stroke="#fff" stroke-width="3.4" '
         'stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>')
BULB = ('<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round" '
        'stroke-linejoin="round"><path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.6.5 1 1.2 1 2V17h5.2v-1.2c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z"/></svg>')


def css():
    return f"""
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:{B['surface']}; }}
#root {{ position:relative; width:100%; height:100%; font-family:Inter, sans-serif; overflow:hidden; color:{B['ink']}; }}
#bg {{ position:absolute; inset:0; background:
   radial-gradient(900px 700px at 50% 22%, #FFFFFF 0%, rgba(255,255,255,0) 70%),
   radial-gradient(700px 600px at 100% 0%, rgba(8,127,120,0.07), transparent 70%),
   radial-gradient(700px 600px at 0% 100%, rgba(8,127,120,0.06), transparent 70%),
   {B['surface']}; }}
#grid {{ position:absolute; inset:0; opacity:0.55;
   background-image: radial-gradient(rgba(8,127,120,0.16) 1.6px, transparent 1.7px); background-size:40px 40px; }}
#glowred {{ position:absolute; inset:0; opacity:0;
   background: radial-gradient(1300px 1100px at 50% 45%, transparent 55%, rgba(220,38,38,0.20) 100%); }}

/* hook */
#hook {{ position:absolute; left:96px; right:144px; top:430px; text-align:center; }}
#hchip {{ display:inline-block; font-size:30px; font-weight:700; letter-spacing:0.08em; color:{B['primary_dark']};
   background:{B['primary_soft']}; padding:12px 26px; border-radius:999px; }}
.cap {{ position:absolute; left:0; right:0; top:120px; font-size:108px; font-weight:900; line-height:1.0;
   letter-spacing:-0.035em; color:{B['ink']}; text-transform:uppercase; }}
.cap .k {{ color:{B['primary']}; }}
#hsub {{ position:absolute; left:0; right:0; top:370px; font-size:36px; color:{B['muted']}; }}

/* phone (hook + outro only) */
#phonewrap {{ position:absolute; left:258px; top:196px; width:564px; height:1193px; }}
#phone {{ position:absolute; inset:0; border-radius:72px; padding:12px;
   background:linear-gradient(145deg,#4a4e57 0%,#2a2d34 18%,#16181d 55%,#2b2e35 85%,#55585f 100%);
   box-shadow:0 50px 100px rgba(27,28,31,0.28), 0 16px 34px rgba(27,28,31,0.18),
      inset 0 0 0 2px rgba(255,255,255,0.18), inset 0 0 0 5px #0b0c0f; }}
.btn {{ position:absolute; width:6px; border-radius:3px; background:linear-gradient(90deg,#2b2e35,#5a5e66,#2b2e35); }}
#screen {{ position:absolute; left:12px; top:12px; width:540px; height:1169px; border-radius:60px; overflow:hidden; background:#fff; }}
.vp {{ position:absolute; left:0; top:0; width:360px; height:779px; transform-origin:0 0; transform:scale({SCALE:.5f}); }}
#island {{ position:absolute; left:50%; top:11px; width:122px; height:35px; margin-left:-61px; border-radius:20px; background:#050607; z-index:20; }}
#glare {{ position:absolute; inset:0; border-radius:60px; pointer-events:none; z-index:30;
   background:linear-gradient(115deg, rgba(255,255,255,0.12) 0%, rgba(255,255,255,0) 28%, rgba(255,255,255,0) 72%, rgba(255,255,255,0.06) 100%); }}
.status {{ position:absolute; left:0; right:0; top:0; height:50px; display:flex; justify-content:space-between; align-items:center;
   padding:6px 30px 0 34px; font-size:17px; font-weight:700; color:{B['ink']}; }}
.appbar {{ position:absolute; left:16px; right:16px; top:56px; height:44px; display:flex; align-items:center; gap:10px; }}
.appbar .back {{ width:38px; height:38px; border-radius:50%; background:{B['surface']}; display:flex; align-items:center; justify-content:center; }}
.appbar .ttl {{ font-size:21px; font-weight:700; color:{B['primary']}; }}
.home {{ position:absolute; left:50%; bottom:9px; width:134px; height:5px; margin-left:-67px; border-radius:3px; background:#111; opacity:0.85; }}
.panel {{ position:absolute; left:0; top:108px; width:360px; height:671px; padding:0 16px; }}
.big {{ text-align:center; }}
.big .ic {{ width:96px; height:96px; margin:80px auto 20px; border-radius:28px; background:{B['primary']};
   display:flex; align-items:center; justify-content:center; box-shadow:0 14px 30px rgba(8,127,120,0.35); }}
.big h2 {{ font-size:30px; font-weight:900; letter-spacing:-0.02em; line-height:1.15; }}
.big p {{ font-size:21px; color:{B['muted']}; margin-top:10px; line-height:1.3; }}
.big .meta {{ display:flex; justify-content:center; gap:8px; margin-top:22px; }}
.big .meta span {{ font-size:21px; font-weight:700; color:{B['primary_dark']}; background:{B['primary_soft']}; padding:7px 14px; border-radius:999px; }}
.score {{ font-size:110px; font-weight:900; color:{B['primary']}; letter-spacing:-0.05em; margin-top:50px; }}
.score span {{ color:#C7C9CE; }}

/* full-screen question UI (canvas px) */
.qp {{ position:absolute; left:96px; width:840px; top:196px; }}
.qtop {{ position:relative; height:170px; }}
.qlabel {{ font-size:32px; font-weight:900; letter-spacing:0.06em; color:{B['primary']}; }}
.segs {{ display:flex; gap:10px; margin-top:16px; width:420px; }}
.seg {{ flex:1; height:10px; border-radius:5px; background:#DADDE1; }}
.seg.on {{ background:{B['primary']}; }}
.state {{ position:absolute; left:0; top:96px; font-size:32px; font-weight:700; white-space:nowrap; }}
.st0 {{ color:{B['muted']}; font-weight:400; }} .st1 {{ color:{B['bad']}; }} .st2 {{ color:{B['ok_ink']}; }}
.ring {{ position:absolute; right:0; top:0; width:150px; height:150px; }}
.ring .n {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; font-size:66px; font-weight:900; color:{B['ink']}; }}
.ring .rk {{ position:absolute; inset:0; border-radius:50%; background:{B['ok']}; display:flex; align-items:center; justify-content:center;
   box-shadow:0 14px 30px rgba(22,163,74,0.35); }}
.qcard {{ background:#fff; border-radius:34px; padding:34px 38px; box-shadow:0 22px 50px rgba(27,28,31,0.08), 0 0 0 1px {B['border']}; }}
.qt {{ font-size:48px; font-weight:800; line-height:1.18; letter-spacing:-0.02em; }}
.opt {{ position:relative; display:flex; align-items:center; gap:22px; margin-top:16px; padding:20px 24px;
   background:#fff; border:2px solid {B['border']}; border-radius:26px; box-shadow:0 6px 16px rgba(27,28,31,0.04); }}
.chip {{ position:relative; flex:0 0 58px; width:58px; height:58px; border-radius:17px; background:{B['surface']}; }}
.chip .l, .chip .c {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; font-size:29px; font-weight:800; color:{B['muted']}; }}
.ot {{ font-size:34px; line-height:1.22; }}

/* teal floating cards */
.fcard {{ position:absolute; left:96px; width:840px; top:1000px; background:{B['primary']}; border-radius:36px;
   padding:30px 36px 36px; color:#fff; box-shadow:0 34px 80px rgba(8,127,120,0.40); }}
.xcard {{ top:196px; min-height:0; }}
.fhead {{ display:flex; align-items:center; justify-content:space-between; }}
.ftag {{ display:flex; align-items:center; gap:14px; font-size:32px; font-weight:900; }}
.ftag .bi {{ width:54px; height:54px; border-radius:16px; background:rgba(255,255,255,0.16); display:flex; align-items:center; justify-content:center; }}
.fans {{ font-size:30px; font-weight:900; color:{B['ink']}; background:{B['mint']}; padding:10px 22px; border-radius:999px; }}
.ftxt {{ margin-top:20px; font-size:36px; line-height:1.3; }}
.ocap {{ position:absolute; left:36px; right:36px; top:34px; font-size:74px; font-weight:900; line-height:1.02;
   letter-spacing:-0.03em; text-transform:uppercase; }}
.ocap .k {{ color:{B['mint']}; }}
.ourl {{ position:absolute; left:36px; bottom:30px; font-size:30px; font-weight:700; color:rgba(255,255,255,0.85); }}
"""


def status_bar():
    return ('<div class="status" data-layout-ignore><span>9:41</span><span style="display:flex;gap:6px;align-items:center">'
            '<svg width="20" height="13" viewBox="0 0 20 13"><rect x="0" y="9" width="3.4" height="4" rx="1" fill="#1B1C1F"/>'
            '<rect x="5.4" y="6" width="3.4" height="7" rx="1" fill="#1B1C1F"/><rect x="10.8" y="3" width="3.4" height="10" rx="1" fill="#1B1C1F"/>'
            '<rect x="16.2" y="0" width="3.4" height="13" rx="1" fill="#1B1C1F"/></svg>'
            '<svg width="26" height="13" viewBox="0 0 26 13"><rect x="0.5" y="0.5" width="22" height="12" rx="3.5" fill="none" stroke="#1B1C1F" opacity=".45"/>'
            '<rect x="2.5" y="2.5" width="16" height="8" rx="2" fill="#1B1C1F"/><rect x="23.6" y="4" width="2" height="5" rx="1" fill="#1B1C1F" opacity=".45"/></svg>'
            '</span></div>')


def appbar():
    return ('<div class="appbar"><div class="back"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#1B1C1F" '
            'stroke-width="2.6" stroke-linecap="round"><path d="M15 5l-7 7 7 7"/></svg></div>'
            '<div class="ttl">Tutorat Santé Algérie</div></div>')


def q_panel(k, q, hidden=True):
    text, opts, ans, _ = q
    p = f"q{k}"
    segs = "".join(f'<div class="seg{" on" if i <= k else ""}"></div>' for i in range(N))
    nums = "".join(f'<div id="{p}n{i}" class="n" style="opacity:0">{3 - i}</div>' for i in range(4))
    rows = "".join(
        f'<div id="{p}o{j}" class="opt"><div id="{p}c{j}" class="chip"><div id="{p}l{j}" class="l">{LET[j]}</div>'
        f'<div id="{p}k{j}" class="c" style="opacity:0">{CHECK.format(s=32)}</div></div><div class="ot">{e(o)}</div></div>'
        for j, o in enumerate(opts))
    ans_txt = "Correct : " + " · ".join(LET[j] for j in ans)
    return f"""<div id="{p}" class="qp"{' style="opacity:0"' if hidden else ''} data-layout-allow-overlap>
  <div class="qtop">
    <div class="qlabel">QUESTION {k + 1} / {N}</div>
    <div class="segs">{segs}</div>
    <div id="{p}s0" class="state st0">Ostéologie · membre supérieur</div>
    <div id="{p}s1" class="state st1" style="opacity:0">Temps écoulé&nbsp;!</div>
    <div id="{p}s2" class="state st2" style="opacity:0">{e(ans_txt)}</div>
    <div id="{p}ring" class="ring">
      <svg width="150" height="150" viewBox="0 0 150 150"><circle cx="75" cy="75" r="58" fill="#fff" stroke="{B['primary_soft']}" stroke-width="13"/>
      <circle id="{p}arc" cx="75" cy="75" r="58" fill="none" stroke="{B['primary']}" stroke-width="13" stroke-linecap="round"
        stroke-dasharray="{RC:.2f}" stroke-dashoffset="0" transform="rotate(-90 75 75)"/></svg>{nums}
      <div id="{p}rk" class="rk" style="opacity:0">{CHECK.format(s=74)}</div>
    </div>
  </div>
  <div class="qcard"><div class="qt">{e(text)}</div></div>
  {rows}
</div>"""


def build():
    L = []
    a = L.append
    a('const tl = gsap.timeline({ paused: true });')
    # captions: slide up + blur in, slide up + blur out (frame 0 keeps the first chunk readable)
    for i, (s, en, _) in enumerate(HOOK_CHUNKS):
        if i:
            a(f'tl.fromTo("#hc{i}", {{ opacity: 0, y: 46, filter: "blur(14px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.2, ease: "power3.out" }}, {s:.2f});')
        nxt = HOOK_CHUNKS[i + 1][0] if i + 1 < len(HOOK_CHUNKS) else 3.95
        a(f'tl.to("#hc{i}", {{ opacity: 0, y: -40, filter: "blur(10px)", duration: 0.1, ease: "power2.in" }}, {nxt - 0.1:.2f});')
    a('tl.fromTo("#hsub", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out" }, 0.5);')
    a('tl.fromTo("#hook", { scale: 1 }, { scale: 1.04, duration: 4.0, ease: "none" }, 0);')
    a('tl.to("#hook", { opacity: 0, y: -80, duration: 0.3, ease: "power2.in" }, 3.95);')
    # phone peeks during the hook, rises, then the camera dives into its screen
    a('tl.fromTo("#phonewrap", { y: 1250, scale: 0.94, opacity: 1 }, { y: -14, scale: 1.01, duration: 0.5, ease: "power3.out" }, 3.85);')
    a('tl.to("#phonewrap", { y: 0, scale: 1, duration: 0.12, ease: "power2.inOut" }, 4.35);')
    a('tl.to("#phonewrap", { scale: 2.4, opacity: 0, duration: 0.32, ease: "power2.in" }, 4.47);')
    # questions
    for k, (_, _, ans, _) in enumerate(QS):
        S = HOOK + QD * k
        p = f"q{k}"
        if k == 0:
            a(f'tl.fromTo("#{p}", {{ opacity: 0, scale: 0.9 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "power3.out" }}, {S - 0.05:.2f});')
        else:
            a(f'tl.fromTo("#{p}", {{ opacity: 0, x: 90 }}, {{ opacity: 1, x: 0, duration: 0.38, ease: "power3.out" }}, {S + 0.02:.2f});')
        for j in range(5):
            a(f'tl.fromTo("#{p}o{j}", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.26, ease: "power2.out" }}, {S + 0.08 + 0.045 * j:.2f});')
        for i in range(4):
            t = S + (T_UP if i == 3 else T_TIMER + i)
            a(f'tl.set("#{p}n{i}", {{ opacity: 1 }}, {t:.2f});')
            if i:
                a(f'tl.set("#{p}n{i - 1}", {{ opacity: 0 }}, {t:.2f});')
            a(f'tl.fromTo("#{p}n{i}", {{ scale: 1.5 }}, {{ scale: 1, duration: 0.3, ease: "power3.out" }}, {t:.2f});')
        a(f'tl.fromTo("#{p}arc", {{ strokeDashoffset: 0 }}, {{ strokeDashoffset: {RC:.2f}, duration: 3.0, ease: "none" }}, {S + T_TIMER:.2f});')
        a(f'tl.to("#{p}arc", {{ stroke: "{B["bad"]}", duration: 0.25 }}, {S + T_TIMER + 1.8:.2f});')
        a(f'tl.to(["#{p}n2", "#{p}n3"], {{ color: "{B["bad"]}", duration: 0.01 }}, {S + T_TIMER + 1.9:.2f});')
        a(f'tl.to("#glowred", {{ opacity: 1, duration: 1.2, ease: "power1.in" }}, {S + T_TIMER + 1.8:.2f});')
        a(f'tl.to("#glowred", {{ opacity: 0, duration: 0.5 }}, {S + T_REV:.2f});')
        a(f'tl.to("#{p}ring", {{ keyframes: [{{ x: -12 }}, {{ x: 12 }}, {{ x: -7 }}, {{ x: 4 }}, {{ x: 0 }}], duration: 0.32 }}, {S + T_UP:.2f});')
        a(f'tl.to("#{p}s0", {{ opacity: 0, duration: 0.1 }}, {S + T_UP:.2f});')
        a(f'tl.set("#{p}s1", {{ opacity: 1 }}, {S + T_UP:.2f});')
        a(f'tl.set("#{p}s1", {{ opacity: 0 }}, {S + T_REV:.2f});')
        a(f'tl.fromTo("#{p}rk", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)" }}, {S + T_REV:.2f});')
        a(f'tl.fromTo("#{p}s2", {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.2 }}, {S + T_REV:.2f});')
        for j in range(5):
            if j in ans:
                t = S + T_REV + 0.07 * ans.index(j)
                a(f'tl.to("#{p}o{j}", {{ backgroundColor: "{B["ok_soft"]}", borderColor: "{B["ok"]}", duration: 0.2 }}, {t:.2f});')
                a(f'tl.to("#{p}c{j}", {{ backgroundColor: "{B["ok"]}", duration: 0.2 }}, {t:.2f});')
                a(f'tl.set("#{p}l{j}", {{ opacity: 0 }}, {t:.2f});')
                a(f'tl.fromTo("#{p}k{j}", {{ opacity: 0, scale: 0.3 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.6)" }}, {t:.2f});')
                a(f'tl.to("#{p}o{j}", {{ keyframes: [{{ scale: 1.03 }}, {{ scale: 1 }}], duration: 0.3 }}, {t:.2f});')
            else:
                a(f'tl.to("#{p}o{j}", {{ opacity: 0.33, duration: 0.25 }}, {S + T_REV:.2f});')
        a(f'tl.fromTo("#x{k}", {{ opacity: 0, y: -150, scale: 0.96 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.5)" }}, {S + T_EXP:.2f});')
        a(f'tl.to(["#{p} .qcard", "#{p} .qtop"], {{ opacity: 0, duration: 0.25 }}, {S + T_EXP:.2f});')
        a(f'tl.to("#x{k}", {{ y: 8, duration: 3.6, ease: "sine.inOut" }}, {S + T_EXP + 0.5:.2f});')
        a(f'tl.to("#x{k}", {{ opacity: 0, y: -90, duration: 0.3, ease: "power2.in" }}, {S + T_OUT:.2f});')
        a(f'tl.to("#{p}", {{ opacity: 0, x: -90, duration: 0.3, ease: "power2.in" }}, {S + T_OUT + 0.05:.2f});')
    # outro: phone comes back with the score screen
    O = OUTRO_AT
    a('tl.set("#start", { opacity: 0 }, 4.5);')
    a(f'tl.set("#score", {{ opacity: 1 }}, {O - 0.1:.2f});')
    a(f'tl.fromTo("#phonewrap", {{ y: 1250, scale: 0.94, opacity: 1 }}, {{ y: -14, scale: 1.01, duration: 0.55, ease: "power3.out" }}, {O:.2f});')
    a(f'tl.to("#phonewrap", {{ y: 0, scale: 1, duration: 0.18, ease: "power2.inOut" }}, {O + 0.55:.2f});')
    a(f'tl.fromTo("#scorenum", {{ scale: 0.4 }}, {{ scale: 1, duration: 0.5, ease: "back.out(2)" }}, {O + 0.35:.2f});')
    a(f'tl.fromTo("#ocard", {{ opacity: 0, y: 160 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "back.out(1.5)" }}, {O + 0.1:.2f});')
    for i, (s, en, _) in enumerate(OUTRO_CHUNKS):
        a(f'tl.fromTo("#oc{i}", {{ opacity: 0, y: 40, filter: "blur(12px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.22, ease: "power3.out" }}, {O + s:.2f});')
        if i + 1 < len(OUTRO_CHUNKS):
            a(f'tl.to("#oc{i}", {{ opacity: 0, y: -34, filter: "blur(10px)", duration: 0.1, ease: "power2.in" }}, {O + OUTRO_CHUNKS[i + 1][0] - 0.1:.2f});')
    a(f'tl.to("#phonewrap", {{ y: -12, duration: 2.0, ease: "sine.inOut" }}, {O + 1.2:.2f});')
    a('window.__timelines["main"] = tl;')
    return "\n".join(L)


def audio():
    tags, n, dur = [], 0, {}
    for d, pre in ((APP / "assets" / "sfx", ""), (APP / "assets" / "voice", "v_")):
        for f in d.glob("*.wav"):
            dur[pre + f.stem] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                                      str(f)], capture_output=True, text=True).stdout) - 0.01

    def add(src, key, t, vol, track):
        nonlocal n
        n += 1
        tags.append(f'<audio id="a{n:02d}" class="clip" src="{src}" data-start="{t:.3f}" data-duration="{dur[key]:.3f}" '
                    f'data-track-index="{track}" data-volume="{vol}"></audio>')

    add("assets/voice/hook.wav", "v_hook", 0.05, 1.0, 2)
    for k in range(N):
        S = HOOK + QD * k
        add("assets/sfx/timer3.wav", "timer3", S + T_TIMER - 0.05, 0.85, 3)
        add("assets/sfx/shutter.wav", "shutter", S + T_UP, 1.0, 4)
        add("assets/sfx/correct.wav", "correct", S + T_REV - 0.02, 0.9, 5)
    add("assets/voice/outro.wav", "v_outro", OUTRO_AT + 0.05, 1.0, 2)
    return "\n  ".join(tags)


def phone_html(inner):
    return f"""<div id="phonewrap">
    <div class="btn" style="left:-5px;top:210px;height:52px"></div>
    <div class="btn" style="left:-5px;top:300px;height:88px"></div>
    <div class="btn" style="left:-5px;top:408px;height:88px"></div>
    <div class="btn" style="right:-5px;top:330px;height:130px"></div>
    <div id="phone"><div id="screen" data-layout-allow-overlap><div class="vp" data-layout-allow-overlap>
      {status_bar()}{appbar()}{inner}<div class="home"></div></div><div id="island"></div><div id="glare"></div></div></div>
  </div>"""


def page():
    hook_caps = "".join(f'<div id="hc{i}" class="cap" style="opacity:{1 if i == 0 else 0}">{h}</div>' for i, (_, _, h) in enumerate(HOOK_CHUNKS))
    panels = "".join(q_panel(k, q) for k, q in enumerate(QS))
    xcards = "".join(
        f'<div id="x{k}" class="fcard xcard" style="opacity:0"><div class="fhead"><div class="ftag"><div class="bi">{BULB.format(c="#fff")}</div>Explication</div>'
        f'<div class="fans">Réponse&nbsp;: {" · ".join(LET[j] for j in q[2])}</div></div><div class="ftxt">{e(q[3])}</div></div>'
        for k, q in enumerate(QS))
    ocaps = "".join(f'<div id="oc{i}" class="ocap" style="opacity:0">{h}</div>' for i, (_, _, h) in enumerate(OUTRO_CHUNKS))
    inner = f"""<div id="start" class="panel big" data-layout-allow-overlap>
      <div class="ic">{CHECK.format(s=52)}</div><h2>Quiz d'anatomie<br>1re année médecine</h2>
      <p>Ostéologie du membre supérieur</p><div class="meta"><span>{N} QCM</span><span>3 s / question</span></div></div>
    <div id="score" class="panel big" style="opacity:0" data-layout-allow-overlap>
      <div id="scorenum" class="score">?<span>/{N}</span></div><h2>Ton score</h2><p>Ostéologie du membre supérieur</p></div>"""
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{css()}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
  <div id="bg"></div><div id="grid"></div><div id="glowred"></div>
  <div id="hook" data-layout-allow-overlap>
    <div id="hchip">QUIZ · ANATOMIE · 1re ANNÉE</div>
    {hook_caps}
    <div id="hsub" style="opacity:0">Ostéologie du membre supérieur</div>
  </div>
  {panels}
  {phone_html(inner)}
  {xcards}
  <div id="ocard" class="fcard" style="opacity:0;height:292px" data-layout-allow-overlap>{ocaps}<div class="ourl">tutoratsantealgerie.com</div></div>
  {audio()}
</div>
<script>
{build()}
</script>
</body>
</html>
"""


def main():
    (APP / "assets" / "sfx").mkdir(parents=True, exist_ok=True)
    for f in SFX_SRC.glob("*.wav"):
        shutil.copy2(f, APP / "assets" / "sfx" / f.name)
    (APP / "index.html").write_text(page(), encoding="utf-8")
    print("total", TOTAL)


if __name__ == "__main__":
    main()
