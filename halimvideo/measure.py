"""Measure a reference reel -> numbers for a new style (used by the style-analyst agent / clone-style).

What it measures (all written to <out>/measure.json + images):
- frame: size, fps, duration
- cuts: hard cuts (frame-difference spikes), shots per minute, median / min / max shot length
- motion: lengths of continuous-motion runs (soft moves) -> enter duration & slow-drift evidence
- palette: dominant colours overall and of the "canvas" (most common light colour), via quantisation
- light/dark share: % of frames that are mostly dark (dark beats / endings) and where
- audio: loudness (LUFS, peak); speech share if a words.json is given (wpm, pauses)
- frames/: one frame every 0.5 s + contact sheets; crops/: caption-band crops for font identification
Fonts can't be read from pixels reliably: the agent compares crops with candidate free fonts by eye
(Latin Didone italic -> Bodoni Moda, clean Arabic sans -> Noto Sans Arabic, etc.) and says it is a match, not the original.
"""
import os, subprocess
import numpy as np
from .util import probe, loudness, ffmpeg, write_json, read_json


def _gray_frames(video, w=90, h=160):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"], capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w).astype(np.float32)


def _rgb_frames(video, fps=2, w=54, h=96):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 3)


def measure(video, out, words_json=None):
    os.makedirs(out, exist_ok=True)
    info = probe(video); fps = info.get("fps", 30) or 30
    f = _gray_frames(video); d = np.abs(np.diff(f, axis=0)).mean((1, 2))
    cuts = [i for i, v in enumerate(d) if v > 25]
    bounds = [0] + cuts + [len(f) - 1]
    shot_len = np.diff(bounds) / fps
    runs, s = [], None
    for i, v in enumerate(d):
        moving = 0.4 < v <= 25
        if moving and s is None: s = i
        if not moving and s is not None:
            if i - s >= 3: runs.append((i - s) / fps)
            s = None
    rgb = _rgb_frames(video)
    lum = rgb.mean(axis=(1, 2, 3))
    dark_idx = [i / 2 for i, v in enumerate(lum) if v < 60]
    q = (rgb.reshape(-1, 3) // 16 * 16 + 8).astype(int)
    keys, counts = np.unique(q[:, 0] * 65536 + q[:, 1] * 256 + q[:, 2], return_counts=True)
    order = np.argsort(-counts)[:12]
    palette = [{"hex": "#%06X" % keys[i], "share": round(float(counts[i] / counts.sum()), 3)} for i in order]
    light = [p for p in palette if int(p["hex"][1:3], 16) + int(p["hex"][3:5], 16) + int(p["hex"][5:7], 16) > 600]
    rep = {
        "source": os.path.abspath(video), "frame": {"w": info.get("width"), "h": info.get("height"), "fps": fps, "duration": round(info["duration"], 2)},
        "cuts": {"hard_cuts": len(cuts), "per_min": round(len(cuts) / max(info["duration"], 1) * 60, 1),
                 "shot_s": {"median": round(float(np.median(shot_len)), 2), "min": round(float(shot_len.min()), 2), "max": round(float(shot_len.max()), 2)}},
        "motion": {"runs": len(runs), "median_run_s": round(float(np.median(runs)), 2) if runs else None,
                   "long_runs_over_1s": sum(r > 1 for r in runs),
                   "reading": "many runs > 1 s = slow continuous moves (drift/settle); runs of 3-6 frames = quick arrivals"},
        "palette": palette, "canvas_guess": light[0]["hex"] if light else None,
        "dark": {"share": round(len(dark_idx) / max(len(lum), 1), 3), "first_dark_s": dark_idx[0] if dark_idx else None},
        "audio": loudness(video),
    }
    if words_json and os.path.exists(words_json):
        w = read_json(words_json); talk = sum(x["e"] - x["s"] for x in w)
        gaps = [b["s"] - a["e"] for a, b in zip(w, w[1:])]
        rep["speech"] = {"wpm": round(len(w) / max(info["duration"], 1) * 60), "talk_share": round(talk / info["duration"], 2),
                         "max_pause_s": round(max(gaps), 2) if gaps else None}
    fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True)
    ffmpeg("-i", video, "-vf", "fps=2,scale=360:-1", os.path.join(fr, "f_%04d.jpg"))
    ffmpeg("-i", video, "-vf", "fps=1,scale=240:-1,tile=8x4", os.path.join(out, "sheet_%02d.jpg"))
    cr = os.path.join(out, "crops"); os.makedirs(cr, exist_ok=True)
    for k, t in enumerate(np.linspace(1, max(info["duration"] - 1, 1.5), 8)):
        ffmpeg("-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf", "crop=iw:ih*0.35:0:ih*0.2", os.path.join(cr, f"band_{k}.png"))
    write_json(os.path.join(out, "measure.json"), rep)
    return rep


def download(url, out_dir, name="ref"):
    """yt-dlp download with metadata (needs yt-dlp[default] + a JS runtime configured)."""
    os.makedirs(out_dir, exist_ok=True)
    subprocess.run(["yt-dlp", "-o", os.path.join(out_dir, f"{name}.%(ext)s"), "--write-info-json", url], check=True)
    return os.path.join(out_dir, f"{name}.mp4")
