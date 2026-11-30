"""Render QA: the checks run on every draft and final (checkpoint 3) and by the qa-reviewer agent.

check(): ffprobe (size, fps, duration), loudness on the RENDERED file, frame sheet, first-frame-not-empty,
plus the brand/style targets. Returns a dict with 'pass' and a list of 'issues' with fixes.
"""
import os
from .util import probe, loudness, ffmpeg


def frame_sheet(video, out_jpg, every_s=2.5, cols=11, width=200):
    dur = probe(video)["duration"]; n = int(dur / every_s) + 1; rows = (n + cols - 1) // cols
    ffmpeg("-i", video, "-vf", f"fps=1/{every_s},scale={width}:-1,tile={cols}x{rows}", "-frames:v", "1", out_jpg)
    return out_jpg


def first_frame(video, out_png):
    ffmpeg("-i", video, "-frames:v", "1", out_png); return out_png


def frame_is_blank(png, tol=6):
    from PIL import Image, ImageStat
    st = ImageStat.Stat(Image.open(png).convert("L"))
    return st.stddev[0] < tol


def check(video, target, work):
    """target: {'w','h','fps','lufs','tp','lufs_tol', 'min_s', 'max_s'}"""
    issues = []
    p = probe(video); L = loudness(video)
    if (p.get("width"), p.get("height")) != (target.get("w", 1080), target.get("h", 1920)):
        issues.append(f"size {p.get('width')}x{p.get('height')} != {target.get('w', 1080)}x{target.get('h', 1920)}")
    if abs(p.get("fps", 0) - target.get("fps", 30)) > 0.05:
        issues.append(f"fps {p.get('fps')} != {target.get('fps', 30)}")
    if L["lufs"] is not None and abs(L["lufs"] - target.get("lufs", -14)) > target.get("lufs_tol", 0.3):
        issues.append(f"loudness {L['lufs']} LUFS (target {target.get('lufs', -14)}): run `halimvideo loudness-fix` then re-render")
    if L["peak_db"] is not None and L["peak_db"] > target.get("tp", -1.0):
        issues.append(f"peak {L['peak_db']} dBFS above {target.get('tp', -1.0)}")
    if target.get("max_s") and p["duration"] > target["max_s"]:
        issues.append(f"duration {p['duration']:.1f}s over the style's {target['max_s']}s (tell the user; content may justify it)")
    f0 = first_frame(video, os.path.join(work, "qa_frame0.png"))
    if frame_is_blank(f0):
        issues.append("frame 0 is blank: it is the thumbnail, put the hook card/title on screen at 0 s")
    sheet = frame_sheet(video, os.path.join(work, "qa_sheet.jpg"))
    return {"pass": not issues, "issues": issues, "probe": p, "loudness": L, "sheet": sheet, "frame0": f0}


def loudness_fix_db(video, target_lufs=-14.0):
    """dB to add to the mix so the RENDERED file hits the target (AAC shifts it a little)."""
    L = loudness(video)["lufs"]
    return round(target_lufs - L, 2) if L is not None else 0.0
