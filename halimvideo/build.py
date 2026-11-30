"""Shot list + caption groups + style look + brand -> HyperFrames project (index.html + compositions).

The engine writes the SAME markup for every style (generic classes: .card .fullimg .title .ghost .chapnum
.chartcard .fig .grp.above/.photo/.alone ...). Each style template supplies:
  look.json  palette (ink, accent, accent2, paper, serif, sans_ar, white), card box, caption modes, motion values
  look.css   how those classes look ({{token}} placeholders are filled from look.json["vars"])
  paper.html optional background markup for the story root
So a new style = tokens.json + look.json + look.css (+ fonts). No Python.

Shot kinds: face, card(photo|portrait|illustration), full(+title/ghost), cut(+ghost), split, clipfull, clipcard,
num, mg (figure from halimvideo.mg), dark (ending clip on dark bg).
"""
import math, os, re, shutil
from PIL import Image
from . import mg, config
from .util import read_json, write_json

SHOT_KINDS = ("face", "card", "full", "cut", "split", "clipfull", "clipcard", "num", "mg", "dark")


class Look:
    def __init__(self, style_dir):
        self.dir = style_dir
        self.tokens = read_json(os.path.join(style_dir, "tokens.json"))
        self.look = read_json(os.path.join(style_dir, "look.json"))
        self.css_tpl = open(os.path.join(style_dir, "look.css"), encoding="utf-8").read()
        p = os.path.join(style_dir, "paper.html")
        self.paper = open(p, encoding="utf-8").read() if os.path.exists(p) else ""

    def css(self):
        v = self.look.get("vars", {})
        return re.sub(r"\{\{(\w+)\}\}", lambda m: str(v.get(m.group(1), m.group(0))), self.css_tpl)

    @property
    def pal(self):
        return self.look["palette"]

    def m(self, key, default):
        return self.look.get("motion", {}).get(key, default)


def _isz(assets, name):
    with Image.open(os.path.join(assets, "img", name)) as im:
        return im.size


def is_light(assets, name, clip_light=None):
    """Mean luma of the caption band (y 400-950) once the image covers 1080x1920 (> 140 = light)."""
    if clip_light and name in clip_light:
        return clip_light[name]
    if name.lower().endswith((".mp4", ".mov", ".webm")):
        return False
    with Image.open(os.path.join(assets, "img", name)) as im:
        im = im.convert("L"); w, h = im.size; sc = max(1080 / w, 1920 / h)
        im = im.resize((round(w * sc), round(h * sc))); x0 = (im.width - 1080) // 2; y0 = (im.height - 1920) // 2
        band = im.crop((x0 + 96, y0 + 400, x0 + 984, y0 + 950))
        hist = band.histogram(); n = sum(hist)
        return sum(i * c for i, c in enumerate(hist)) / n > 140


