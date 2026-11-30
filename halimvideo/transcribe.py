"""Word timings with faster-whisper (task=transcribe, never translate) + onset correction.

Lessons baked in:
- faster-whisper's own audio decoder breaks with `av` 19: load the wav with soundfile, pass samples.
- ctranslate2 4.8.5 crashes on model load on some CPUs: pin ctranslate2==4.6.0 (+ setuptools<80).
- large-v3 writes Darija as standard Arabic: use it for TIMINGS only; caption text comes from the user's script.
- Whisper word starts swallow the silence before a word: `correct_onsets` moves each start to the first sound
  after the last >=150 ms silence inside the word window. On a noisy take run it on the clean (Demucs) voice.
"""
import os
from .util import ffmpeg, write_json, read_json, level_profile


def to_wav16k(media, out):
    ffmpeg("-i", media, "-vn", "-ac", "1", "-ar", "16000", out); return out


def transcribe(media, out_json, language="ar", model="large-v3", compute="int8", prompt=None, work=None):
    import soundfile as sf
    from faster_whisper import WhisperModel
    work = work or os.path.dirname(out_json)
    wav = to_wav16k(media, os.path.join(work, "voice_16k.wav"))
    audio, _ = sf.read(wav, dtype="float32")
    m = WhisperModel(model, device="cpu", compute_type=compute, cpu_threads=os.cpu_count())
    segs, info = m.transcribe(audio, language=language, task="transcribe", word_timestamps=True, vad_filter=False,
                              beam_size=5, initial_prompt=prompt, condition_on_previous_text=False)
    words = []
    for s in segs:
        print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text.strip()}", flush=True)
        for w in s.words:
            words.append({"s": round(w.start, 3), "e": round(w.end, 3), "w": w.word.strip(), "p": round(w.probability, 3)})
    write_json(out_json, words)
    return words


def correct_onsets(words, clean_wav, floor_offset_db=22, min_silence_s=0.15):
    """Return a copy of words with starts moved past leading silence (see module doc)."""
    import numpy as np
    db, _ = level_profile(clean_wav)
    thr = float(np.percentile(db, 90)) - floor_offset_db
    q = int(round(min_silence_s * 100)); out = []
    for w in words:
        w = dict(w); a, b = int(w["s"] * 100), min(int(w["e"] * 100), len(db))
        quiet, hit = 0, None
        for i in range(a, b):
            if db[i] <= thr:
                quiet += 1
            else:
                if hit is None or quiet >= q: hit = i
                quiet = 0
        if hit is not None and hit / 100 < w["e"] - 0.08:
            w["s"] = round(hit / 100, 3)
        out.append(w)
    return out, thr
