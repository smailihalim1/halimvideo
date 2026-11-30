"""Unit tests for halimvideo (no media tools needed except numpy/soundfile/Pillow)."""
import json, os, sys, tempfile
import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from halimvideo import script, captions, cut, tokens, mg, transcribe, build  # noqa: E402


SRT = """1
00:00:00,200 --> 00:00:01,100
خرجت une étude

2
00:00:01,850 --> 00:00:04,350
تزيدلك le risque تاع la dépression
"""


def test_srt_and_chunks():
    lines = script.build(script.parse_srt(SRT))
    assert lines[0]["chunks"] == [["خرجت", "une étude"]]
    assert lines[1]["chunks"] == [["تزيدلك", "le risque"], ["تاع", "la dépression"]]
    assert abs(lines[1]["s"] - 1.85) < 1e-6


def test_chunk_max_three_words():
    for a, b in script.chunk_line("هوما مديورين باش تقعد غير تزيد تاكل منهم"):
        assert len((a + " " + b).split()) <= 3


def test_segments_and_mapper():
    words = [{"s": 0.0, "e": 0.5, "w": "a"}, {"s": 0.6, "e": 1.0, "w": "b"}, {"s": 3.0, "e": 3.5, "w": "c"}]
    segs = cut.segments(words, max_pause=0.45)
    assert len(segs) == 2
    m = cut.mapper(segs)
    assert m(0.6) == 0.6 and m(3.0) < 1.6                       # the 2 s pause collapsed to 0.3 s


def test_plan_first_word_at_zero_and_order():
    lines = script.build(script.parse_srt(SRT))
    words = [{"s": 0.25, "e": 0.6, "w": "x"}, {"s": 0.6, "e": 1.1, "w": "y"}, {"s": 1.9, "e": 2.4, "w": "z"},
             {"s": 2.4, "e": 3.0, "w": "q"}, {"s": 3.0, "e": 3.6, "w": "r"}, {"s": 3.6, "e": 4.3, "w": "s"}]
    segs = cut.segments(words)
    pl = captions.plan(lines, words, segs, [{"line": 1, "chunk": 1, "kind": "mg", "mg": "gauge"}])
    g = pl["groups"]
    assert g[0]["s"] == 0.0 and g[0]["words"][0]["t"] == 0.0
    assert all(g[i]["s"] < g[i + 1]["s"] for i in range(len(g) - 1))
    assert pl["shots"][0]["s"] == g[2]["s"]
    for x in g:
        assert all(w["t"] <= x["e"] - 0.1 + 1e-6 or w["t"] == x["s"] for w in x["words"])


def test_onset_correction_skips_leading_silence():
    sr = 48000; x = np.zeros(sr * 2, dtype=np.float32)
    x[int(1.2 * sr):int(1.8 * sr)] = 0.3 * np.sin(np.arange(int(0.6 * sr)) * 2 * np.pi * 200 / sr)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "v.wav"); sf.write(p, x, sr)
        out, _ = transcribe.correct_onsets([{"s": 0.4, "e": 1.8, "w": "w"}], p)
        assert 1.15 <= out[0]["s"] <= 1.25


def test_tokens_validator_catches_case_duplicates():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "t.json")
        open(p, "w", encoding="utf-8").write('{"name":"x","version":"1.0","frame":{"w":1080,"h":1920,"fps":30},"color":{},"font":{},'
                                             '"pace":{"chapters":[3,6],"chapterS":[8,14]},"audio":{"lufs":-14}}')
        assert any("case" in e for e in tokens.validate(p))


def test_all_templates_valid():
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates")
    for n in os.listdir(root):
        assert tokens.validate(os.path.join(root, n, "tokens.json")) == [], n


PAL = {"ink": "#111", "accent": "#a0a", "accent2": "#556", "paper": "#fff", "serif": "Bodoni Moda", "sans_ar": "Noto Sans Arabic"}


def test_every_figure_renders():
    params = {"compare": {"a_label": "A", "b_label": "B"}, "loop": {"nodes": ["a", "b", "c"]}, "bars": {"items": [{"label": "v"}]},
              "axis": {"top": {"label": "t"}, "bottom": {"label": "b"}}, "pie": {"percent": 30}, "timeline": {"events": [{"date": "1900", "label": "x"}]},
              "steps": {"items": ["one", "two"]}, "counter": {"value": 42}, "before_after": {}, "quote": {"text": "hello world", "source": "x"}, "gauge": {}}
    for name, fn in mg.FIGURES.items():
        svg, sub, js = mg.render(name, "s01", 1.0, 3.0, params.get(name, {}), PAL)
        assert svg and isinstance(js, list) and all("tl." in j or "function" in j for j in js), name


def test_build_writes_project(tmp_path):
    from PIL import Image
    tdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates", "atlas-plates")
    video = tmp_path / "video"; img = video / "assets" / "img"; img.mkdir(parents=True)
    Image.new("RGB", (1200, 800), (200, 200, 200)).save(img / "a.jpg")
    plan = {"voice_end": 1.0, "groups": [{"ar": "خرجت", "lat": "une étude", "s": 0.0, "e": 2.0, "line": 0, "chunk": 0,
                                         "words": [{"ln": "ar", "w": "خرجت", "t": 0.0}, {"ln": "lat", "w": "une", "t": 0.5}, {"ln": "lat", "w": "étude", "t": 0.8}]}],
            "shots": [{"kind": "card", "img": "a.jpg", "s": 0.0}, {"kind": "full", "img": "a.jpg", "title": "TITRE", "s": 1.5},
                      {"kind": "mg", "mg": "pie", "params": {"percent": 50}, "s": 2.5}]}
    r = build.build(plan, build.Look(tdir), {"end_card": {"enabled": False}}, str(video))
    assert (video / "index.html").exists() and (video / "compositions" / "story.html").exists()
    story = (video / "compositions" / "story.html").read_text(encoding="utf-8")
    assert "FIG. 1." in story and 'window.__timelines["story"]' in story
    assert r["total"] == r["story_len"]                                   # no end card
    assert any("figure" in w for w in r["warnings"])                        # pie on screen < 2 s
