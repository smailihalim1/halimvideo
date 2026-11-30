"""Real recorded one-shots for the Atlas CPR lesson (Freesound via Openverse), peak-normalised.
paper  = paper slide (CC0 Kingofgamers_cz)  -> card arrivals; hit 0.46 s after start
page   = page turn (CC0 davidbain)          -> FIG. plates
whoosh = air swoosh (CC0 qubodup)           -> full-frame cuts
glitch = Glitch 1 (CC BY nkzelula)          -> VHS beat
tape   = keyfall + tape stop (CC0 trader_one) -> last 1.0 s only (tape stop) for the end tile
"""
import re, subprocess
from pathlib import Path

APP = Path(r"D:\VideoWork\Projects\tutorat-3d-lesson\atlas\app")
M = APP / ".media" / "audio" / "sfx"
OUT = APP / "assets" / "sfx"
JOBS = [
    ("paper", "sfx_001.mp3", "atrim=0.25:1.18,asetpts=PTS-STARTPTS,afade=t=out:st=0.7:d=0.2", -12),
    ("page", "sfx_002.mp3", "atrim=0.05:1.75,asetpts=PTS-STARTPTS,afade=t=out:st=1.4:d=0.3", -14),
    ("whoosh", "sfx_003.mp3", "anull", -16),
    ("glitch", "sfx_004.mp3", "atrim=0:1.4,afade=t=out:st=1.1:d=0.3", -14),
    ("tape", "sfx_005.mp3", "atrim=3.35:4.59,asetpts=PTS-STARTPTS", -12),
]


def peak(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    return float(re.search(r"max_volume: (-?[\d.]+) dB", r.stderr).group(1))


OUT.mkdir(parents=True, exist_ok=True)
for name, src, af, target in JOBS:
    tmp = OUT / f"_{name}.wav"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(M / src), "-af", af, "-ac", "2", "-ar", "48000", str(tmp)], check=True)
    g = target - peak(tmp)
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(tmp), "-af", f"volume={g:.2f}dB", str(OUT / f"{name}.wav")], check=True)
    tmp.unlink(); print(name, f"{g:+.1f} dB")
