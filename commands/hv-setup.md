---
description: Install and check everything halimvideo needs (Python package, ffmpeg, Node/HyperFrames, Whisper, Demucs) and set the work folders
---
1. Install the library: `python -m pip install -e "${CLAUDE_PLUGIN_ROOT}[speech,voice]"` (add `studio-voice` only if
   the user wants the studio voice preset). On Windows CPU keep `ctranslate2==4.6.0` and `setuptools<80`.
2. Ask where heavy work should go (a drive with space; projects, renders and temp go there) and where finished videos
   go, then run `python -m halimvideo setup --work-root <dir> --exports-dir <dir> [--brand <name>]`.
3. Read its OK/MISSING list. For anything missing give the exact install command (ffmpeg, Node 20+,
   `npm i -g hyperframes` or npx, `pip install "yt-dlp[default]"`, Chrome for HyperFrames renders).
4. If no brand pack exists, offer `/hv-brand`.
5. Report the system-drive free space and warn under 2 GB.