"""Project layout, project.json, DECISIONS.md and versioned renders.

<work_root>/projects/<name>/
  project.json   type, style@version, brand, choices, stage status
  DECISIONS.md   every user choice with its date
  source/        raw takes + references (read-only)
  assets/src img clips sfx fonts audio
  work/          words.json, script.json, plan.json, captions_final.json ...
  video/         HyperFrames project (generated)
  renders/       v1.mp4, v2.mp4 ... (never overwritten)
"""
import datetime, os, shutil
from . import config
from .util import read_json, write_json

TYPES = ("talking-head", "voiceover", "motion", "clone-style")
STAGES = ("ingest", "transcribe", "plan", "voice", "cut", "assets", "captions", "build", "sound", "render", "qa", "export")
DIRS = ("source", "assets/src", "assets/img", "assets/clips", "assets/sfx", "assets/fonts", "assets/audio", "work", "video", "renders")


def root(name):
    return os.path.join(config.load()["work_root"], "projects", name)


def create(name, vtype, style, brand, choices=None):
    if vtype not in TYPES:
        raise SystemExit(f"type must be one of {TYPES}")
    p = root(name)
    for d in DIRS:
        os.makedirs(os.path.join(p, d), exist_ok=True)
    tok = read_json(os.path.join(config.find_style(style), "tokens.json"))
    config.find_brand(brand)
    pj = {"name": name, "type": vtype, "style": style, "style_version": tok.get("version"), "brand": brand,
          "created": datetime.date.today().isoformat(), "choices": choices or {},
          "status": {s: "todo" for s in STAGES}, "renders": []}
    write_json(os.path.join(p, "project.json"), pj)
    if not os.path.exists(os.path.join(p, "DECISIONS.md")):
        with open(os.path.join(p, "DECISIONS.md"), "w", encoding="utf-8") as f:
            f.write(f"# {name}: decisions\n\nStyle {style} v{tok.get('version')}, brand {brand}, type {vtype}.\n\n")
    return p


def load(p):
    return read_json(os.path.join(p, "project.json"))


def save(p, pj):
    write_json(os.path.join(p, "project.json"), pj)


def set_status(p, stage, state="done"):
    pj = load(p); pj["status"][stage] = state; save(p, pj)


def choose(p, key, value, why=""):
    """Record a user choice in project.json and DECISIONS.md."""
    pj = load(p); pj["choices"][key] = value; save(p, pj)
    with open(os.path.join(p, "DECISIONS.md"), "a", encoding="utf-8") as f:
        f.write(f"- {datetime.date.today().isoformat()} **{key}** = {value}" + (f": {why}" if why else "") + "\n")


def add_source(p, path):
    """Copy a raw file into source/ (the original is never touched)."""
    dst = os.path.join(p, "source", os.path.basename(path))
    if not os.path.exists(dst):
        shutil.copy2(path, dst)
    return dst


def next_render(p):
    n = len([f for f in os.listdir(os.path.join(p, "renders")) if f.startswith("v") and f.endswith(".mp4")]) + 1
    return os.path.join(p, "renders", f"v{n}.mp4"), n


def paths(p):
    w = lambda *a: os.path.join(p, *a)
    return {"project": p, "work": w("work"), "video": w("video"), "assets": w("video", "assets"), "src": w("assets", "src"),
            "words": w("work", "words.json"), "script": w("work", "script.json"), "plan": w("work", "plan.json"),
            "shots": w("work", "shots.json"), "captions": w("work", "captions_final.json"), "renders": w("renders")}
