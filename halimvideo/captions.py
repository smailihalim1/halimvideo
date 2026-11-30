"""Align the user's script (lines -> chunks) to Whisper word timings and place shots.

Inputs
- lines: script.build(...) output (text from the user, chunks per line, optional SRT times in RAW time)
- words: Whisper words with corrected onsets (RAW time)
- segs : cut segments (cut.segments) -> everything is converted to CUT time
- shots: [{"line": i, "chunk": j, "kind": ..., ...}] the beat sheet (work/shots.json)

Output plan: {"segs", "groups": [{ar, lat, s, e, line, words:[{ln, w, t}]}], "shots": [{..., s}], "voice_end"}
Words appear on their spoken time (word-by-word build like the references); a group's first word is at
its start; every word lands at least 0.1 s before the group ends.
"""
from .cut import mapper, length


def _nwords(c):
    return len((c[0] + " " + c[1]).split())


def _owners(words, lines):
    if all(l.get("s") is not None for l in lines):
        def ov(w, l):
            return min(w["e"], l["e"]) - max(w["s"], l["s"]) - 0.001 * abs(w["s"] - l["s"])
        return [max(range(len(lines)), key=lambda i: ov(w, lines[i])) for w in words]
    # plain script: share words between lines in proportion to their word counts
    counts = [sum(_nwords(c) for c in l["chunks"]) for l in lines]
    tot, n, out, acc = sum(counts), len(words), [], 0
    bounds = []
    for c in counts:
        acc += c; bounds.append(acc / tot * n)
    li = 0
    for k in range(n):
        while li < len(bounds) - 1 and k >= bounds[li]: li += 1
        out.append(li)
    return out


def plan(lines, words, segs, shots=(), first_at_zero=True, min_gap=0.3, word_gap=0.12):
    ws = sorted(words, key=lambda w: w["s"]); m = mapper(segs)
    owner = _owners(ws, lines)
    shot_at = {(s["line"], s["chunk"]): s for s in shots}
    groups, out_shots = [], []
    for li, ln in enumerate(lines):
        lw = [w for w, o in zip(ws, owner) if o == li]
        if not lw:
            raise SystemExit(f"captions: no spoken words found for line {li + 1}: {ln['text']!r}")
        nc = sum(_nwords(c) for c in ln["chunks"]); nw = len(lw); k = 0
        line_end = m(max(w["e"] for w in lw))
        for ci, c in enumerate(ln["chunks"]):
            idx = min(nw - 1, int(k * nw / nc)); t = m(lw[idx]["s"])
            if li == 0 and ci == 0 and first_at_zero: t = 0.0          # frame 0 is the thumbnail
            if ci > 0 and t < groups[-1]["s"] + min_gap: t = min(groups[-1]["s"] + min_gap, line_end - 0.2)
            wl = [("ar", x) for x in c[0].split()] + [("lat", x) for x in c[1].split()]   # Arabic is spoken first
            wt = []
            for j, (lnk, x) in enumerate(wl):
                tw = t if j == 0 else max(m(lw[min(nw - 1, int((k + j) * nw / nc))]["s"]), wt[-1]["t"] + word_gap)
                kw = x.startswith("*")           # '*word' in the script marks the chunk's keyword
                wt.append({"ln": lnk, "w": x.lstrip("*"), "t": round(tw, 3), **({"kw": True} if kw else {})})
            k += _nwords(c)
            groups.append({"ar": c[0], "lat": c[1], "s": round(t, 3), "line_end": round(line_end, 3), "line": li, "chunk": ci, "words": wt})
            if (li, ci) in shot_at:
                out_shots.append(dict(shot_at[(li, ci)], s=round(t, 3)))
    for i, g in enumerate(groups):
        nxt = groups[i + 1] if i + 1 < len(groups) else None
        if nxt is None:
            g["e"] = round(g["line_end"] + 0.4, 3)
        elif nxt["line"] != g["line"]:
            g["e"] = round(min(nxt["s"], max(g["line_end"] + 0.35, g["s"] + 0.4)), 3)
        else:
            g["e"] = nxt["s"]
        n = len(g["words"])
        for j, w in enumerate(g["words"]):
            if w["t"] > g["e"] - 0.1:
                w["t"] = round(g["s"] + (g["e"] - g["s"] - 0.1) * j / max(n, 1), 3)
    return {"segs": segs, "cut_len": length(segs), "groups": groups, "shots": out_shots,
            "voice_end": round(m(ws[-1]["e"]), 3)}


def review_md(groups, title="Caption check"):
    """The list the user approves before the final render (checkpoint 2)."""
    rows = [f"# {title}", "", "Time is in the cut video. Text is the script's, word for word.", ""]
    for i, g in enumerate(groups, 1):
        rows.append(f"{i}. {g['s']:.1f}s  {g['ar']} {('*' + g['lat'] + '*') if g['lat'] else ''}".rstrip())
    return "\n".join(rows) + "\n"
