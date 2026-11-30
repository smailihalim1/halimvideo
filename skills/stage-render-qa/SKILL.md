---
name: stage-render-qa
description: halimvideo stage - render a new numbered version in the background, run the QA checks (size, fps, duration, loudness on the rendered file, blank first frame, frame sheet) plus the qa-reviewer agent, send the draft, handle revisions and export the approved version with credits. Use for render, "where are all versions", final delivery.
---

# Render, QA, deliver

1. `python -m halimvideo stage render --project <p>` (run in the background; TEMP goes to the work drive) →
   `renders/vN.mp4`, never overwriting. If rendering from inside the app is blocked (Node child processes), write a
   `RENDER.bat` that runs `npx hyperframes render` from a normal PowerShell window and ask the user to start it.
2. `python -m halimvideo stage qa --project <p>` → `work/qa.json` (+ `qa_sheet.jpg`, `qa_frame0.png`). LOOK at the sheet.
   For drafts and finals also start the **qa-reviewer** agent (checklist + tokens vs the render).
3. Loudness off → `stage loudness-fix` → re-render (new version).
4. Send the video to the user (SendUserFile) with: length, fps, LUFS/peak, what changed, what you could not check
   (you can't hear audio: say so).
5. Revisions: change shots/chunks/choices → rebuild → sound → render vN+1. Reverting a rejected change: undo only it.
6. Approved: `python -m halimvideo stage export --project <p> [--name file-name]` → exports folder + `<name>_CREDITS.txt`.
   Tell the user where every version is (renders/ v1..vN and the export).
7. Write the project's user choices that should become defaults into the brand pack only if the user agrees.