def build(plan, look, brand, video_dir, fonts_src=None, tail=2.4, dark_min=3.2):
    """Write the HyperFrames project. Returns {'story_len', 'total', 'warnings'}."""
    assets = os.path.join(video_dir, "assets"); os.makedirs(os.path.join(video_dir, "compositions"), exist_ok=True)
    shots, groups = [dict(s) for s in plan["shots"]], plan["groups"]
    warnings = []
    if not shots or shots[0]["s"] > 0.01:
        warnings.append("frame 0 has no shot: the first shot should start at 0 s (thumbnail)")
    dark = next((s for s in shots if s["kind"] == "dark"), None)
    story_len = round(max(plan["voice_end"] + tail, (dark["s"] + dark_min) if dark else 0), 3)
    for i, s in enumerate(shots):
        s["e"] = shots[i + 1]["s"] if i + 1 < len(shots) else story_len
        s["d"] = round(s["e"] - s["s"], 3)
    els, js = [], []
    P = look.pal
    card_box = look.look.get("card", {"left": 138, "top": 650, "maxw": 803, "maxh": 640})
    clip_light = look.look.get("clip_light", {}) | brand.get("clip_light", {})
    enter_d = look.m("enter_s", 0.55)

    def enter(sel, t):
        if t < 0.01:      # frame 0 is the thumbnail: already visible, it only settles
            js.append(f'tl.fromTo("{sel}", {{scale:1.05}}, {{scale:1, duration:{enter_d}, ease:"power2.out"}}, 0);'); return
        js.append(f'tl.fromTo("{sel}", {{opacity:0, scale:1.05, y:28, filter:"blur(6px)"}}, '
                  f'{{opacity:1, scale:1, y:0, filter:"blur(0px)", duration:{enter_d}, ease:"power2.out"}}, {t:.3f});')

    def drift(sel, t, d, a=1.0, b=None):
        b = b or look.m("drift_to", 1.06)
        js.append(f'tl.fromTo("{sel}", {{scale:{a}}}, {{scale:{b}, duration:{max(d, 0.3):.3f}, ease:"sine.inOut"}}, {t:.3f});')

    def settle(sel, t, d, a):
        js.append(f'tl.fromTo("{sel}", {{scale:{a}}}, {{scale:1, duration:{max(d, 0.3):.3f}, ease:"power1.out"}}, {t:.3f});')
        js.append(f'tl.fromTo("{sel}", {{filter:"blur(10px)"}}, {{filter:"blur(0px)", duration:0.45, ease:"power2.out"}}, {t:.3f});')

    prev_img, figno = None, 0
    for i, s in enumerate(shots):
        sid = f"s{i:02d}"; t, d, k = s["s"], s["d"], s["kind"]
        if k not in SHOT_KINDS:
            raise SystemExit(f"build: unknown shot kind '{k}' (shot {i})")
        if k == "mg" and d < 2.0:
            warnings.append(f"figure '{s.get('mg')}' at {t:.1f}s is on screen {d:.1f}s (< 2 s): extend it over the next chunk")
        base = f'class="clip" data-start="{t:.3f}" data-duration="{d:.3f}" data-track-index="{i % 4 + 1}"'
        if k == "card":
            w, h = _isz(assets, s["img"]); typ = s.get("type", "photo")
            sc = min(card_box["maxw"] / w, card_box["maxh"] / h); cw = round(w * sc)
            if typ == "portrait": cw = min(cw, 520)
            x = 540 - cw // 2
            els.append(f'<div id="{sid}" {base}><div id="{sid}-c" class="card {typ}" style="left:{x}px;top:{card_box["top"]}px;width:{cw}px">'
                       f'<div class="cardin"><img id="{sid}-i" src="assets/img/{s["img"]}" alt=""></div></div></div>')
            enter(f"#{sid}-c", t); drift(f"#{sid}-i", t, d)
        elif k == "full":
            blur = prev_img == s["img"]; s["light"] = is_light(assets, s["img"], clip_light)
            title = ""
            if s.get("title"):
                title = (f'<div id="{sid}-t" class="title{"" if s["light"] else " onDark"}"><span>{s["title"]}</span>'
                         + (f'<span class="ghost">{s["ghost"]}</span>' if s.get("ghost") else "") + "</div>")
            els.append(f'<div id="{sid}" {base}><img id="{sid}-i" class="fullimg" src="assets/img/{s["img"]}" alt="">'
                       + ('<div class="scrim"></div>' if s["light"] else "") + title + "</div>")
            settle(f"#{sid}-i", t, d, 1.08 if blur else look.m("settle_from", 1.16))
            if s.get("title"):
                js.append(f'tl.fromTo("#{sid}-t > span:first-child", {{opacity:0, filter:"blur(8px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.5, ease:"power2.out"}}, {t + 0.12:.3f});')
            if s.get("ghost"):
                js.append(f'tl.fromTo("#{sid}-t .ghost", {{opacity:0}}, {{opacity:0.45, duration:0.4, ease:"power2.out"}}, {t + min(0.45, d / 2):.3f});')
        elif k == "cut":
            w, h = _isz(assets, s["img"]); sc = min(760 / w, 640 / h); cw, ch = round(w * sc), round(h * sc)
            x, y = 540 - cw // 2, card_box["top"] + card_box["maxh"] - ch
            ghost = s["img"].replace("-cut.png", "-ghost.png")
            els.append(f'<div id="{sid}" {base}><div id="{sid}-c" class="cutw" style="left:{x}px;top:{y}px;width:{cw}px;height:{ch}px">'
                       + (f'<img class="ghostimg" src="assets/img/{ghost}" alt="">' if os.path.exists(os.path.join(assets, "img", ghost)) else "")
                       + f'<img class="cutimg" src="assets/img/{s["img"]}" alt=""></div></div>')
            enter(f"#{sid}-c", t)
            js.append(f'tl.fromTo("#{sid}-c .ghostimg", {{x:0, y:0}}, {{x:10, y:6, duration:0.5, ease:"power2.out"}}, {t + 0.1:.3f});')
            js.append(f'tl.fromTo("#{sid}-c .cutimg", {{y:0}}, {{y:-14, duration:{max(d, 0.3):.3f}, ease:"sine.inOut"}}, {t:.3f});')
        elif k == "split":
            for j, im in enumerate([s["a"], s["b"]]):
                w, h = _isz(assets, im); cw = 400; ch = min(round(cw * h / w), 560)
                els.append(f'<div id="{sid}{"ab"[j]}" {base}><div id="{sid}{"ab"[j]}-c" class="card photo" style="left:{100 + j * 480}px;top:{card_box["top"] + 50 + j * 40}px;width:{cw}px;height:{ch}px">'
                           f'<div class="cardin"><img id="{sid}{"ab"[j]}-i" src="assets/img/{im}" style="height:{ch}px;object-fit:cover" alt=""></div></div></div>')
                enter(f'#{sid}{"ab"[j]}-c', t + j * 0.3); drift(f'#{sid}{"ab"[j]}-i', t, d)
        elif k in ("clipfull", "dark"):
            s["light"] = is_light(assets, s["src"], clip_light)
            els.append(f'<div id="{sid}-w" class="fullw"><video id="{sid}" data-start="{t:.3f}" data-duration="{d:.3f}" data-track-index="{i % 4 + 1}" '
                       f'class="clip fullvid" src="assets/clips/{s["src"]}" muted playsinline data-media-start="{s.get("media_start", 0)}"></video></div>')
            settle(f"#{sid}-w", t, d, 1.1)
            if s["light"]:
                els.append(f'<div id="{sid}-sc" class="clip scrim" data-start="{t:.3f}" data-duration="{d:.3f}" data-track-index="7" style="z-index:3"></div>')
            if k == "dark":
                els.insert(0, f'<div id="{sid}-bg" class="clip darkbg" data-start="{t:.3f}" data-duration="{d:.3f}" data-track-index="9"></div>')
        elif k in ("clipcard", "face"):
            box = s.get("box") or ({"left": 250, "top": card_box["top"] - 10, "width": 580} if k == "face" else {"left": 138, "top": card_box["top"], "width": 804})
            els.append(f'<div id="{sid}-w" class="vidw" style="left:{box["left"]}px;top:{box["top"]}px;width:{box["width"]}px">'
                       f'<video id="{sid}" data-start="{t:.3f}" data-duration="{d:.3f}" data-track-index="{i % 4 + 1}" class="clip vidcard" '
                       f'src="assets/clips/{s["src"]}" muted playsinline data-media-start="{s.get("media_start", 0)}"></video></div>')
            enter(f"#{sid}-w", t)
        elif k == "num":
            els.append(f'<div id="{sid}" {base}><div id="{sid}-n" class="chapnum">{s["text"]}</div></div>')
            js.append(f'tl.fromTo("#{sid}-n", {{scale:1.12, opacity:0, filter:"blur(8px)"}}, {{scale:1, opacity:1, filter:"blur(0px)", duration:0.6, ease:"power2.out"}}, {t:.3f});')
        elif k == "mg":
            figno += 1
            svg, sub, mjs = mg.render(s["mg"], sid, t, d, s.get("params", {}), P)
            els.append(f'<div id="{sid}" {base}><div id="{sid}-c" class="chartcard"><div class="fig">FIG. {figno}. <i>{sub}</i></div>'
                       f'<svg class="mgsvg" viewBox="0 0 640 480" width="640" height="480">{svg}</svg></div></div>')
            enter(f"#{sid}-c", t); js.extend(mjs)
        prev_img = s.get("img")

    grain = look.look.get("grain", True)
    if grain and not os.path.exists(os.path.join(assets, "img", "grain.png")):
        _make_grain(os.path.join(assets, "img", "grain.png"))
    badge = brand.get("badge", {}).get("enabled") and os.path.exists(os.path.join(assets, "img", "badge.png"))
    n_grain = int(story_len * 15)
    story = f'''<template>
  <style>
{look.css()}
  </style>
  <div id="root" data-composition-id="story" data-width="1080" data-height="1920" data-layout-allow-overlap data-layout-allow-overflow>
    <div id="paper">{look.paper}</div>
{chr(10).join("    " + e for e in els)}
''' + (f'    <div id="badge" class="clip" data-start="0" data-duration="{(dark["s"] if dark else story_len):.3f}" data-track-index="8"><img src="assets/img/badge.png" alt=""></div>\n' if badge else "") + \
        ('    <div id="grain" data-layout-ignore></div>\n' if grain else "") + f'''  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join("      " + j for j in js)}
''' + (f'      tl.fromTo("#grain", {{x:0, y:0}}, {{x:64, y:48, duration:{story_len:.3f}, ease:"steps({n_grain})"}}, 0);\n' if grain else "") + '''      window.__timelines["story"] = tl;
    })();
  </script>
</template>
'''
    open(os.path.join(video_dir, "compositions", "story.html"), "w", encoding="utf-8").write(story)
    _captions(groups, shots, look, video_dir)
    end_card = brand.get("end_card", {}).get("enabled", False)
    end_s = float(brand.get("end_card", {}).get("seconds", 3.5)) if end_card else 0.0
    if end_card:
        _endcard(look, brand, video_dir)
    total = round(story_len + end_s, 3)
    _index(look, video_dir, story_len, total, end_s)
    if fonts_src and os.path.isdir(fonts_src):
        os.makedirs(os.path.join(assets, "fonts"), exist_ok=True)
        for f in os.listdir(fonts_src):
            dst = os.path.join(assets, "fonts", f)
            if not os.path.exists(dst): shutil.copy2(os.path.join(fonts_src, f), dst)
    return {"story_len": story_len, "total": total, "warnings": warnings, "shots": shots}


