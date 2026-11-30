"""Word timings for the voice with faster-whisper large-v3 int8 (CPU). Audio loaded with soundfile (av 19 breaks the
built-in decoder). Text is Whisper's draft; caption text is corrected by hand afterwards."""
import json, sys
import soundfile as sf
from faster_whisper import WhisperModel

sys.stdout.reconfigure(encoding="utf-8")
wav = sys.argv[1]; out = sys.argv[2]
audio, sr = sf.read(wav, dtype="float32")
assert sr == 16000, sr
model = WhisperModel("large-v3", device="cpu", compute_type="int8")
segs, info = model.transcribe(audio, language="ar", task="transcribe", word_timestamps=True, vad_filter=False,
                              initial_prompt="الدارجة الجزائرية. arrêt cardiaque, DSA, défibrillateur semi-automatique, "
                                             "protection civile 14, RCP, réanimation cardio-pulmonaire, compressions, insufflations.")
res = []
for s in segs:
    res.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
                "words": [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for w in (s.words or [])]})
    print(f"{s.start:6.2f}-{s.end:6.2f}  {s.text.strip()}", flush=True)
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
