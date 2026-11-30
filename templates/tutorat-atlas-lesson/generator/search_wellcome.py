"""Search the Wellcome Collection images API and list candidates with licence + IIIF URL."""
import json, sys, urllib.parse, urllib.request

sys.stdout.reconfigure(encoding="utf-8")
QUERIES = sys.argv[1:] or ["artificial respiration", "resuscitation", "apparently drowned", "fainting man",
                            "first aid", "heart anatomy engraving", "ambulance", "St John Ambulance", "chest compression"]
out = {}
for q in QUERIES:
    url = "https://api.wellcomecollection.org/catalogue/v2/images?" + urllib.parse.urlencode(
        {"query": q, "pageSize": 12, "include": "source.contributors"})
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "video-research"}), timeout=30) as r:
        d = json.load(r)
    rows = []
    for it in d.get("results", []):
        loc = (it.get("locations") or [{}])[0]
        lic = (loc.get("license") or {}).get("id")
        rows.append({"id": it["id"], "title": (it.get("source") or {}).get("title", "")[:110], "license": lic,
                     "iiif": loc.get("url"), "aspect": it.get("aspectRatio")})
    out[q] = rows
    print(f"\n=== {q} ({d.get('totalResults')})")
    for r_ in rows:
        print(f"  {r_['id']}  {r_['license']:10s} ar={r_['aspect']}  {r_['title']}")
json.dump(out, open(r"D:\VideoWork\Projects\tutorat-3d-lesson\work\wellcome_candidates.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
