"""Motion-graphics figure library.

Every figure is a function  fig(sid, t, d, p, pal) -> (svg_markup, subtitle, [js tween strings])
- sid: unique element id prefix      t, d: start / duration in the story timeline (s)
- p:   the shot's parameters (labels, values, images, extra times)
- pal: palette from the style look {ink, accent, accent2, paper, serif, sans_ar}
Figures draw into a 640x480 SVG inside a "FIG. N." card. Rules: thin ink lines (1.5 px), one accent,
serif labels, appear over ~1 s then keep a slow secondary motion; on screen >= 2 s (the build warns).
Add a figure: write a function here, register it in FIGURES, document it in skills/stage-motion-graphics.
"""
import math

FIGURES = {}


def figure(name):
    def deco(fn):
        FIGURES[name] = fn; return fn
    return deco


def _T(sel, fr, to, at):
    return f'tl.fromTo("{sel}", {fr}, {to}, {at:.3f});'


def _lab(pal, x, y, txt, size=28, italic=True, anchor="middle", weight=400, fill=None, arabic=False):
    fam = pal["sans_ar"] if arabic else pal["serif"]
    style = "normal" if arabic else ("italic" if italic else "normal")
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{fam}" font-style="{style}" font-weight="{weight}" '
            f'font-size="{size}" fill="{fill or pal["ink"]}">{txt}</text>')


@figure("compare")
def compare(sid, t, d, p, pal):
    """A vs B groups of dots. p: a_label, b_label, n (dots per group, default 12), subtitle."""
    ink, acc = pal["ink"], pal["accent2"]; n = p.get("n", 12); cols = 3; rows = math.ceil(n / cols)
    parts = []
    for cx, cls, fill in ((170, "da", acc), (470, "db", "none")):
        for i in range(n):
            r, c = divmod(i, cols)
            parts.append(f'<circle class="{sid}-{cls}" cx="{cx - 46 + c * 46}" cy="{100 + r * 46}" r="15" fill="{fill}" stroke="{ink}" stroke-width="1.5"/>')
    ly = 100 + rows * 46 + 40
    parts += [f'<g id="{sid}-la">{_lab(pal, 170, ly, "A", 56, False, weight=700)}{_lab(pal, 170, ly + 40, p.get("a_label", ""))}</g>',
              f'<g id="{sid}-lb">{_lab(pal, 470, ly, "B", 56, False, weight=700)}{_lab(pal, 470, ly + 40, p.get("b_label", ""))}</g>',
              f'<g id="{sid}-vs">{_lab(pal, 320, 190, p.get("vs", "vs"), 44)}</g>',
              f'<line id="{sid}-sep" x1="320" y1="230" x2="320" y2="{ly + 50}" stroke="{ink}" stroke-width="1.5"/>']
    js = [_T(f".{sid}-da", '{opacity:0, scale:0, transformOrigin:"50% 50%"}', '{opacity:1, scale:1, duration:0.3, ease:"back.out(2)", stagger:0.03}', t + 0.25),
          _T(f"#{sid}-la", "{opacity:0, y:12}", '{opacity:1, y:0, duration:0.4, ease:"power2.out"}', t + 0.55),
          _T(f"#{sid}-vs", "{opacity:0}", "{opacity:1, duration:0.4}", t + 0.7),
          _T(f"#{sid}-sep", "{attr:{y2:230}}", f'{{attr:{{y2:{ly + 50}}}, duration:0.6, ease:"power2.out"}}', t + 0.7),
          _T(f".{sid}-db", '{opacity:0, scale:0, transformOrigin:"50% 50%"}', '{opacity:1, scale:1, duration:0.3, ease:"back.out(2)", stagger:0.03}', t + 0.85),
          _T(f"#{sid}-lb", "{opacity:0, y:12}", '{opacity:1, y:0, duration:0.4, ease:"power2.out"}', t + 1.15)]
    return "".join(parts), p.get("subtitle", "l'étude"), js


