"""Small shared helpers: subprocess, json io, Windows UTF-8, media probing, audio levels."""
import json, os, subprocess, sys, shutil

# Windows consoles default to cp1252 and crash on Arabic text: force UTF-8 everywhere.
os.environ.setdefault("PYTHONIOENCODING", "utf-8")
try:
    sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


def run(args, capture=False, check=True, **kw):
    """Run a command (list form). Returns CompletedProcess."""
    return subprocess.run([str(a) for a in args], check=check, capture_output=capture, text=capture, **kw)


def ffmpeg(*args):
    run(["ffmpeg", "-v", "error", "-y", *args])


def read_json(path, default=None):
    if default is not None and not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def probe(path):
    """{'duration', 'width', 'height', 'fps', 'has_audio', 'sample_rate'} via ffprobe."""
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "format=duration:stream=codec_type,width,height,r_frame_rate,sample_rate",
             "-of", "json", path], capture=True)
    j = json.loads(r.stdout); out = {"duration": float(j.get("format", {}).get("duration", 0) or 0), "has_audio": False}
    for s in j.get("streams", []):
        if s.get("codec_type") == "video" and "width" in s:
            n, d = (s.get("r_frame_rate") or "0/1").split("/")
            out.update(width=s["width"], height=s["height"], fps=round(float(n) / max(float(d), 1), 3))
        if s.get("codec_type") == "audio":
            out["has_audio"] = True; out["sample_rate"] = int(s.get("sample_rate") or 0)
    return out


def loudness(path):
    """Integrated loudness (LUFS) and true peak (dBFS) from ffmpeg ebur128."""
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
            capture=True, check=False)
    I = tp = None
    for line in r.stderr.splitlines():
        s = line.strip()
        if s.startswith("I:"): I = float(s.split()[1])
        if s.startswith("Peak:"): tp = float(s.split()[1])
    return {"lufs": I, "peak_db": tp}


def level_profile(wav_path, hop_s=0.01):
    """Per-10 ms RMS level in dB (numpy array) and sample rate."""
    import numpy as np, soundfile as sf
    x, sr = sf.read(wav_path, dtype="float32", always_2d=True); x = x.mean(1)
    hop = max(1, int(sr * hop_s))
    rms = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, "same"))[::hop]
    return 20 * np.log10(rms + 1e-9), sr


def noise_report(wav_path):
    """Noise floor (10th percentile) and speech level (90th percentile) in dB: used before/after voice work."""
    import numpy as np
    db, _ = level_profile(wav_path)
    return {"noise_floor_db": round(float(np.percentile(db, 10)), 1), "speech_db": round(float(np.percentile(db, 90)), 1)}


def need(tool):
    if not shutil.which(tool):
        raise SystemExit(f"halimvideo: '{tool}' is not on PATH. Run /hv-setup.")
