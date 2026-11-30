"""The user's script / SRT -> lines -> caption chunks.

Caption TEXT always comes from here (the user's words and spelling), never from Whisper.
A chunk is (ar, lat): an Arabic-script part and a Latin part shown as two stacked lines (Arabic first).
Rules (from the styles): 1-3 words per chunk; split at punctuation; a bilingual chunk only when the
Arabic run is spoken first and both runs are short; no chunk mixes two Latin runs.
Users can override chunking per line in work/chunks.json ({"<line index>": [["ar", "lat"], ...]}).
"""
import re
from .util import read_json, write_json

AR = re.compile(r"[؀-ۿ]")


def parse_srt(text):
    lines, blocks = [], re.split(r"\n\s*\n", text.strip().replace("\r\n", "\n"))
    ts = lambda t: sum(float(x) * m for x, m in zip(t.replace(",", ".").split(":"), (3600, 60, 1)))
    for b in blocks:
        rows = [r for r in b.split("\n") if r.strip()]
        tline = next((r for r in rows if "-->" in r), None)
        if not tline:
            continue
        a, b2 = [ts(x.strip()) for x in tline.split("-->")]
        body = " ".join(r for r in rows[rows.index(tline) + 1:]).strip()
        lines.append({"s": round(a, 3), "e": round(b2, 3), "text": body})
    return lines


def parse_plain(text):
    """Plain script, one spoken line per row (no times: alignment uses Whisper only)."""
    return [{"s": None, "e": None, "text": r.strip()} for r in text.splitlines() if r.strip()]


def runs(text):
    """Split a mixed line into script runs: [('ar'|'lat', 'words ...'), ...] in spoken order."""
    out = []
    for tok in text.split():
        kind = "ar" if AR.search(tok) else "lat"
        if out and out[-1][0] == kind:
            out[-1] = (kind, out[-1][1] + " " + tok)
        else:
            out.append((kind, tok))
    return out


def _split(words, n=3):
    """Split a word list into pieces of <= n words, preferring even sizes and punctuation breaks."""
    pieces, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= n or re.search(r"[،,.!?؟…:;]$", w):
            pieces.append(cur); cur = []
    if cur:
        if pieces and len(cur) == 1 and len(pieces[-1]) < n:
            pieces[-1] += cur
        else:
            pieces.append(cur)
    return [" ".join(p) for p in pieces]


def chunk_line(text, max_words=3):
    chunks = []
    rs = runs(text)
    i = 0
    while i < len(rs):
        kind, words = rs[i]
        parts = _split(words.split(), max_words)
        if kind == "ar":
            nxt = rs[i + 1] if i + 1 < len(rs) else None
            last = parts[-1]
            # bilingual pair: short Arabic piece followed by a short Latin run
            if nxt and nxt[0] == "lat" and len(last.split()) <= 2 and len(nxt[1].split()) <= max_words:
                chunks += [(p, "") for p in parts[:-1]] + [(last, nxt[1])]
                i += 2; continue
            chunks += [(p, "") for p in parts]
        else:
            chunks += [("", p) for p in parts]
        i += 1
    return chunks


def build(lines, overrides=None, max_words=3):
    overrides = overrides or {}
    out = []
    for i, ln in enumerate(lines):
        ch = overrides.get(str(i)) or chunk_line(ln["text"], max_words)
        out.append(dict(ln, chunks=[list(c) for c in ch]))
    return out


def load_script(path):
    text = open(path, encoding="utf-8").read()
    return parse_srt(text) if "-->" in text else parse_plain(text)


def save(path, lines):
    write_json(path, lines)
