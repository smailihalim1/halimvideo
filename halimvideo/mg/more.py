"""Additional explainer figures (registered into halimvideo.mg.FIGURES)."""
from . import figure, _T, _lab


@figure("timeline")
def timeline(sid, t, d, p, pal):
    """Dated events on a horizontal line. p: events [{date, label}] (2-5), subtitle."""
    ink, acc = pal["ink"], pal["accent"]; ev = p.get("events", [])[:5]; n = max(len(ev), 1)
    x0, x1, y = 60, 580, 240; step = (x1 - x0) / max(n - 1, 1)
    parts = [f'<line id="{sid}-ax" x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{ink}" stroke-width="1.5"/>']
    for i, e in enumerate(ev):
        x = x0 + step * i if n > 1 else 320
        up = i % 2 == 0
        parts.append(f'<g class="{sid}-ev"><circle cx="{x:.0f}" cy="{y}" r="9" fill="{acc}"/>'
                     + _lab(pal, round(x), y - 40 if up else y + 70, e.get("date", ""), 40, False, weight=700)
                     + _lab(pal, round(x), y - 85 if up else y + 110, e.get("label", ""), 24) + "</g>")
    js = [_T(f"#{sid}-ax", f"{{attr:{{x2:{x0}}}}}", f'{{attr:{{x2:{x1}}}, duration:0.8, ease:"power2.inOut"}}', t + 0.15),
          _T(f".{sid}-ev", "{opacity:0, y:10}", '{opacity:1, y:0, duration:0.4, ease:"power2.out", stagger:0.35}', t + 0.5)]
    return "".join(parts), p.get("subtitle", ""), js


@figure("steps")
def steps(sid, t, d, p, pal):
    """Numbered list that ticks in. p: items [text] (2-5), arabic (bool), subtitle, at [abs times] optional."""
    ink, acc = pal["ink"], pal["accent"]; items = p.get("items", [])[:5]; ar = p.get("arabic", False)
    parts, js = [], []
    for i, txt in enumerate(items):
        y = 70 + i * 85
        num_x, txt_x, anchor = (580, 520, "end") if ar else (60, 120, "start")
        parts.append(f'<g id="{sid}-i{i}"><circle cx="{num_x}" cy="{y}" r="28" fill="none" stroke="{ink}" stroke-width="1.5"/>'
                     + _lab(pal, num_x, y + 12, str(i + 1), 32, False, weight=700, fill=acc)
                     + _lab(pal, txt_x, y + 11, txt, 32, not ar, anchor=anchor, arabic=ar) + "</g>")
        at = (p.get("at") or [None] * 9)[i] or t + 0.3 + 0.45 * i
        js.append(_T(f"#{sid}-i{i}", "{opacity:0, x:%d}" % (16 if ar else -16), '{opacity:1, x:0, duration:0.45, ease:"power2.out"}', at))
    return "".join(parts), p.get("subtitle", ""), js


@figure("counter")
def counter(sid, t, d, p, pal):
    """A number counting up. p: value, prefix, suffix, decimals, label, subtitle."""
    ink, acc = pal["ink"], pal["accent2"]; v = p.get("value", 100); dec = p.get("decimals", 0)
    svg = (f'<text id="{sid}-n" x="320" y="270" text-anchor="middle" font-family="{pal["serif"]}" font-weight="700" font-size="170" fill="{acc}">'
           f'{p.get("prefix", "")}0{p.get("suffix", "")}</text>' + _lab(pal, 320, 340, p.get("label", ""), 30))
    js = [f'(function(){{const o={{v:0}}, el=document.querySelector("#{sid}-n");'
          f'tl.fromTo(o, {{v:0}}, {{v:{v}, duration:{min(1.6, max(d - 0.6, 0.6)):.2f}, ease:"power2.out", '
          f'onUpdate:()=>{{el.textContent="{p.get("prefix", "")}"+o.v.toFixed({dec})+"{p.get("suffix", "")}";}}}}, {t + 0.2:.3f});}})();']
    return svg, p.get("subtitle", ""), js


@figure("before_after")
def before_after(sid, t, d, p, pal):
    """Two images side by side with a wipe. p: before {img, label}, after {img, label}, subtitle."""
    ink = pal["ink"]; parts = []
    for i, key in enumerate(("before", "after")):
        node = p.get(key, {}); x = 30 + i * 300
        parts.append(f'<g id="{sid}-{key}"><clipPath id="{sid}-c{i}"><rect x="{x}" y="40" width="280" height="340" rx="18"/></clipPath>'
                     + (f'<image href="assets/img/{node["img"]}" x="{x}" y="40" width="280" height="340" preserveAspectRatio="xMidYMid slice" clip-path="url(#{sid}-c{i})"/>' if node.get("img") else "")
                     + f'<rect x="{x}" y="40" width="280" height="340" rx="18" fill="none" stroke="{ink}" stroke-width="1.5"/>'
                     + _lab(pal, x + 140, 420, node.get("label", key), 28) + "</g>")
    js = [_T(f"#{sid}-before", "{opacity:0, x:-20}", '{opacity:1, x:0, duration:0.5, ease:"power2.out"}', t + 0.2),
          _T(f"#{sid}-after", "{opacity:0, x:20}", '{opacity:1, x:0, duration:0.5, ease:"power2.out"}', t + 0.8)]
    return "".join(parts), p.get("subtitle", ""), js


@figure("quote")
def quote(sid, t, d, p, pal):
    """A sourced quote with one highlighted keyword. p: text, highlight (word), source, subtitle."""
    ink, acc = pal["ink"], pal["accent"]; text = p.get("text", ""); hl = p.get("highlight")
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) > 26: lines.append(cur.strip()); cur = ""
        cur += w + " "
    lines.append(cur.strip())
    parts = []
    for i, ln in enumerate(lines[:6]):
        if hl and hl in ln:
            ln = ln.replace(hl, f'<tspan fill="{ink}" style="font-weight:700">{hl}</tspan>')
        parts.append(f'<text class="{sid}-l" x="320" y="{90 + i * 52}" text-anchor="middle" font-family="{pal["serif"]}" font-size="38" fill="{ink}">{ln}</text>')
    parts.append(_lab(pal, 320, 90 + len(lines[:6]) * 52 + 40, "— " + p.get("source", ""), 26))
    js = [_T(f".{sid}-l", "{opacity:0}", '{opacity:1, duration:0.35, stagger:0.18}', t + 0.2)]
    return "".join(parts), p.get("subtitle", ""), js
