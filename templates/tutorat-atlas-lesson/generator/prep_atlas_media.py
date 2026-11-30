"""Clips (1080x1920, 30 fps, muted), the VHS treatment baked with ffmpeg, a grain tile, image sizes."""
import json, subprocess
from pathlib import Path
import numpy as np
from PIL import Image

P = Path(r"D:\VideoWork\Projects\tutorat-3d-lesson\atlas")
SRC, A = P / "assets" / "src", P / "app" / "assets"
(A / "video").mkdir(parents=True, exist_ok=True); (A / "img").mkdir(parents=True, exist_ok=True)
base = "scale=1080:1920:flags=lanczos,fps=30"
subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", "1.5", "-t", "3.0", "-i", str(SRC / "paramedic_floor.mp4"),
                "-vf", base + ",eq=contrast=1.05:saturation=0.9", "-an", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(A / "video" / "floor.mp4")], check=True)
vhs = (base + ",eq=contrast=1.18:saturation=1.35:gamma=0.95,colorbalance=rs=0.12:bs=0.10:gs=-0.06,"
       "rgbashift=rh=-9:bh=9:rv=2,noise=alls=16:allf=t+u,drawgrid=w=1080:h=4:t=1:c=black@0.22,"
       "gblur=sigma=0.6,vignette=PI/4.5")
subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", "0.4", "-t", "4.8", "-i", str(SRC / "paramedic_cpr.mp4"),
                "-vf", vhs, "-an", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(A / "video" / "cpr_vhs.mp4")], check=True)
rng = np.random.default_rng(7)
g = (rng.normal(128, 38, (256, 256))).clip(0, 255).astype("uint8")
Image.fromarray(g, "L").save(A / "img" / "grain.png")
sizes = {}
for f in SRC.glob("*.jpg"):
    im = Image.open(f); sizes[f.name] = im.size
    if not (A / "img" / f.name).exists():
        im.convert("RGB").save(A / "img" / f.name, quality=90)
(P / "work_sizes.json").write_text(json.dumps(sizes, indent=1), encoding="utf-8")
print("clips + grain + images ok", len(sizes))
