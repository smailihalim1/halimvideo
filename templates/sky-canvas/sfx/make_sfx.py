"""Make Sky Canvas's own sound effects (synthesised, nothing taken from any reference).
Writes templates/sky-canvas/sfx/{thump,pop,click,swoosh,chime}.wav at 48 kHz mono, peak-normalised
to the levels in templates/sky-canvas/tokens.json (audio.sfx.*.peakDbfs). Needs numpy + scipy.
Usage: python templates/sky-canvas/sfx/make_sfx.py
"""
import json, os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
here = os.path.dirname(os.path.abspath(__file__))
tok = json.load(open(os.path.join(os.path.dirname(here), "tokens.json"), encoding="utf-8"))
out = here
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(7)

def t(s): return np.arange(int(SR * s)) / SR
def env(n, a, d):  # attack seconds, exponential decay time-constant seconds
    x = np.arange(n) / SR
    e = np.exp(-x / d)
    na = max(1, int(a * SR)); e[:na] *= np.linspace(0, 1, na)
    return e
def bp(x, lo, hi, order=2): return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)
def lp(x, f, order=2): return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)
def hp(x, f, order=2): return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)
def fade_out(x, s=0.01):
    n = int(s * SR); x[-n:] *= np.linspace(1, 0, n); return x
def save(name, x):
    peak = tok["audio"]["sfx"][name]["peakDbfs"]
    x = fade_out(x / (np.abs(x).max() + 1e-12) * 10 ** (peak / 20))
    wavfile.write(os.path.join(out, name + ".wav"), SR, (x * 32767).astype(np.int16))
    print(f"{name}.wav  {len(x) / SR:.2f} s  peak {peak} dBFS")

# thump: soft sub hit, pitch falls 95 -> 48 Hz, short felt-mallet click on top
x = t(0.45); f = 48 + 47 * np.exp(-x / 0.05)
body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(x), 0.002, 0.11)
knock = lp(rng.standard_normal(len(x)), 900) * env(len(x), 0.0005, 0.008) * 0.35
save("thump", body + knock)

# pop: rounded bubble pop, quick upward pitch blip 520 -> 900 Hz
x = t(0.12); f = 520 + 380 * (1 - np.exp(-x / 0.012))
save("pop", np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(x), 0.001, 0.025))

# click: dry soft UI click (band-limited noise burst + tiny tone)
x = t(0.05)
n = bp(rng.standard_normal(len(x)), 1800, 6500) * env(len(x), 0.0003, 0.004)
save("click", n + 0.25 * np.sin(2 * np.pi * 2400 * x) * env(len(x), 0.0003, 0.003))

# swoosh: filtered air, swells then fades, band sweeps up
x = t(0.55); noise = rng.standard_normal(len(x))
lo = bp(noise, 300, 1500); hi = bp(noise, 1500, 7000)
mix = np.linspace(0, 1, len(x)) ** 1.5
shape = np.sin(np.pi * np.clip(x / 0.55, 0, 1)) ** 2
save("swoosh", (lo * (1 - mix) + hi * mix) * shape)

# chime: three soft bell notes rising (E6, G#6, B6), 70 ms apart
x = t(1.1); y = np.zeros(len(x))
for i, fr in enumerate([1318.5, 1661.2, 1975.5]):
    s = int(i * 0.07 * SR); xx = x[: len(x) - s]
    note = (np.sin(2 * np.pi * fr * xx) + 0.3 * np.sin(2 * np.pi * 2 * fr * xx)) * env(len(xx), 0.003, 0.28)
    y[s:] += note
save("chime", hp(y, 400))
