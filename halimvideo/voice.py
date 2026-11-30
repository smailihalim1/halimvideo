"""Voice presets. Always run on the WHOLE take before cutting (Demucs needs context; timings use the result).

raw      : untouched (mono, 48 kHz). Use when the user wants "the voice like the raw video".
denoise  : DEFAULT. Demucs htdemucs_ft vocal stem only + 60 Hz high-pass. Removes car/room noise
           (measured -22 dB -> -81 dB floor) with no echo and no tone change. No gate, no EQ, no compressor.
studio   : opt-in only. De-reverb (late-reverb suppression + WPE) + Demucs + EQ/de-ess/gate/compressor.
           Users have found it echoey / "not my voice": offer it only for very roomy recordings.

Always report noise floor before/after (util.noise_report) so the user sees what changed.
"""
import glob, os, sys
from .util import ffmpeg, run, noise_report

PRESETS = ("raw", "denoise", "studio")


def process(media, out_wav, preset="denoise", work=None, shifts=2):
    if preset not in PRESETS:
        raise SystemExit(f"voice preset must be one of {PRESETS}")
    work = work or os.path.join(os.path.dirname(out_wav), "voice_work")
    os.makedirs(work, exist_ok=True)
    raw = os.path.join(work, "raw48.wav")
    ffmpeg("-i", media, "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s24le", raw)
    before = noise_report(raw)
    if preset == "raw":
        ffmpeg("-i", raw, "-c:a", "pcm_s24le", out_wav)
    elif preset == "denoise":
        r44 = os.path.join(work, "raw44.wav")
        ffmpeg("-i", media, "-vn", "-ac", "1", "-ar", "44100", "-c:a", "pcm_s24le", r44)
        run([sys.executable, "-m", "demucs", "--two-stems", "vocals", "-n", "htdemucs_ft", "--float32",
             "--shifts", str(shifts), "-o", os.path.join(work, "demucs"), r44])
        voc = glob.glob(os.path.join(work, "demucs", "*", "raw44", "vocals.wav"))[0]
        ffmpeg("-i", voc, "-af", "pan=mono|c0=0.5*c0+0.5*c1,highpass=f=60:poles=2,aresample=48000", "-c:a", "pcm_s24le", out_wav)
    else:
        run([sys.executable, os.path.join(os.path.dirname(__file__), "_voice_studio.py"), raw, work, out_wav])
    after = noise_report(out_wav)
    return {"preset": preset, "before": before, "after": after}
