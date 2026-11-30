"""Asset sourcing and preparation, with licences logged to CREDITS.

Sources (in this order of preference):
1. the user's own files (always ask first what they have);
2. Pexels (free licence, no credit needed): with config pexels_api_key -> API search here; without a key the
   skill searches pexels.com in the browser and passes photo/video ids to `pexels_download`;
3. Wikimedia Commons (public domain / CC BY; CC BY needs a credit line). Its API rate-limits bursts:
   we sleep between calls and use Special:FilePath?width= for downloads.
Never pick images with visible brand logos / trademarks, watermarks, or a real person presented as someone else.

prepare(): resize to <= 1600 px, write next to the project's video/assets/img.
cutout():  hyperframes remove-background -> *-cut.png, plus the coloured *-ghost.png silhouette.
"""
import json, os, time, urllib.parse, urllib.request
from .util import run, read_json, write_json

UA = "halimvideo/0.1 (video asset fetcher)"


def _get(url, dest=None, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    if dest:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "wb").write(data)
    return data


def credit(project, entry):
    """Append {'file','source','id/title','licence','credit'} to work/credits.json."""
    p = os.path.join(project, "work", "credits.json"); c = read_json(p, []); c.append(entry); write_json(p, c)


def credits_txt(project, out):
    c = read_json(os.path.join(project, "work", "credits.json"), [])
    rows = ["Asset credits", ""]
    for e in c:
        rows.append(f"- {os.path.basename(e['file'])}: {e['source']} {e.get('id', '')} ({e['licence']})" + (f" - credit: {e['credit']}" if e.get("credit") else ""))
    need = [e["credit"] for e in c if e.get("credit")]
    if need:
        rows += ["", "Put in the post caption: " + "; ".join(sorted(set(need)))]
    open(out, "w", encoding="utf-8").write("\n".join(rows) + "\n")
    return out


# ---- Pexels -------------------------------------------------------------------------------------
def pexels_search(query, key, kind="photos", orientation="portrait", per_page=8):
    base = "https://api.pexels.com/v1/search" if kind == "photos" else "https://api.pexels.com/videos/search"
    url = f"{base}?query={urllib.parse.quote(query)}&orientation={orientation}&per_page={per_page}"
    j = json.loads(_get(url, headers={"Authorization": key}))
    return j.get("photos") or j.get("videos") or []


def pexels_download(project, photo_id, name, width=2000):
    dest = os.path.join(project, "assets", "src", f"{name}.jpg")
    _get(f"https://images.pexels.com/photos/{photo_id}/pexels-photo-{photo_id}.jpeg?auto=compress&cs=tinysrgb&w={width}", dest)
    credit(project, {"file": dest, "source": "Pexels", "id": photo_id, "licence": "Pexels licence (free, no credit required)"})
    return dest


def pexels_video(project, file_url, name):
    dest = os.path.join(project, "assets", "src", f"{name}.mp4"); _get(file_url, dest)
    credit(project, {"file": dest, "source": "Pexels video", "id": file_url.split("/")[-2], "licence": "Pexels licence"})
    return dest


# ---- Wikimedia Commons ---------------------------------------------------------------------------
def wikimedia_search(query, limit=6, pause=4.0):
    time.sleep(pause)
    url = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrnamespace=6"
           f"&gsrsearch={urllib.parse.quote(query + ' filetype:bitmap')}&gsrlimit={limit}&prop=imageinfo&iiprop=size|extmetadata")
    j = json.loads(_get(url)); out = []
    for pg in (j.get("query", {}).get("pages", {}) or {}).values():
        ii = (pg.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
        out.append({"title": pg["title"], "w": ii.get("width"), "h": ii.get("height"),
                    "licence": md.get("LicenseShortName", {}).get("value", "?"),
                    "artist": md.get("Artist", {}).get("value", "")})
    return out


def wikimedia_download(project, title, name, licence, credit_line=None, width=1800, pause=4.0):
    time.sleep(pause)
    t = title.replace("File:", "")
    dest = os.path.join(project, "assets", "src", f"{name}.jpg")
    _get(f"https://commons.wikimedia.org/wiki/Special:FilePath/{urllib.parse.quote(t)}?width={width}", dest)
    needs = "BY" in licence.upper()
    credit(project, {"file": dest, "source": "Wikimedia Commons", "id": t, "licence": licence,
                     "credit": credit_line if needs else None})
    return dest


# ---- preparation ---------------------------------------------------------------------------------
def prepare(src, img_dir, max_px=1600):
    from PIL import Image
    os.makedirs(img_dir, exist_ok=True)
    im = Image.open(src).convert("RGB"); im.thumbnail((max_px, max_px))
    out = os.path.join(img_dir, os.path.splitext(os.path.basename(src))[0] + ".jpg"); im.save(out, quality=90)
    return out


def cutout(img_path, video_dir, ghost_rgb=(0xB9, 0xD9, 0xD7)):
    """Cut the subject out (hyperframes remove-background) and make its ghost silhouette.
    Always LOOK at the result: food in bowls, white plates and fine hair often cut badly."""
    from PIL import Image
    out = img_path.rsplit(".", 1)[0] + "-cut.png"
    run(["npx", "hyperframes", "remove-background", img_path, "-o", out], cwd=video_dir, shell=os.name == "nt")
    im = Image.open(out).convert("RGBA"); g = Image.new("RGBA", im.size, (*ghost_rgb, 255)); g.putalpha(im.split()[3])
    g.save(out.replace("-cut.png", "-ghost.png"))
    return out


def contact_sheet(files, out, cell=300):
    from PIL import Image, ImageDraw
    cols = 6; rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cell * cols, (cell + 30) * rows), "white"); dr = ImageDraw.Draw(sheet)
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGB"); im.thumbnail((cell - 10, cell - 10))
        x, y = (i % cols) * cell, (i // cols) * (cell + 30)
        sheet.paste(im, (x + (cell - im.width) // 2, y + (cell - 10 - im.height) // 2)); dr.text((x + 5, y + cell - 5), os.path.basename(f)[:40], fill="black")
    sheet.save(out, quality=85); return out


def clip_vertical(src, out, start=0.0, dur=6.0, x_offset=0, extra_vf=""):
    """Landscape stock clip -> 1080x1920 centre crop at 30 fps (no audio)."""
    from .util import ffmpeg
    vf = f"crop=ih*9/16:ih:(iw-ih*9/16)/2+{x_offset}:0,scale=1080:1920:flags=lanczos" + (f",{extra_vf}" if extra_vf else "")
    ffmpeg("-ss", f"{start}", "-i", src, "-t", f"{dur}", "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-an", "-r", "30", out)
    return out


def vhs(src, out, dur=7.0):
    """The dark VHS ending look (scanlines, RGB split, blur, grain, darkened)."""
    from .util import ffmpeg
    vf = ("crop=ih*9/16:ih:(iw-ih*9/16)/2:0,scale=1080:1920:flags=lanczos,eq=brightness=-0.17:saturation=0.9:contrast=1.15,"
          "colorbalance=rs=.12:bs=.08:gs=-.06,vignette=PI/4,rgbashift=rh=-10:gh=10:bh=10,gblur=sigma=1,"
          "geq=lum='lum(X,Y)*(1-0.25*lt(mod(Y\\,6)\\,2))':cb='cb(X,Y)':cr='cr(X,Y)',noise=alls=12:allf=t")
    ffmpeg("-i", src, "-t", f"{dur}", "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "27", "-pix_fmt", "yuv420p", "-an", "-r", "30", out)
    return out
