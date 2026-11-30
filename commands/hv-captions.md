---
description: Rebuild and show the caption list of a reel project for approval (checkpoint 2)
argument-hint: [project name]
---
Use the `stage-captions` skill for project $ARGUMENTS: run `python -m halimvideo stage plan --project $ARGUMENTS`
and show CAPTIONS.md as a numbered list (time + text). Ask the user to approve or correct; apply corrections to the
script or work/chunks.json, never to plan.json.