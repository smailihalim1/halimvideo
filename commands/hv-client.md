---
description: List clients and their series, or add a new client slot
argument-hint: [list | new <id> "<name>" | <client>]
---
Use the `halimvideo` skill, section "Client → series", for: $ARGUMENTS

- No argument or `list` → `python -m halimvideo clients --series` and summarise each client (status, brand, series ready/planned).
- `new <id> "<name>"` → `python -m halimvideo client-new <id> --name "<name>"`, then show the CHECKLIST.md items to collect.
- A client id → read its client.json, GUIDE.md and series, and say what is ready and what is planned.
