"""Mix + master.

Layers: voice (already cut) + caption ticks (one per caption group, brand option) + hook sound at 0 s
(trimmed to its transient: see trim_to_hit) + key-beat SFX from work/sfx_events.json + optional music bed.
Master: two-pass loudnorm to the style target (default -14 LUFS / -1 dBTP), then a short fade-out.
AAC encoding in the render moves loudness by ~0.3-0.7 dB: always measure the RENDERED file (qa.loudness_fix).

sfx_events.json: [{"file": "assets/sfx/x.wav", "at": 12.3, "hit": 0.55, "gain_db": -10, "max_s": 2}]
  'hit' = where the transient sits inside the file, so the transient lands exactly on 'at'.
Rule: SFX only on a few key beats (titles, figures, ending), never on every card.
"""
import json, os, subprocess
import numpy as np
from .util import ffmpeg, read_json, level_profile

SR = 48000


def load(p):
    import soundfile as sf
    x, r = sf.read(p, dtype="float32", always_2d=True); x = x.mean(1)
    if r != SR:
        tmp = p + ".48k.wav"; ffmpeg("-i", p, "-ar", str(SR), "-ac", "1", tmp); x, _ = sf.read(tmp, dtype="float32")
    return x


def find_hit(path):
    """Seconds into the file where its loudest transient starts (onset 30 dB under the peak)."""
    db, _ = level_profile(path)
    pk = int(np.argmax(db)); on = next(i for i in range(len(db)) if db[i] > db[pk] - 30)
    return {"onset": on / 100, "peak": pk / 100, "duration": len(db) / 100}


def trim_to_hit(src, out, lead=0.7, tail=0.15):
    """Keep `lead` seconds before the loudest hit and `tail` after it: long 'charge' sounds become a
    short hook that starts at 0 s (a 9 s camera-charge file had 1.2 s of silence and its shutter at 7.4 s)."""
    h = find_hit(src); start = max(0.0, h["peak"] - lead)
    ffmpeg("-ss", f"{start:.2f}", "-t", f"{lead + tail:.2f}", "-i", src, "-af",
           f"afade=t=in:d=0.03,afade=t=out:st={lead + tail - 0.1:.2f}:d=0.1", "-ar", str(SR), out)
    return out


def mix(voice_wav, total_s, out_wav, groups=(), tick=None, tick_db=-8, hook=None, hook_db=-6,
        events=(), music=None, music_db=-26, lufs=-14.0, tp=-1.5, fade_out=0.4, work=None):
    import soundfile as sf
    work = work or os.path.dirname(out_wav)
    out = np.zeros(int(total_s * SR) + SR, dtype=np.float32)

    def put(x, t, g=0.0):
        i = max(0, int(t * SR)); x = x * 10 ** (g / 20); out[i:i + len(x)] += x[:len(out) - i]
    put(load(voice_wav), 0.0)
    if tick:
        tk = load(tick)
        for g in groups: put(tk, g["s"], tick_db)
    if hook: put(load(hook), 0.0, hook_db)
    for e in events:
        x = load(e["file"]); hit = e.get("hit", 0.0)
        if e.get("max_s"): x = x[:int((hit + e["max_s"]) * SR)].copy()
        fo = min(len(x), int(0.25 * SR)); x[-fo:] *= np.linspace(1, 0, fo)
        st = e["at"] - hit
        if st < 0: x = x[int(-st * SR):]; st = 0
        put(x, st, e.get("gain_db", -10))
    if music:
        mu = load(music)
        if len(mu) < len(out): mu = np.tile(mu, len(out) // len(mu) + 1)
        put(mu[:len(out)], 0.0, music_db)
    out = out[:int(total_s * SR)]
    fo = int(fade_out * SR); out[-fo:] *= np.linspace(1, 0, fo)
    pre = os.path.join(work, "premix.wav"); sf.write(pre, out, SR, subtype="FLOAT")
    master(pre, out_wav, lufs, tp)
    return out_wav


def master(src, out, lufs=-14.0, tp=-1.5):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", f"loudnorm=I={lufs}:TP={tp}:LRA=7:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    af = (f"loudnorm=I={lufs}:TP={tp}:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample={SR},alimiter=limit=0.84:level=false")
    ffmpeg("-i", src, "-af", af, "-ac", "2", "-c:a", "pcm_s16le", out)
    return out


def gain(wav, db):
    tmp = wav + ".g.wav"; ffmpeg("-i", wav, "-af", f"volume={db}dB", "-c:a", "pcm_s16le", tmp); os.replace(tmp, wav)
