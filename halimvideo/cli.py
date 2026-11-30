"""halimvideo command line. Run as:  python -m halimvideo <command> ...   (skills call it this way)

Project commands take --project <name or path>.
"""
import argparse, json, os, shutil, sys
from . import config, project as P, pipeline as PL, tokens as TK, measure as M, mg, assets as A, sound as SO, qa as Q
from .util import read_json, write_json


def _proj(v):
    return v if os.path.isdir(v) else P.root(v)


def cmd_setup(a):
    vals = {k: v for k, v in (("work_root", a.work_root), ("exports_dir", a.exports_dir), ("default_brand", a.brand)) if v}
    c = config.save(vals) if vals else config.load()
    print(json.dumps(c, indent=1, ensure_ascii=False))
    checks = []
    for tool in ("ffmpeg", "ffprobe", "node", "npx", "yt-dlp"):
        checks.append((tool, bool(shutil.which(tool))))
    for mod in ("numpy", "soundfile", "PIL", "faster_whisper", "demucs"):
        try:
            __import__(mod); checks.append((mod, True))
        except Exception:
            checks.append((mod, False))
    try:
        import ctranslate2; checks.append((f"ctranslate2 {ctranslate2.__version__} (4.6.0 recommended on CPU)", True))
    except Exception:
        checks.append(("ctranslate2", False))
    for name, ok in checks:
        print(("OK   " if ok else "MISSING ") + name)
    if os.name == "nt":
        free = shutil.disk_usage(os.path.splitdrive(os.environ.get("SystemDrive", "C:"))[0] + "\\").free / 2**30
        print(f"system drive free: {free:.1f} GB" + ("  <- low: keep work_root on another drive" if free < c["min_free_gb_system_drive"] else ""))


def cmd_styles(a):
    for n, d in config.list_styles().items():
        t = read_json(os.path.join(d, "tokens.json")); print(f"{n:16s} v{t.get('version')}  {t.get('scope', '')[:80]}  ({d})")


def cmd_brands(a):
    for d in config.brand_dirs():
        if os.path.isdir(d):
            for n in sorted(os.listdir(d)):
                if os.path.exists(os.path.join(d, n, "brand.json")): print(f"{n:16s} {os.path.join(d, n)}")


def cmd_new(a):
    p = P.create(a.name, a.type, a.style, a.brand or config.load()["default_brand"])
    if a.raw or a.script: PL.ingest(p, a.raw, a.script)
    print(p)


def cmd_status(a):
    p = _proj(a.project); pj = P.load(p)
    print(f"{pj['name']}  type={pj['type']}  style={pj['style']} v{pj['style_version']}  brand={pj['brand']}")
    for k, v in pj["status"].items(): print(f"  {k:11s} {v}")
    for r in pj["renders"]: print(f"  render v{r['v']}: {r['file']}")
    print("choices:", json.dumps(pj["choices"], ensure_ascii=False))


def cmd_choose(a):
    v = a.value
    if v in ("true", "false"): v = v == "true"
    P.choose(_proj(a.project), a.key, v, a.why or ""); print("recorded")


def cmd_stage(a):
    p = _proj(a.project); st = a.stage
    if st == "ingest": PL.ingest(p, a.raw, a.script)
    elif st == "voice": print(json.dumps(PL.voice(p, a.preset), indent=1))
    elif st == "transcribe": print(PL.transcribe(p, a.language, a.prompt), "words")
    elif st == "plan":
        pl = PL.plan(p); print(f"cut {pl['cut_len']}s, voice ends {pl['voice_end']}s, {len(pl['groups'])} caption groups, {len(pl['shots'])} shots")
        print(open(os.path.join(p, "CAPTIONS.md"), encoding="utf-8").read())
    elif st == "media": PL.media(p); print("voice cut + face clips done")
    elif st == "build":
        r = PL.build(p); print(f"story {r['story_len']}s, total {r['total']}s"); [print("WARNING:", w) for w in r["warnings"]]
    elif st == "sound": print(PL.sound(p))
    elif st == "render": print(PL.render(p, a.quality))
    elif st == "qa": print(json.dumps(PL.qa(p), indent=1, ensure_ascii=False, default=str))
    elif st == "loudness-fix": print(f"mix adjusted by {PL.loudness_fix(p)} dB: re-render")
    elif st == "export": print(PL.export(p, a.name))


def cmd_validate(a):
    files = a.files or [os.path.join(d, "tokens.json") for d in config.list_styles().values()]
    bad = 0
    for f in files:
        probs = TK.validate(f); bad += bool(probs)
        print(("OK  " if not probs else "BAD ") + f); [print("    -", x) for x in probs]
    sys.exit(1 if bad else 0)


def cmd_measure(a):
    src = a.video
    if src.startswith("http"): src = M.download(src, a.out)
    print(json.dumps(M.measure(src, a.out, a.words), indent=1))


def cmd_style_save(a):
    """Save a style template into the user's styles dir: copies a template folder (tokens/look/css/fonts),
    sets name/version/source and refuses to overwrite unless --force."""
    src = config.find_style(a.base) if not os.path.isdir(a.base) else a.base
    dst = os.path.join(config.load()["user_styles_dir"], a.name)
    if os.path.exists(dst) and not a.force:
        raise SystemExit(f"{dst} exists: pass --force to replace it (the old one is kept as {a.name}.bak)")
    if os.path.exists(dst): shutil.move(dst, dst + ".bak")
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("*.bak", "__pycache__"))
    t = TK.load(os.path.join(dst, "tokens.json")); t["name"] = a.name; t["version"] = "1.0"
    t["status"] = "saved from " + (a.source or src); t.setdefault("changelog", {})["1.0"] = f"saved by /hv-style-save from {a.source or src}"
    if a.measure: t["measured"] = read_json(a.measure)
    write_json(os.path.join(dst, "tokens.json"), t)
    print(dst)


