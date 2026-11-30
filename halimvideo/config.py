"""Global config (~/.halimvideo/config.json) and where styles / brands are found."""
import os
from .util import read_json, write_json

HOME = os.path.join(os.path.expanduser("~"), ".halimvideo")
CONFIG = os.path.join(HOME, "config.json")
PLUGIN_ROOT = os.environ.get("CLAUDE_PLUGIN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DEFAULTS = {
    "work_root": os.path.join(os.path.expanduser("~"), "HalimVideo"),   # projects/, renders/, temp/ go here
    "exports_dir": None,                 # finished videos are copied here (None = <work_root>/exports)
    "temp_dir": None,                    # Remotion/FFmpeg/HyperFrames temp (None = <work_root>/temp)
    "default_brand": None,
    "whisper_model": "large-v3",         # timings; text comes from the user's script
    "whisper_compute": "int8",
    "min_free_gb_system_drive": 2.0,
    "pexels_api_key": None,              # optional; without it assets are found with the browser
    "user_styles_dir": None,             # extra templates saved by /hv-style-save (None = ~/.halimvideo/styles)
}


def load():
    c = dict(DEFAULTS); c.update(read_json(CONFIG, {}))
    c["exports_dir"] = c["exports_dir"] or os.path.join(c["work_root"], "exports")
    c["temp_dir"] = c["temp_dir"] or os.path.join(c["work_root"], "temp")
    c["user_styles_dir"] = c["user_styles_dir"] or os.path.join(HOME, "styles")
    return c


def save(values):
    c = read_json(CONFIG, {}); c.update(values); write_json(CONFIG, c); return load()


def style_dirs():
    """Built-in templates first, then the user's saved styles (same name = user wins)."""
    return [os.path.join(PLUGIN_ROOT, "templates"), load()["user_styles_dir"]]


def find_style(name):
    hit = None
    for d in style_dirs():
        p = os.path.join(d, name)
        if os.path.exists(os.path.join(p, "tokens.json")): hit = p
    if not hit:
        raise SystemExit(f"halimvideo: style '{name}' not found. Known: {', '.join(list_styles())}")
    return hit


def list_styles():
    out = {}
    for d in style_dirs():
        if os.path.isdir(d):
            for n in sorted(os.listdir(d)):
                if os.path.exists(os.path.join(d, n, "tokens.json")): out[n] = os.path.join(d, n)
    return out


def brand_dirs():
    return [os.path.join(PLUGIN_ROOT, "brands"), os.path.join(HOME, "brands")]


def find_brand(name):
    hit = None
    for d in brand_dirs():
        p = os.path.join(d, name)
        if os.path.exists(os.path.join(p, "brand.json")): hit = p
    if not hit:
        raise SystemExit(f"halimvideo: brand '{name}' not found in {brand_dirs()}")
    return hit
