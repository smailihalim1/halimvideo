"""Project-level stages. Each reads/writes the project folder (see project.py) and records status.

voice      source take -> work/voice_full.wav (preset from project choices / brand default)
transcribe source take -> work/words.json (Whisper; timings only)
plan       script + words (onsets corrected on the clean voice) + work/shots.json -> work/plan.json + CAPTIONS.md
media      voice_full -> work/voice_cut.wav ; face shots -> assets/clips/face_<n>.mp4 (same cuts, lip sync)
build      plan + style look + brand -> video/ (HyperFrames)
sound      voice_cut + ticks + hook + sfx_events + music -> video/assets/audio/mix.wav
render     npx hyperframes render -> renders/vN.mp4 (TEMP on the work drive)
qa         checks on the render (qa.check) -> work/qa.json
export     copy the approved render + CREDITS.txt to the exports folder
"""
import os, shutil, subprocess
from . import config, project as P, transcribe as T, voice as VO, cut as CU, script as SC, captions as CA, build as B, sound as SO, qa as Q, assets as A
from .util import read_json, write_json, probe


def _style(pj):
    """A project may use its own draft style folder (clone-style): choices.style_dir wins over the named template."""
    d = pj.get("choices", {}).get("style_dir")
    return d if d and os.path.exists(os.path.join(d, "tokens.json")) else config.find_style(pj["style"])


def _brand(pj):
    d = config.find_brand(pj["brand"]); b = read_json(os.path.join(d, "brand.json")); b["_dir"] = d; return b


def source_take(p):
    pj = P.load(p); src = pj["choices"].get("source")
    if not src:
        raise SystemExit("no source take recorded: run `halimvideo ingest` first")
    return os.path.join(p, "source", src)


def ingest(p, raw=None, script_file=None):
    if raw:
        dst = P.add_source(p, raw); P.choose(p, "source", os.path.basename(dst))
        info = probe(dst); write_json(os.path.join(p, "work", "probe.json"), info)
    if script_file:
        dst = P.add_source(p, script_file); P.choose(p, "script", os.path.basename(dst))
    P.set_status(p, "ingest")


def voice(p, preset=None):
    pj = P.load(p); b = _brand(pj)
    preset = preset or pj["choices"].get("voice_preset") or b.get("voice", {}).get("default_preset", "denoise")
    rep = VO.process(source_take(p), os.path.join(p, "work", "voice_full.wav"), preset, os.path.join(p, "work", "voice_work"))
    P.choose(p, "voice_preset", preset); write_json(os.path.join(p, "work", "voice_report.json"), rep); P.set_status(p, "voice")
    return rep


def transcribe(p, language=None, prompt=None):
    pj = P.load(p); c = config.load(); b = _brand(pj)
    language = language or b.get("language", {}).get("whisper", "ar")
    w = T.transcribe(source_take(p), os.path.join(p, "work", "words.json"), language, c["whisper_model"], c["whisper_compute"], prompt)
    P.set_status(p, "transcribe"); return len(w)


def plan(p, max_pause=None):
    pj = P.load(p); tok = read_json(os.path.join(_style(pj), "tokens.json"))
    words = read_json(os.path.join(p, "work", "words.json"))
    # word starts are found on the cleanest voice available: voice_timing.wav (a denoise pass made only for
    # timing when the user keeps the raw voice on a noisy take) else the voice actually used.
    clean = os.path.join(p, "work", "voice_timing.wav")
    if not os.path.exists(clean): clean = os.path.join(p, "work", "voice_full.wav")
    words, thr = T.correct_onsets(words, clean)
    write_json(os.path.join(p, "work", "words_onset.json"), words)
    max_pause = max_pause or pj["choices"].get("max_pause") or tok.get("pace", {}).get("maxPauseS", 0.45)
    segs = CU.segments(words, max_pause=float(max_pause))
    lines = SC.load_script(os.path.join(p, "source", pj["choices"]["script"]))
    for wrong, right in _brand(pj).get("spelling", {}).items():      # brand spelling fixes (e.g. هاكو -> هاكا)
        for ln in lines: ln["text"] = ln["text"].replace(wrong, right)
    lines = SC.build(lines, read_json(os.path.join(p, "work", "chunks.json"), {}))
    shots = read_json(os.path.join(p, "work", "shots.json"), [])
    pl = CA.plan(lines, words, segs, shots)
    write_json(os.path.join(p, "work", "plan.json"), pl)
    write_json(os.path.join(p, "work", "script.json"), lines)
    open(os.path.join(p, "CAPTIONS.md"), "w", encoding="utf-8").write(CA.review_md(pl["groups"], f"{pj['name']}: caption check"))
    P.set_status(p, "plan"); P.set_status(p, "captions", "review"); return pl


def media(p, face_vf=None):
    pj = P.load(p); pl = read_json(os.path.join(p, "work", "plan.json"))
    CU.apply_audio(os.path.join(p, "work", "voice_full.wav"), pl["segs"], os.path.join(p, "work", "voice_cut.wav"))
    faces = [s for s in pl["shots"] if s["kind"] == "face"]
    if faces:
        vf = face_vf or pj["choices"].get("face_vf") or "fps=30,crop=iw:iw*1.25:0:(ih-iw*1.25)*0.4,scale=580:-2"
        fc = os.path.join(p, "work", "face_cut.mp4"); CU.apply_video(source_take(p), pl["segs"], fc, vf)
        clips = os.path.join(p, "video", "assets", "clips"); os.makedirs(clips, exist_ok=True)
        times = [s["s"] for s in pl["shots"]] + [pl["voice_end"] + 2.4]
        for n, s in enumerate(faces):
            i = pl["shots"].index(s); d = times[i + 1] - s["s"] + 0.2
            name = f"face_{n}.mp4"; CU.excerpt(fc, s["s"], d, os.path.join(clips, name)); s["src"] = name
        write_json(os.path.join(p, "work", "plan.json"), pl)
    P.set_status(p, "cut")


