"""Voice: remove room echo (WPE), isolate from noise (Demucs vocals), polish.
python -I voice_fx.py  ->  work/voice_dry.wav (WPE), work/demucs/..., work/voice_final.wav"""
import os, subprocess, sys
import numpy as np, soundfile as sf
from nara_wpe.wpe import wpe
from nara_wpe.utils import stft, istft

# halimvideo: "studio" voice preset (opt-in only; it changes the voice's tone and can sound processed).
# usage: python _voice_studio.py <in.wav> <work_dir> <out.wav>
src, HERE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(HERE, exist_ok=True)
x, sr = sf.read(src, dtype='float64')
if x.ndim > 1: x = x.mean(1)

# 1) De-reverb. WPE alone changed the signal by only -43 dB here, so the main tool is late-reverb
#    spectral suppression (Lebart/Habets): estimate the room's decay (T60), predict the late echo
#    energy from the spectrum NDELAY frames earlier, and subtract it per frequency bin.
size, shift = 1024, 256
win = np.hanning(size)
def stft1(s):
    n = 1 + (len(s) - size) // shift
    return np.stack([np.fft.rfft(s[i * shift:i * shift + size] * win) for i in range(n)])
def istft1(S, length):
    out = np.zeros(length + size); norm = np.zeros(length + size)
    for i, fr in enumerate(S):
        out[i * shift:i * shift + size] += np.fft.irfft(fr, size) * win
        norm[i * shift:i * shift + size] += win ** 2
    return (out / np.maximum(norm, 1e-6))[:length]

X = stft1(np.concatenate([x, np.zeros(size)]))
P = np.abs(X) ** 2
hop_s = shift / sr
# T60 from the decay right after word endings (median slope of the broadband level, 40-160 ms after offsets)
lvl = 10 * np.log10(P.sum(1) + 1e-12)
pk = np.maximum.accumulate(lvl[::-1])[::-1]
slopes = []
for i in range(5, len(lvl) - 40):
    if lvl[i - 1] - lvl[i] > 6 and lvl[i - 5:i].max() > np.percentile(lvl, 80):     # a word ending
        seg = lvl[i + int(0.04 / hop_s): i + int(0.16 / hop_s)]
        if len(seg) > 5:
            s = np.polyfit(np.arange(len(seg)) * hop_s, seg, 1)[0]
            if s < -5: slopes.append(s)
t60 = float(np.clip(-60 / np.median(slopes), 0.25, 1.2)) if slopes else 0.5
NDELAY = int(round(0.05 / hop_s))                 # late reverb = energy arriving 50 ms+ after the direct sound
decay = np.exp(-2 * (3 * np.log(10) / t60) * NDELAY * hop_s)
Ps = P.copy()
for t in range(1, len(P)):                         # light temporal smoothing of the power spectrum
    Ps[t] = 0.6 * Ps[t - 1] + 0.4 * P[t]
Plate = np.zeros_like(P); Plate[NDELAY:] = decay * Ps[:-NDELAY]
G = np.maximum(1 - 1.4 * Plate / (P + 1e-12), 10 ** (-16 / 20))   # over-subtract 1.4x, floor -16 dB
for t in range(1, len(G)):                          # smooth gain to avoid musical noise
    G[t] = np.maximum(G[t], 0.55 * G[t - 1])
z = istft1(X * G, len(x))
# WPE as a light second pass on what is left
Y = stft(z[None, :], size=size, shift=shift).transpose(2, 0, 1)
z = istft(wpe(Y, taps=20, delay=3, iterations=3, statistics_mode='full').transpose(1, 2, 0), size=size, shift=shift)[0][:len(x)]
z = z / max(1e-9, np.abs(z).max()) * min(0.95, np.abs(x).max())
sf.write(os.path.join(HERE, 'voice_dry.wav'), z.astype(np.float32), sr, subtype='PCM_24')
print(f'de-reverb done: T60 estimate {t60:.2f}s from {len(slopes)} word endings, late delay {NDELAY} frames')

# 2) Demucs: keep only the vocal stem (removes residual noise / room hum)
out = os.path.join(HERE, 'demucs')
subprocess.run([sys.executable, '-m', 'demucs', '--two-stems', 'vocals', '-n', 'htdemucs', '--float32',
                '-o', out, os.path.join(HERE, 'voice_dry.wav')], check=True)
voc = os.path.join(out, 'htdemucs', 'voice_dry', 'vocals.wav')

# 3) Polish: high-pass, low-mid cleanup, presence + air, de-ess, expander for echo tails, compression, limiter
chain = ','.join([
    'pan=mono|c0=0.5*c0+0.5*c1',
    'highpass=f=75:poles=2',
    'equalizer=f=250:t=q:w=1.0:g=-2.5',
    'equalizer=f=3500:t=q:w=1.2:g=2.0',
    'treble=g=1.5:f=10000',
    'agate=threshold=0.015:ratio=2.5:range=0.12:attack=4:release=90:knee=4',
    'deesser=i=0.35:m=0.5:f=0.5',
    'acompressor=threshold=-21dB:ratio=3:attack=8:release=140:makeup=1.6',
    'alimiter=limit=0.84:level=false',
    'aresample=48000',
])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', voc, '-af', chain, '-c:a', 'pcm_s24le',
                OUT], check=True)
print('voice_final.wav written')
