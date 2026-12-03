# Installing halimvideo (for a new user)

You need Claude Code (desktop app or CLI) and about 15 minutes.

## 1. Tools (once)
| Tool | Check | Install |
|---|---|---|
| Python 3.10+ | `python --version` | python.org (tick "Add to PATH") |
| FFmpeg | `ffmpeg -version` | Windows: `winget install Gyan.FFmpeg` · macOS: `brew install ffmpeg` |
| Node.js 20+ | `node --version` | nodejs.org (LTS) |
| Google Chrome | | needed by HyperFrames to render videos |
| yt-dlp (for reference links) | `yt-dlp --version` | `pip install "yt-dlp[default]"` |

Keep a few GB free on the drive where videos will be made (Demucs / Whisper models download ~3 GB the first time).

## 2. Add the plugin to Claude Code
**From GitHub (recommended)**, in a terminal:
```
claude plugin marketplace add smailihalim1/halimvideo
claude plugin install halimvideo@halimvideo-marketplace
```
To get updates later: `claude plugin marketplace update halimvideo-marketplace`.

**Desktop app without the CLI**: open `~/.claude/settings.json` (create it if missing) and add, keeping anything already there:
```json
{
  "extraKnownMarketplaces": {
    "halimvideo-marketplace": { "source": { "source": "github", "repo": "smailihalim1/halimvideo" } }
  },
  "enabledPlugins": { "halimvideo@halimvideo-marketplace": true }
}
```

**From a zip (offline)**: unzip `halimvideo-<version>.zip` to a folder you won't move, e.g. `C:\Tools\halimvideo`
(or `~/Tools/halimvideo`), then run `claude plugin marketplace add C:\Tools\halimvideo` and the same
`claude plugin install` line as above. In `settings.json` use
`{ "source": "directory", "path": "C:\\Tools\\halimvideo" }` as the source instead.

## 3. Start a new session
Start a NEW Claude Code session: the `/hv-…` commands appear (`/hv-setup`, `/hv-brand`, `/hv-new`, …).

## 4. Set it up (in Claude Code)
1. `/hv-setup`: installs the `halimvideo` Python package (Whisper + Demucs included), checks every tool and asks where
   projects/renders should go and where finished videos should be exported.
2. `/hv-brand`: your handle, language(s), spelling fixes, how you like your voice cleaned, sounds, end card, badge.
   Your brand pack stays on your computer (`~/.halimvideo/brands/<name>/`), never in the plugin.

## 5. Make a video
`/hv-new` and describe it: "talking-head reel from C:\takes\video.mp4 with this script, Atlas Plates style", or
"copy the style of <reel link> for my video C:\takes\x.mp4". It stops three times for you: plan & assets → captions → draft.

## Notes
- Styles included: Atlas Plates (story/science explainers), Signal Board (tool tutorials), Sky Canvas (motion-graphics
  explainers). Styles you save from references go to `~/.halimvideo/styles/`.
- Stock media is found per video (Pexels / Wikimedia) with licences logged in CREDITS.txt; nothing third-party is bundled
  except OFL fonts.
- Problems: `python -m halimvideo setup` prints what is missing. On Windows CPUs keep `ctranslate2==4.6.0`.
