"""Download chosen Wellcome Collection images (IIIF, 1800 px wide) + log title/licence for CREDITS."""
import json, sys, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
OUT = Path(r"D:\VideoWork\Projects\tutorat-3d-lesson\atlas\assets\src")
OUT.mkdir(parents=True, exist_ok=True)
PICKS = {  # id -> short name (beat)
    "rsp68rwc": "drowned_boat_watercolour",       # hook: someone collapsed
    "cjebd2ah": "woman_faints_engraving",         # alt hook
    "c6225843": "howard_artificial_respiration",  # talk / shoulders / compressions
    "qssg2rx2": "boat_artificial_respiration",    # alt
    "dw6r4nvk": "body_blanket_1790",              # no reaction
    "mx5ygjq5": "family_shore_engraving",         # call for help (crowd)
    "g77sx9pt": "sylvester_method_1",             # airway / technique plate
    "uxkhgv3f": "sylvester_method_2",
    "mmkxzc9f": "resuscitation_techniques",
    "hm3dyeqt": "heart_anatomy_1686",             # arrêt cardiaque
    "kncdh5ne": "heart_coloured_1834",
    "ag895rjw": "resuscitation_chest",            # DSA analogue
    "f3kx98ma": "crimean_ambulance",              # 14 / protection civile
    "n34dfrg5": "apparent_death_book",            # highlighter page
}
log = []
for iid, name in PICKS.items():
    meta = json.load(urllib.request.urlopen(urllib.request.Request(
        f"https://api.wellcomecollection.org/catalogue/v2/images/{iid}?include=source.contributors",
        headers={"User-Agent": "video-research"}), timeout=30))
    loc = meta["locations"][0]
    base = loc["url"].rsplit("/info.json", 1)[0]
    img = f"{base}/full/1800,/0/default.jpg"
    dst = OUT / f"{name}.jpg"
    if not dst.exists():
        with urllib.request.urlopen(urllib.request.Request(img, headers={"User-Agent": "video-research"}), timeout=60) as r:
            dst.write_bytes(r.read())
    title = meta.get("source", {}).get("title", "")
    lic = (loc.get("license") or {}).get("id")
    log.append({"file": dst.name, "id": iid, "title": title, "license": lic,
                "credit": f"\"{title}\" — Wellcome Collection ({'Public Domain Mark' if lic == 'pdm' else 'CC BY 4.0'}), https://wellcomecollection.org/works?query={iid}"})
    print(f"{dst.name:38s} {lic:6s} {dst.stat().st_size // 1024} KB")
(OUT.parent / "media_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
