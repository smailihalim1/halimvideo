"""Download chosen Pexels photos/videos (Pexels licence: free use, no attribution required) and log them."""
import json, urllib.request
from pathlib import Path

OUT = Path(r"D:\VideoWork\Projects\tutorat-3d-lesson\atlas\assets\src")
UA = {"User-Agent": "Mozilla/5.0"}
PHOTOS = {"8943271": "aed_closeup", "6519837": "person_getting_aed", "37602231": "aed_wall_orange"}
VIDEOS = {"6520247": "paramedic_cpr", "6520238": "paramedic_floor"}
log = json.loads((OUT.parent / "media_log.json").read_text(encoding="utf-8"))
for pid, name in PHOTOS.items():
    dst = OUT / f"{name}.jpg"
    if not dst.exists():
        url = f"https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w=1800"
        dst.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())
    log.append({"file": dst.name, "id": pid, "license": "pexels", "credit": f"Pexels photo {pid} (Pexels licence) https://www.pexels.com/photo/{pid}/"})
    print(dst.name, dst.stat().st_size // 1024, "KB")
for vid, name in VIDEOS.items():
    dst = OUT / f"{name}.mp4"
    if not dst.exists():
        dst.write_bytes(urllib.request.urlopen(urllib.request.Request(f"https://www.pexels.com/download/video/{vid}/", headers=UA), timeout=180).read())
    log.append({"file": dst.name, "id": vid, "license": "pexels", "credit": f"Pexels video {vid} (Pexels licence) https://www.pexels.com/video/{vid}/"})
    print(dst.name, dst.stat().st_size // 1024, "KB")
(OUT.parent / "media_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