def build(p):
    pj = P.load(p); sd = _style(pj); b = _brand(pj)
    look = B.Look(sd); pl = read_json(os.path.join(p, "work", "plan.json"))
    img = os.path.join(p, "video", "assets", "img"); os.makedirs(img, exist_ok=True)
    for key, fname in (("badge", "badge.png"), ("end_card", "profile.png")):
        src = os.path.join(b["_dir"], b.get(key, {}).get("image", fname))
        if b.get(key, {}).get("enabled") and os.path.exists(src): shutil.copy2(src, os.path.join(img, fname))
    for k in ("badge", "end_card"):
        if k in pj["choices"]: b.setdefault(k, {})["enabled"] = pj["choices"][k]
    r = B.build(pl, look, b, os.path.join(p, "video"), fonts_src=os.path.join(sd, "fonts"))
    pl["story_len"], pl["total"] = r["story_len"], r["total"]; pl["shots_timed"] = r["shots"]
    write_json(os.path.join(p, "work", "plan.json"), pl)
    write_json(os.path.join(p, "work", "captions_final.json"), pl["groups"])
    P.set_status(p, "build"); return r


def sound(p):
    pj = P.load(p); b = _brand(pj); tok = read_json(os.path.join(_style(pj), "tokens.json"))
    pl = read_json(os.path.join(p, "work", "plan.json")); ch = pj["choices"]
    sfx = os.path.join(b["_dir"], "sfx")
    tick = os.path.join(sfx, b.get("sound", {}).get("tick", "")) if ch.get("ticks", b.get("sound", {}).get("ticks")) else None
    hook = None
    if ch.get("hook_sound", b.get("sound", {}).get("hook")):
        raw_hook = os.path.join(sfx, b["sound"]["hook"]); hook = os.path.join(p, "video", "assets", "sfx", "hook_short.wav")
        os.makedirs(os.path.dirname(hook), exist_ok=True)
        if not os.path.exists(hook): SO.trim_to_hit(raw_hook, hook)
    events = read_json(os.path.join(p, "work", "sfx_events.json"), [])
    for e in events:
        if not os.path.isabs(e["file"]): e["file"] = os.path.join(p, e["file"])
    out = os.path.join(p, "video", "assets", "audio", "mix.wav"); os.makedirs(os.path.dirname(out), exist_ok=True)
    SO.mix(os.path.join(p, "work", "voice_cut.wav"), pl["total"], out, pl["groups"], tick, hook=hook, events=events,
           music=ch.get("music"), lufs=tok.get("audio", {}).get("lufs", -14), work=os.path.join(p, "work"))
    P.set_status(p, "sound"); return out


def render(p, quality="delivery"):
    c = config.load(); os.makedirs(c["temp_dir"], exist_ok=True)
    fps = str(read_json(os.path.join(_style(P.load(p)), "tokens.json")).get("frame", {}).get("fps", 30))
    out, n = P.next_render(p)
    env = dict(os.environ, TEMP=c["temp_dir"], TMP=c["temp_dir"])
    subprocess.run(["npx", "hyperframes", "render", "-o", out, "-f", fps, "-q", quality], cwd=os.path.join(p, "video"), env=env,
                   check=True, shell=os.name == "nt")
    pj = P.load(p); pj["renders"].append({"v": n, "file": out}); P.save(p, pj); P.set_status(p, "render")
    return out


def qa(p, video=None):
    pj = P.load(p); tok = read_json(os.path.join(_style(pj), "tokens.json"))
    video = video or P.load(p)["renders"][-1]["file"]
    fr = tok.get("frame", {})
    r = Q.check(video, {"w": fr.get("w", 1080), "h": fr.get("h", 1920), "fps": fr.get("fps", 30),
                        "lufs": tok.get("audio", {}).get("lufs", -14), "tp": tok.get("audio", {}).get("truePeakDbtp", -1.0)},
                os.path.join(p, "work"))
    write_json(os.path.join(p, "work", "qa.json"), r); P.set_status(p, "qa", "done" if r["pass"] else "issues"); return r


def loudness_fix(p, video=None):
    pj = P.load(p); tok = read_json(os.path.join(_style(pj), "tokens.json"))
    video = video or pj["renders"][-1]["file"]
    db = Q.loudness_fix_db(video, tok.get("audio", {}).get("lufs", -14))
    if abs(db) >= 0.2: SO.gain(os.path.join(p, "video", "assets", "audio", "mix.wav"), db)
    return db


def export(p, name=None):
    c = config.load(); pj = P.load(p); last = pj["renders"][-1]["file"]
    os.makedirs(c["exports_dir"], exist_ok=True); name = name or pj["name"]
    dst = os.path.join(c["exports_dir"], f"{name}.mp4"); shutil.copy2(last, dst)
    if os.path.exists(os.path.join(p, "work", "credits.json")):
        A.credits_txt(p, os.path.join(c["exports_dir"], f"{name}_CREDITS.txt"))
    P.set_status(p, "export"); return dst
