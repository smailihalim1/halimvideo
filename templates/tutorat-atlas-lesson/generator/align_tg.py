"""Map times on the old cut voice (atlas/app/assets/voice/voice.wav, 60.58 s) to the Telegram voiceover
(Demucs vocals of source/reference.mp4) with DTW on MFCCs, 20 ms frames.
Step pattern: each old frame advances 1, the new side advances 0..3 frames (slope 0..3), so it is vectorised per row.
Writes work/tg_warp.json = {"old": [...], "new": [...]} (seconds, monotone)."""
import json
import numpy as np, soundfile as sf, torch, torchaudio

W = r"D:\VideoWork\Projects\tutorat-3d-lesson\work"
OLD = r"D:\VideoWork\Projects\tutorat-3d-lesson\atlas\app\assets\voice\voice.wav"
NEW = W + r"\demucs\htdemucs\tg_full\vocals.wav"
SR, HOP = 16000, 320  # 20 ms


def feats(p):
    x, sr = sf.read(p, dtype="float32")
    if x.ndim > 1: x = x.mean(1)
    x = torchaudio.functional.resample(torch.from_numpy(x), sr, SR)
    mf = torchaudio.transforms.MFCC(SR, n_mfcc=20, melkwargs=dict(n_fft=1024, hop_length=HOP, n_mels=40))(x).numpy().T
    mf = mf[:, 1:]  # drop energy term
    mf = (mf - mf.mean(0)) / (mf.std(0) + 1e-6)
    return mf / (np.linalg.norm(mf, axis=1, keepdims=True) + 1e-6)


a, b = feats(OLD), feats(NEW)
C = 1 - a @ b.T  # cosine distance, (len_old, len_new)
n, m = C.shape
INF = np.float32(1e9)
D = np.full((n, m), INF, np.float32); P = np.zeros((n, m), np.int8)
D[0, :4] = np.cumsum(C[0, :4])  # may start a little late on the new side
for i in range(1, n):
    prev = D[i - 1]
    cands = np.stack([prev, np.r_[INF, prev[:-1]], np.r_[INF, INF, prev[:-2]], np.r_[INF, INF, INF, prev[:-3]]])
    k = cands.argmin(0); D[i] = C[i] + cands[k, np.arange(m)]; P[i] = k
j = int(D[-1].argmin()); path = [(n - 1, j)]
for i in range(n - 1, 0, -1):
    j -= int(P[i, j]); path.append((i - 1, j))
path = path[::-1]
old = [round(i * HOP / SR, 3) for i, _ in path]; new = [round(j * HOP / SR, 3) for _, j in path]
json.dump({"old": old, "new": new}, open(W + r"\tg_warp.json", "w"))
print("frames", n, m, "end old->new", old[-1], new[-1], "mean cost", float(np.mean([C[i, j] for i, j in path])))
for t in (0.65, 2.95, 9.6, 14.7, 20.22, 24.0, 29.47, 33.85, 36.66, 39.85, 44.74, 47.17, 51.2, 53.07, 53.3, 55.4, 56.0, 59.08):
    print(f"old {t:6.2f} -> new {np.interp(t, old, new):6.2f}")
