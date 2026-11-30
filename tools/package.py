"""Build a clean, shareable copy of the plugin + zip.

python tools/package.py <out_dir>
- copies the plugin without caches, egg-info, test caches and the personal brand sheets (sheet.html);
- neutralises personal notes in templates/*/tokens.json (local folder names, reference IDs, approval notes);
- refuses to finish if any personal marker is still found (edit PERSONAL to add yours);
- writes <out_dir>/halimvideo-<version>.zip.
Brand packs (~/.halimvideo/brands) and config are never inside the plugin, so they are never shared.
"""
import json, os, re, shutil, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {"__pycache__", ".pytest_cache", "halimvideo.egg-info", ".git"}
SKIP_FILES = {"sheet.html"}
PERSONAL = [r"halim", r"smaili", r"halis\b", r"OneDrive", r"D:\\\\VideoWork", r"D:\\VideoWork", r"references 1", r"ref4_\w+", r"Brand/"]


def clean_tokens(path):
    t = json.load(open(path, encoding="utf-8"))
    t["status"] = "Built-in halimvideo template."
    t["sourceRefs"] = "Measured from reference reels (not included). Never copy a reference's logo, name, handle, wording or graphics."
    if "approved" in t: t.pop("approved")

    def scrub(v):
        if isinstance(v, dict): return {k: scrub(x) for k, x in v.items()}
        if isinstance(v, list): return [scrub(x) for x in v]
        if isinstance(v, str):
            v = re.sub(r"references 1/?( links? [\d\-, ]+)?", "the reference reels", v)
            v = re.sub(r"References/ref4_\w+[^ ,.;]*", "a reference reel", v)
            v = re.sub(r"ref4_\w+", "the reference", v)
            v = v.replace("Brand/", "")
        return v
    t = scrub(t)
    if isinstance(t.get("scope"), str): t["scope"] = t["scope"].split(". ")[0] + "."
    json.dump(t, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def main(out_dir):
    ver = json.load(open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8"))["version"]
    dst = os.path.join(out_dir, "halimvideo")
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(ROOT, dst, ignore=lambda d, names: [n for n in names if n in SKIP_DIRS or n in SKIP_FILES or n.endswith(".pyc")])
    for d in os.listdir(os.path.join(dst, "templates")):
        p = os.path.join(dst, "templates", d, "tokens.json")
        if os.path.exists(p): clean_tokens(p)
    hits = []
    for base, _, files in os.walk(dst):
        for f in files:
            if f.endswith((".md", ".json", ".py", ".css", ".html", ".txt", ".toml")):
                txt = open(os.path.join(base, f), encoding="utf-8", errors="ignore").read()
                for pat in PERSONAL:
                    for m in re.finditer(pat, txt, 0 if pat == "Brand/" else re.I):   # 'brand/style' in prose is fine
                        if f == "package.py": break
                        hits.append(f"{os.path.relpath(os.path.join(base, f), dst)}: {m.group(0)}")
    if hits:
        print("PERSONAL MARKERS LEFT - not zipped:"); [print("  ", h) for h in hits[:40]]; sys.exit(1)
    z = os.path.join(out_dir, f"halimvideo-{ver}.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for base, _, files in os.walk(dst):
            for f in files:
                full = os.path.join(base, f); zf.write(full, os.path.relpath(full, out_dir))
    print(z, f"{os.path.getsize(z) / 2**20:.1f} MB")


if __name__ == "__main__":
    main(sys.argv[1])