def _captions(groups, shots, look, video_dir):
    modes = look.look.get("caption_modes", {"photo": ["full", "clipfull", "dark"], "alone": ["num"]})

    def mode_at(t):
        cur = None
        for s in shots:
            if s["s"] <= t + 1e-3: cur = s
        k = cur["kind"] if cur else "card"
        for m, kinds in modes.items():
            if k in kinds: return m
        return "above"
    we = look.look.get("word_enter", {"from": '{opacity:0, filter:"blur(6px)"}', "to": '{opacity:1, filter:"blur(0px)", duration:0.16, ease:"power1.out"}'})
    els, js = [], []
    for i, g in enumerate(groups):
        gid = f"c{i:02d}"; md = mode_at(g["s"]); d = round(g["e"] - g["s"], 3)
        spans = {"ar": [], "lat": []}
        for j, w in enumerate(g["words"]):
            wid = f"{gid}w{j}"; kw = " kw" if w.get("kw") else ""
            spans[w["ln"]].append(f'<span id="{wid}" class="w{kw}">{w["w"]}</span>')
            if w["t"] < 0.01: continue
            e = look.look.get("word_enter_kw", we) if kw else we
            js.append(f'tl.fromTo("#{wid}", {e["from"]}, {e["to"]}, {w["t"]:.3f});')
        lines = (f'<div class="ar">{" ".join(spans["ar"])}</div>' if spans["ar"] else "") + (f'<div class="lat">{" ".join(spans["lat"])}</div>' if spans["lat"] else "")
        els.append(f'<div id="{gid}" class="clip grp {md}" data-start="{g["s"]:.3f}" data-duration="{d:.3f}" data-track-index="1">{lines}</div>')
        g["mode"] = md
    html = f'''<template>
  <style>
{look.css()}
  #root {{ position:absolute; inset:0; background:none; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920" data-layout-allow-overlap>
{chr(10).join("    " + e for e in els)}
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join("      " + j for j in js)}
      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
'''
    open(os.path.join(video_dir, "compositions", "captions.html"), "w", encoding="utf-8").write(html)


