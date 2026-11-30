"""halimvideo PreToolUse guard.

1. Blocks Write/Edit into a reel project's source/ folder (originals are never modified).
2. Before a render command (hyperframes render / halimvideo stage render), warns when the system drive has less
   free space than config min_free_gb_system_drive (renders and temp files must go to the work drive).
Exit code 2 = block (message on stderr). Anything else = allow.
"""
import json, os, re, shutil, sys

try:
    ev = json.loads(sys.stdin.buffer.read().decode("utf-8-sig", "replace").strip() or "{}")
except Exception:
    sys.exit(0)
tool = ev.get("tool_name", ""); inp = ev.get("tool_input", {}) or {}

if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
    path = (inp.get("file_path") or inp.get("notebook_path") or "").replace("\\", "/").lower()
    if re.search(r"/projects/[^/]+/source/", path):
        sys.stderr.write("halimvideo: files in a project's source/ folder are the user's originals and are never modified. "
                         "Write derived files to work/, assets/ or video/ instead.\n")
        sys.exit(2)

if tool in ("Bash", "PowerShell"):
    cmd = (inp.get("command") or "").lower()
    if "hyperframes render" in cmd or "stage render" in cmd:
        try:
            cfg = json.load(open(os.path.join(os.path.expanduser("~"), ".halimvideo", "config.json"), encoding="utf-8"))
        except Exception:
            cfg = {}
        need = float(cfg.get("min_free_gb_system_drive", 2.0))
        sysdrive = (os.environ.get("SystemDrive", "C:") + "\\") if os.name == "nt" else "/"
        free = shutil.disk_usage(sysdrive).free / 2**30
        if free < need:
            print(json.dumps({"systemMessage": f"halimvideo: only {free:.1f} GB free on {sysdrive}. Make sure TEMP/TMP and the "
                                               f"render output point to the work drive ({cfg.get('work_root', '?')})."}))
sys.exit(0)
