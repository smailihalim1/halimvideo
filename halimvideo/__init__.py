"""halimvideo: the one library behind the halimvideo plugin.

Every pipeline stage (ingest, transcribe, voice, cut, captions, assets, build, sound, render QA, measure)
lives here once, takes paths as arguments and reads its values from the style tokens + brand pack +
project.json, so nothing is copied into projects any more.
"""
__version__ = "0.1.0"