def _endcard(look, brand, video_dir):
    ec = brand["end_card"]; tap = ec.get("tap", {"left": 260, "top": 1150})
    html = f'''<template>
  <style>
{look.css()}
  #e-tile {{ position:absolute; left:240px; top:600px; width:600px; height:170px; display:grid; place-items:center; opacity:0; }}
  #e-prof {{ position:absolute; left:120px; top:860px; width:840px; overflow:hidden; background:#fff; opacity:0; }}
  #e-prof img {{ width:100%; display:block; }}
  #e-tap {{ position:absolute; left:{tap["left"]}px; top:{tap["top"]}px; width:120px; height:120px; border-radius:50%; border:8px solid rgba(255,255,255,.95); opacity:0; }}
  </style>
  <div id="root" data-composition-id="endcard" data-width="1080" data-height="1920">
    <div id="paper">{look.paper}</div>
    <div id="e-tile" class="endtile">{ec.get("label", "Follow")}</div>
    <div id="e-prof" class="endprof"><img src="assets/img/profile.png" alt="profile"></div>
    <div id="e-tap" class="endtap"></div>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#e-tile", {{ opacity: 0, scale: 1.08 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "power2.out" }}, 0.1);
      tl.fromTo("#e-prof", {{ opacity: 0, y: 28 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, 0.5);
      tl.fromTo("#e-tap", {{ opacity: 0, scale: 1.4 }}, {{ opacity: 1, scale: 1, duration: 0.25, ease: "power2.out" }}, 1.45);
      tl.to("#e-tap", {{ scale: 0.82, duration: 0.08, ease: "power2.in" }}, 1.7);
      tl.to("#e-tap", {{ scale: 1, duration: 0.14, ease: "power2.out" }}, 1.78);
      window.__timelines["endcard"] = tl;
    }})();
  </script>
</template>
'''
    open(os.path.join(video_dir, "compositions", "endcard.html"), "w", encoding="utf-8").write(html)


