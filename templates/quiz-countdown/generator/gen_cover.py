"""Light cover for reel v2 (matches the grey background + full-screen question cards)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import gen_quiz as R  # noqa: E402

OUT = Path(sys.argv[2] if len(sys.argv) > 2 else ".")  # cover project dir (argv[1] = app dir)


def main():
    panel = R.q_panel(0, R.QS[0], hidden=False)
    doc = f"""<!doctype html>
<html lang="fr"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<style>{R.css()}
#q0n0 {{ opacity:1 !important; }}
#ctitle {{ position:absolute; left:96px; right:96px; top:300px; text-align:center; }}
#ctitle .chip2 {{ display:inline-block; font-size:32px; font-weight:700; letter-spacing:0.08em; color:{R.B['primary_dark']};
  background:{R.B['primary_soft']}; padding:12px 28px; border-radius:999px; }}
#ctitle h1 {{ margin-top:26px; font-size:176px; font-weight:900; line-height:0.9; letter-spacing:-0.045em; color:{R.B['ink']}; }}
#ctitle h1 span {{ color:{R.B['primary']}; }}
#ctitle .sub {{ margin-top:30px; font-size:44px; font-weight:800; }}
#ctitle .sub2 {{ margin-top:10px; font-size:36px; color:{R.B['muted']}; }}
#ctitle .tm {{ display:inline-flex; align-items:center; gap:14px; margin-top:32px; font-size:34px; font-weight:900; color:#fff;
  background:{R.B['primary']}; padding:16px 32px; border-radius:999px; box-shadow:0 16px 36px rgba(8,127,120,0.3); }}
#cq {{ position:absolute; left:0; top:1010px; width:1080px; height:1200px; transform:rotate(-3deg) scale(0.94); transform-origin:50% 0; }}
#cq .qp {{ top:0; }}
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="1" data-width="1080" data-height="1920" data-no-timeline>
  <div id="bg"></div><div id="grid"></div>
  <div id="ctitle">
    <div class="chip2">ORAN MED STUDENTS</div>
    <h1>ANATOMY<br><span>QUIZ</span></h1>
    <div class="sub">1st year · Ostéologie</div>
    <div class="sub2">du membre supérieur</div>
    <div class="tm"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2M9 2h6"/></svg>3 SECONDS · {R.N} QCM</div>
  </div>
  <div id="cq">{panel}</div>
</div>
</body></html>"""
    (OUT / "index.html").write_text(doc, encoding="utf-8")
    print("cover v2 written")


if __name__ == "__main__":
    main()
