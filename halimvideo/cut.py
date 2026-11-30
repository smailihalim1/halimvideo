"""Pause trimming. One segment list drives the audio AND the video (lips stay in sync).

segments(): keep every word; a pause longer than `max_pause` collapses to `pad_before + pad_after`.
apply_audio()/apply_video(): cut with short fades at each join (no clicks).
mapper(): raw time -> cut time, used for captions, shots and B-roll.
"""
from .util import ffmpeg


def segments(words, max_pause=0.45, pad_before=0.15, pad_after=0.15, tail=0.25, lead=0.05):
    ws = sorted(words, key=lambda w: w["s"])
    segs, a, last = [], max(0.0, ws[0]["s"] - lead), ws[0]["e"]
    for w in ws[1:]:
        if w["s"] - last > max_pause:
            segs.append([round(a, 3), round(last + pad_after, 3)]); a = w["s"] - pad_before
        last = max(last, w["e"])
    segs.append([round(a, 3), round(last + tail, 3)])
    return segs


def mapper(segs):
    def m(t):
        acc = 0.0
        for s, e in segs:
            if t < s: return acc
            if t <= e: return acc + t - s
            acc += e - s
        return acc
    return m


def length(segs):
    return round(sum(e - s for s, e in segs), 3)


def apply_audio(src_wav, segs, out_wav, fade=0.02):
    n = len(segs)
    f = "".join(f"[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d={fade},afade=t=out:st={e - s - fade:.3f}:d={fade}[a{i}];"
                for i, (s, e) in enumerate(segs))
    ffmpeg("-i", src_wav, "-filter_complex", f + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,aresample=48000[out]",
           "-map", "[out]", "-c:a", "pcm_s24le", out_wav)


def apply_video(src, segs, out_mp4, vf="fps=30", crf=19):
    """vf: extra filter after the concat (e.g. a face crop 'fps=30,crop=720:900:0:230,scale=580:-2')."""
    n = len(segs)
    f = "".join(f"[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS[v{i}];" for i, (s, e) in enumerate(segs))
    ffmpeg("-i", src, "-filter_complex", f + "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,{vf}[out]",
           "-map", "[out]", "-c:v", "libx264", "-crf", str(crf), "-pix_fmt", "yuv420p", out_mp4)


def excerpt(src, start, dur, out_mp4, crf=19):
    ffmpeg("-ss", f"{start:.3f}", "-i", src, "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", str(crf), "-pix_fmt", "yuv420p", "-an", out_mp4)