def cmd_mg(a):
    for n, fn in sorted(mg.FIGURES.items()): print(f"{n:14s} {(fn.__doc__ or '').strip().splitlines()[0]}")


def cmd_hit(a):
    print(json.dumps(SO.find_hit(a.file)))


def cmd_assets(a):
    p = _proj(a.project)
    if a.action == "wikimedia-search": print(json.dumps(A.wikimedia_search(a.query), indent=1, ensure_ascii=False))
    elif a.action == "wikimedia": print(A.wikimedia_download(p, a.query, a.name, a.licence, a.credit))
    elif a.action == "pexels": print(A.pexels_download(p, a.query, a.name))
    elif a.action == "pexels-search":
        key = config.load()["pexels_api_key"]
        if not key: raise SystemExit("no pexels_api_key in config: search in the browser instead")
        for x in A.pexels_search(a.query, key): print(x["id"], x.get("alt", "")[:90])
    elif a.action == "prepare":
        img = os.path.join(p, "video", "assets", "img")
        for f in sorted(os.listdir(os.path.join(p, "assets", "src"))):
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")): print(A.prepare(os.path.join(p, "assets", "src", f), img))
    elif a.action == "cutout": print(A.cutout(os.path.join(p, "video", "assets", "img", a.name), os.path.join(p, "video")))
    elif a.action == "sheet":
        src = os.path.join(p, "assets", "src"); fs = [os.path.join(src, f) for f in sorted(os.listdir(src)) if f.lower().endswith((".jpg", ".png"))]
        print(A.contact_sheet(fs, os.path.join(p, "work", "assets_sheet.jpg")))
    elif a.action == "credits": print(A.credits_txt(p, os.path.join(p, "CREDITS.txt")))


def cmd_clients(a):
    from . import clients as C
    for cid, c in C.list_clients().items():
        print(f"{cid:16s} {c.get('status', ''):14s} {c.get('name', '')}  [brand: {c.get('brand')}, style: {c.get('default_style')}]")
        if a.series:
            for sid, s in C.list_series(cid).items():
                print(f"    {sid:22s} {s.get('status', ''):10s} style={s.get('style')}  {s.get('summary', '')[:70]}")


def cmd_client_new(a):
    from . import clients as C
    print(C.new_client(a.id, a.name, a.kind))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="halimvideo"); sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("clients"); s.add_argument("--series", action="store_true"); s.set_defaults(fn=cmd_clients)
    s = sub.add_parser("client-new"); s.add_argument("id"); s.add_argument("--name", required=True); s.add_argument("--kind", default="client"); s.set_defaults(fn=cmd_client_new)
    s = sub.add_parser("setup"); s.add_argument("--work-root"); s.add_argument("--exports-dir"); s.add_argument("--brand"); s.set_defaults(fn=cmd_setup)
    sub.add_parser("styles").set_defaults(fn=cmd_styles); sub.add_parser("brands").set_defaults(fn=cmd_brands)
    sub.add_parser("mg-list").set_defaults(fn=cmd_mg)
    s = sub.add_parser("new"); s.add_argument("name"); s.add_argument("--type", required=True, choices=P.TYPES); s.add_argument("--style", required=True)
    s.add_argument("--brand"); s.add_argument("--raw"); s.add_argument("--script"); s.set_defaults(fn=cmd_new)
    s = sub.add_parser("status"); s.add_argument("--project", required=True); s.set_defaults(fn=cmd_status)
    s = sub.add_parser("choose"); s.add_argument("--project", required=True); s.add_argument("key"); s.add_argument("value"); s.add_argument("--why"); s.set_defaults(fn=cmd_choose)
    s = sub.add_parser("stage"); s.add_argument("stage", choices=["ingest", "voice", "transcribe", "plan", "media", "build", "sound", "render", "qa", "loudness-fix", "export"])
    s.add_argument("--project", required=True); s.add_argument("--raw"); s.add_argument("--script"); s.add_argument("--preset", choices=["raw", "denoise", "studio"])
    s.add_argument("--language"); s.add_argument("--prompt"); s.add_argument("--quality", default="delivery"); s.add_argument("--name"); s.set_defaults(fn=cmd_stage)
    s = sub.add_parser("validate"); s.add_argument("files", nargs="*"); s.set_defaults(fn=cmd_validate)
    s = sub.add_parser("measure"); s.add_argument("video"); s.add_argument("--out", required=True); s.add_argument("--words"); s.set_defaults(fn=cmd_measure)
    s = sub.add_parser("style-save"); s.add_argument("name"); s.add_argument("--base", required=True); s.add_argument("--source"); s.add_argument("--measure"); s.add_argument("--force", action="store_true"); s.set_defaults(fn=cmd_style_save)
    s = sub.add_parser("hit"); s.add_argument("file"); s.set_defaults(fn=cmd_hit)
    s = sub.add_parser("assets"); s.add_argument("action", choices=["wikimedia-search", "wikimedia", "pexels-search", "pexels", "prepare", "cutout", "sheet", "credits"])
    s.add_argument("--project", required=True); s.add_argument("--query"); s.add_argument("--name"); s.add_argument("--licence"); s.add_argument("--credit"); s.set_defaults(fn=cmd_assets)
    a = ap.parse_args(argv); a.fn(a)


if __name__ == "__main__":
    main()