def _index(look, video_dir, story_len, total, end_s):
    bg = look.pal.get("paper_bg", look.pal.get("paper", "#fff"))
    end = (f'''      <div id="endcard" data-composition-id="endcard" data-composition-src="compositions/endcard.html"
           data-start="{story_len:.3f}" data-duration="{end_s}" data-track-index="3" data-track-kind="graphics"
           data-width="1080" data-height="1920" style="z-index: 3"></div>
''' if end_s else "")
    html = f'''<!doctype html>
<html lang="ar">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ margin:0; width:1080px; height:1920px; overflow:hidden; background:{bg}; }}
      #root {{ position:relative; width:1080px; height:1920px; }}
    </style>
  </head>
  <body>
    <!-- generated by halimvideo (halimvideo.build) from work/plan.json; edit the shot list, not this file -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="1080" data-height="1920">
      <div id="story" data-composition-id="story" data-composition-src="compositions/story.html"
           data-start="0" data-duration="{story_len:.3f}" data-track-index="1" data-track-kind="graphics"
           data-width="1080" data-height="1920" style="z-index: 1"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html"
           data-start="0" data-duration="{story_len:.3f}" data-track-index="2" data-track-kind="captions"
           data-width="1080" data-height="1920" style="z-index: 2"></div>
{end}      <audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="{total:.3f}" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''
    open(os.path.join(video_dir, "index.html"), "w", encoding="utf-8").write(html)


def _make_grain(path, size=512, seed=7):
    import numpy as np
    os.makedirs(os.path.dirname(path), exist_ok=True)
    a = (np.random.default_rng(seed).standard_normal((size, size)) * 28 + 128).clip(0, 255).astype("uint8")
    Image.fromarray(a, "L").save(path)