@figure("gauge")
def gauge(sid, t, d, p, pal):
    """Needle rising from low to high. p: subtitle, low, high, to (0..1, default 0.85)."""
    ink, acc = pal["ink"], pal["accent"]; cx, cy, R = 320, 360, 220
    L = math.pi * R; to = p.get("to", 0.85); ang = -90 + 180 * to
    hz = 180 * (1 - min(to, 0.95)) + 10
    ticks = "".join(f'<line x1="{cx + (R - 14) * math.cos(math.radians(180 - a)):.1f}" y1="{cy - (R - 14) * math.sin(math.radians(180 - a)):.1f}" '
                    f'x2="{cx + R * math.cos(math.radians(180 - a)):.1f}" y2="{cy - R * math.sin(math.radians(180 - a)):.1f}" stroke="{ink}" stroke-width="1.5"/>'
                    for a in range(0, 181, 18))
    hi = f'M {cx + R * math.cos(math.radians(hz)):.1f} {cy - R * math.sin(math.radians(hz)):.1f} A {R} {R} 0 0 1 {cx + R} {cy}'
    svg = (f'<path id="{sid}-arc" d="M {cx - R} {cy} A {R} {R} 0 0 1 {cx + R} {cy}" fill="none" stroke="{ink}" stroke-width="1.5" '
           f'stroke-dasharray="{L:.1f}" stroke-dashoffset="{L:.1f}"/><g id="{sid}-ticks">{ticks}</g>'
           f'<path id="{sid}-hi" d="{hi}" fill="none" stroke="{acc}" stroke-width="10" opacity="0"/>'
           f'<g id="{sid}-ndl"><line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - R + 40}" stroke="{ink}" stroke-width="3"/></g>'
           f'<circle cx="{cx}" cy="{cy}" r="11" fill="{ink}"/>'
           + _lab(pal, cx - R + 10, cy + 50, p.get("low", "bas")) + _lab(pal, cx + R - 10, cy + 50, p.get("high", "élevé")))
    js = [_T(f"#{sid}-arc", f'{{attr:{{"stroke-dashoffset":{L:.1f}}}}}', '{attr:{"stroke-dashoffset":0}, duration:0.8, ease:"power2.inOut"}', t + 0.2),
          _T(f"#{sid}-ticks", "{opacity:0}", "{opacity:1, duration:0.4}", t + 0.5),
          _T(f"#{sid}-ndl", f'{{rotation:-80, svgOrigin:"{cx} {cy}"}}', f'{{rotation:{ang:.0f}, svgOrigin:"{cx} {cy}", duration:1.4, ease:"power3.inOut"}}', t + 0.5),
          _T(f"#{sid}-hi", "{opacity:0}", "{opacity:0.9, duration:0.4}", t + 1.6)]
    return svg, p.get("subtitle", "risque"), js


@figure("loop")
def loop(sid, t, d, p, pal):
    """A cycle of 3-4 nodes with a dot running round. p: nodes [labels], arabic (bool), subtitle."""
    ink, acc = pal["ink"], pal["accent"]; cx, cy, R = 320, 255, 170; L = 2 * math.pi * R
    nodes = p.get("nodes", ["1", "2", "3"]); n = len(nodes); step = 360 / n
    svg = (f'<circle id="{sid}-ring" cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{ink}" stroke-width="1.5" '
           f'stroke-dasharray="{L:.1f}" stroke-dashoffset="{L:.1f}" transform="rotate(-90 {cx} {cy})"/>')
    for i in range(n):
        a = -90 + step * i + step / 2
        x, y = cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))
        svg += f'<path class="{sid}-ar" d="M -12 -10 L 10 0 L -12 10 Z" fill="{ink}" transform="translate({x:.1f} {y:.1f}) rotate({a + 90:.0f})"/>'
    svg += f'<g id="{sid}-run"><circle cx="{cx}" cy="{cy - R}" r="9" fill="{acc}"/></g>'
    for i, w in enumerate(nodes):
        a = -90 + step * i
        x, y = cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))
        svg += (f'<g class="{sid}-nd"><circle cx="{x:.1f}" cy="{y:.1f}" r="58" fill="{pal["paper"]}" stroke="{ink}" stroke-width="1.5"/>'
                + _lab(pal, round(x, 1), round(y + 12, 1), w, 32, arabic=p.get("arabic", True)) + "</g>")
    laps = max(1, round((d - 1.2) / 1.6))
    js = [_T(f"#{sid}-ring", f'{{attr:{{"stroke-dashoffset":{L:.1f}}}}}', '{attr:{"stroke-dashoffset":0}, duration:1.0, ease:"power2.inOut"}', t + 0.15),
          _T(f".{sid}-nd", '{opacity:0, scale:0.6, transformOrigin:"50% 50%"}', '{opacity:1, scale:1, duration:0.4, ease:"back.out(1.7)", stagger:0.3}', t + 0.3),
          _T(f".{sid}-ar", "{opacity:0}", "{opacity:1, duration:0.3, stagger:0.3}", t + 0.6),
          _T(f"#{sid}-run", f'{{rotation:0, svgOrigin:"{cx} {cy}"}}', f'{{rotation:{360 * laps}, svgOrigin:"{cx} {cy}", duration:{max(d - 1.0, 0.5):.3f}, ease:"none"}}', t + 1.0)]
    return svg, p.get("subtitle", "le cercle"), js


