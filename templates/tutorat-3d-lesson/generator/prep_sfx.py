"""One-shots for the CPR lesson, peak-normalised, into app/assets/sfx."""
import re, subprocess
from pathlib import Path

APP = Path(r"D:\VideoWork\Projects\tutorat-3d-lesson\app")
M = APP / ".media" / "audio" / "sfx"
SKY = Path(r"C:\Users\halis\OneDrive\Desktop\ai video editor\Brand\sky-canvas\sfx")
OUT = APP / "assets" / "sfx"
JOBS = [
    ("heartbeat4", M / "sfx_001.mp3", "atrim=0.29:6.24,asetpts=PTS-STARTPTS,afade=t=out:st=5.7:d=0.25", -6),  # 4 beats, 1.485 s apart
    ("flatline", M / "sfx_002.mp3", "atrim=0:1.9,afade=t=in:d=0.02,afade=t=out:st=1.5:d=0.4", -12),
    ("ring", M / "sfx_003.mp3", "atrim=0:1.6,afade=t=out:st=1.3:d=0.3", -10),
    ("pop", SKY / "pop.wav", "anull", -9),
    ("thump", SKY / "thump.wav", "anull", -10),
    ("click", SKY / "click.wav", "anull", -14),
    ("chime", SKY / "chime.wav", "anull", -10),
    ("swoosh", SKY / "swoosh.wav", "anull", -16),
]


def peak(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    return float(re.search(r"max_volume: (-?[\d.]+) dB", r.stderr).group(1))


OUT.mkdir(parents=True, exist_ok=True)
for name, src, af, target in JOBS:
    tmp = OUT / f"_{name}.wav"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), "-af", af, "-ac", "2", "-ar", "48000", str(tmp)], check=True)
    g = target - peak(tmp)
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(tmp), "-af", f"volume={g:.2f}dB", str(OUT / f"{name}.wav")], check=True)
    tmp.unlink()
    print(name, f"{g:+.1f} dB")
