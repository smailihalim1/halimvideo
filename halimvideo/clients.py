"""Clients and their series.

clients/<client>/client.json      who the client is, languages, brand pack, default style, notes
clients/<client>/series/<id>.json one video format the client publishes (style, structure, length, status)
clients/<client>/GUIDE.md          the client's rules and the corrections they made

Brand packs (logos, profile photos, voices, sounds) stay local in ~/.halimvideo/brands/<brand>/ and are never
committed; client.json only names the pack.
"""
import os
from . import config
from .util import read_json, write_json

STATUSES = ("ready", "planned", "waiting-brand", "archived")


def clients_dir():
    return os.path.join(config.PLUGIN_ROOT, "clients")


def list_clients():
    d = clients_dir()
    out = {}
    if os.path.isdir(d):
        for n in sorted(os.listdir(d)):
            f = os.path.join(d, n, "client.json")
            if os.path.exists(f):
                out[n] = read_json(f)
    return out


def find_client(cid):
    c = list_clients().get(cid)
    if not c:
        raise SystemExit(f"halimvideo: client '{cid}' not found. Known: {', '.join(list_clients())}")
    return c


def list_series(cid):
    d = os.path.join(clients_dir(), cid, "series")
    out = {}
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.endswith(".json"):
                out[f[:-5]] = read_json(os.path.join(d, f))
    return out


def find_series(cid, sid):
    s = list_series(cid).get(sid)
    if not s:
        raise SystemExit(f"halimvideo: series '{sid}' not found for {cid}. Known: {', '.join(list_series(cid))}")
    return s


def new_client(cid, name, kind="client"):
    """Scaffold an empty client slot (status waiting-brand) with the checklist of what to collect."""
    d = os.path.join(clients_dir(), cid)
    if os.path.exists(os.path.join(d, "client.json")):
        raise SystemExit(f"{d} exists")
    os.makedirs(os.path.join(d, "series"), exist_ok=True)
    write_json(os.path.join(d, "client.json"), {
        "id": cid, "name": name, "kind": kind, "status": "waiting-brand", "brand": cid,
        "languages": {}, "default_style": None, "handle": None, "notes": "",
    })
    with open(os.path.join(d, "GUIDE.md"), "w", encoding="utf-8") as f:
        f.write(f"# {name}\n\nStatus: waiting for the brand. Collect everything in CHECKLIST.md, then build the brand pack "
                f"(~/.halimvideo/brands/{cid}/) and the first series.\n")
    with open(os.path.join(d, "CHECKLIST.md"), "w", encoding="utf-8") as f:
        f.write(CHECKLIST.format(name=name, cid=cid))
    return d


CHECKLIST = """# {name}: what to collect before the first video

- [ ] Instagram / TikTok handle(s) and profile screenshot (for the end card)
- [ ] Logo (SVG or PNG with transparency) and any badge / avatar photo
- [ ] Colours (hex codes, or a screenshot of the brand to sample from)
- [ ] Fonts (names or files) for Latin and Arabic text
- [ ] Spoken language(s) and caption language(s); spelling preferences
- [ ] Voice: their own recordings, or which AI voice (male / female, language)
- [ ] 2-5 reference reels they like (links) and what they like in each
- [ ] Video types they want (quiz, lesson, talking head, motion, 3D comic...) and target length
- [ ] Music and sound preferences (none, ticks, hook sound...)
- [ ] End card / badge on or off; call to action wording

When done: brand pack in ~/.halimvideo/brands/{cid}/, set client.json status to "ready", add series files.
"""
