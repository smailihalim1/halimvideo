"""Style token files: load with duplicate-key detection, validate, bump version with a changelog line.

A style's tokens.json is the source of truth for every value used in a video. Rules:
- every edit reads tokens first and takes values from them (no retyping);
- a request that conflicts with the tokens -> point out the conflict and ASK;
- change tokens only when the user asks; bump the version and add a changelog entry.
"""
import datetime, json

REQUIRED = {
    "name": str, "version": str, "frame": dict, "color": dict, "font": dict, "pace": dict, "audio": dict,
}
FRAME_KEYS = ("w", "h", "fps")


class DuplicateKey(Exception):
    pass


def _no_dupes(pairs):
    seen, lower = {}, {}
    for k, v in pairs:
        if k in seen:
            raise DuplicateKey(f"duplicate key '{k}'")
        if k.lower() in lower:   # PowerShell's ConvertFrom-Json is case-insensitive: 'chapters' vs 'chapterS' breaks it
            raise DuplicateKey(f"keys '{lower[k.lower()]}' and '{k}' differ only in case")
        seen[k] = v; lower[k.lower()] = k
    return seen


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=_no_dupes)


def validate(path):
    """Return a list of problems (empty = valid)."""
    try:
        t = load(path)
    except DuplicateKey as e:
        return [f"{path}: {e} (JSON readers keep only one value; rename or merge it)"]
    except json.JSONDecodeError as e:
        return [f"{path}: not valid JSON: {e}"]
    probs = []
    for k, typ in REQUIRED.items():
        if k not in t:
            probs.append(f"missing '{k}'")
        elif not isinstance(t[k], typ):
            probs.append(f"'{k}' should be {typ.__name__}")
    fr = t.get("frame", {})
    for k in FRAME_KEYS:
        if k not in fr: probs.append(f"frame.{k} missing")
    if "lufs" not in t.get("audio", {}): probs.append("audio.lufs missing (loudness target)")
    for k, v in t.get("color", {}).items():
        if isinstance(v, str) and v.startswith("#") and len(v) not in (4, 7, 9):
            probs.append(f"color.{k} = {v} is not a hex colour")
    return probs


def bump(path, change, part="minor"):
    t = load(path)
    major, minor = (t.get("version", "0.0").split(".") + ["0"])[:2]
    t["version"] = f"{int(major) + 1}.0" if part == "major" else f"{major}.{int(minor) + 1}"
    t.setdefault("changelog", {})
    t["changelog"] = {t["version"]: f"{datetime.date.today().isoformat()}: {change}", **t["changelog"]}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(t, f, ensure_ascii=False, indent=2)
    return t["version"]