@figure("bars")
def bars(sid, t, d, p, pal):
    """Bars that drain (or grow). p: items [{label, to (0..1), at (abs time, optional)}], grow (bool), subtitle."""
    ink, acc = pal["ink"], pal["accent"]; items = p.get("items", [{"label": "A"}, {"label": "B"}]); n = len(items)
    W_ = 520 / n; bw = min(120, W_ * 0.6)
    parts = [f'<defs><pattern id="{sid}-hatch" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
             f'<line x1="0" y1="0" x2="0" y2="12" stroke="{ink}" stroke-width="1.5"/></pattern></defs>']
    js = []
    for i, it in enumerate(items):
        x = 60 + W_ * i + W_ / 2; to = it.get("to", 0.23)
        y0, h0 = (390, 0) if p.get("grow") else (90, 300)
        y1, h1 = 90 + 300 * (1 - to), 300 * to
        parts.append(f'<rect id="{sid}-lv{i}" x="{x - bw / 2:.1f}" y="{y0}" width="{bw:.1f}" height="{h0}" fill="url(#{sid}-hatch)"/>'
                     f'<rect x="{x - bw / 2:.1f}" y="90" width="{bw:.1f}" height="300" fill="none" stroke="{ink}" stroke-width="1.5"/>'
                     + _lab(pal, round(x, 1), 430, it.get("label", ""))
                     + f'<g id="{sid}-dn{i}">{_lab(pal, round(x, 1), 70, "↑" if p.get("grow") else "↓", 48, False, fill=acc)}</g>')
        at = it.get("at", t + 0.5 + 1.1 * i)
        js += [_T(f"#{sid}-lv{i}", f"{{attr:{{y:{y0}, height:{h0}}}}}", f'{{attr:{{y:{y1:.1f}, height:{h1:.1f}}}, duration:1.1, ease:"power2.inOut"}}', at),
               _T(f"#{sid}-dn{i}", "{opacity:0, y:-10}", '{opacity:1, y:0, duration:0.4, ease:"power2.out"}', at + 0.6)]
    return "".join(parts), p.get("subtitle", ""), js


@figure("axis")
def axis(sid, t, d, p, pal):
    """Two linked nodes (images or labels) with signals travelling between them.
    p: top {img, label}, bottom {img, label}, subtitle. Signals go bottom -> top."""
    ink, acc = pal["ink"], pal["accent"]; parts = []
    for i, (cy, node) in enumerate(((115, p.get("top", {})), (385, p.get("bottom", {})))):
        img = node.get("img")
        inner = (f'<clipPath id="{sid}-cp{i}"><circle cx="250" cy="{cy}" r="95"/></clipPath>'
                 f'<image href="assets/img/{img}" x="155" y="{cy - 95}" width="190" height="190" preserveAspectRatio="xMidYMid slice" clip-path="url(#{sid}-cp{i})"/>') if img else ""
        parts.append(f'<g id="{sid}-n{i}">{inner}<circle cx="250" cy="{cy}" r="95" fill="none" stroke="{ink}" stroke-width="1.5"/>'
                     + _lab(pal, 370, cy + 10, node.get("label", ""), 34, anchor="start") + "</g>")
    parts.append(f'<line id="{sid}-ln" x1="250" y1="290" x2="250" y2="210" stroke="{ink}" stroke-width="1.5" stroke-dasharray="6 6"/>')
    parts += [f'<circle id="{sid}-p{j}" cx="250" cy="290" r="7" fill="{acc}" opacity="0"/>' for j in range(3)]
    reps = max(1, int((d - 1.0) / 0.9))
    js = [_T(f"#{sid}-n1", '{opacity:0, scale:0.85, transformOrigin:"50% 50%"}', '{opacity:1, scale:1, duration:0.5, ease:"power2.out"}', t + 0.1),
          _T(f"#{sid}-n0", '{opacity:0, scale:0.85, transformOrigin:"50% 50%"}', '{opacity:1, scale:1, duration:0.5, ease:"power2.out"}', t + 0.35),
          _T(f"#{sid}-ln", "{opacity:0}", "{opacity:1, duration:0.4}", t + 0.6)]
    js += [_T(f"#{sid}-p{j}", "{attr:{cy:290}, opacity:1}", f'{{attr:{{cy:210}}, opacity:1, duration:0.9, ease:"none", repeat:{reps - 1}}}', t + 0.8 + j * 0.3) for j in range(3)]
    return "".join(parts), p.get("subtitle", ""), js


@figure("pie")
def pie(sid, t, d, p, pal):
    """Share of a whole: ring + hatched slice + big number. p: percent (0-100), label, subtitle."""
    ink, acc = pal["ink"], pal["accent2"]; pct = p.get("percent", 50); cx, cy, r = 320, 170, 140
    L = 2 * math.pi * r; a = 2 * math.pi * pct / 100
    x2, y2 = cx + r * math.sin(a), cy - r * math.cos(a); large = 1 if pct > 50 else 0
    slice_ = f'M {cx} {cy} L {cx} {cy - r} A {r} {r} 0 {large} 1 {x2:.1f} {y2:.1f} Z'
    hatch = "".join(f'<line x1="{x}" y1="{cy - r}" x2="{x}" y2="{cy + r}"/>' for x in range(cx - r, cx + r, 14))
    svg = (f'<defs><clipPath id="{sid}-sl"><path d="{slice_}"/></clipPath></defs>'
           f'<g id="{sid}-hz" clip-path="url(#{sid}-sl)" stroke="{ink}" stroke-width="1.5">{hatch}</g>'
           f'<circle id="{sid}-ring" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ink}" stroke-width="1.5" stroke-dasharray="{L:.1f}" '
           f'stroke-dashoffset="{L:.1f}" transform="rotate(-90 {cx} {cy})"/>'
           f'<g id="{sid}-num">{_lab(pal, cx, cy + r + 150, f"{pct:g}%", 150, False, weight=700, fill=acc)}</g>'
           + _lab(pal, cx, cy + r + 195, p.get("label", "")))
    js = [_T(f"#{sid}-ring", f'{{attr:{{"stroke-dashoffset":{L:.1f}}}}}', '{attr:{"stroke-dashoffset":0}, duration:0.9, ease:"power2.inOut"}', t + 0.15),
          _T(f"#{sid}-hz", "{opacity:0}", '{opacity:1, duration:0.6, ease:"power2.out"}', t + 0.6),
          _T(f"#{sid}-num", '{opacity:0}', '{opacity:1, duration:0.5, ease:"power2.out"}', t + 0.55)]
    return svg, p.get("subtitle", ""), js


def render(name, sid, t, d, p, pal):
    if name not in FIGURES:
        raise SystemExit(f"mg: unknown figure '{name}'. Known: {', '.join(sorted(FIGURES))}")
    return FIGURES[name](sid, t, d, p, pal)


from . import more  # noqa: E402,F401  (registers timeline, steps, counter, before_after, quote)
