# Update the vendored reanimate skill from upstream and (re)install its script dependencies.
#   tools\update_reanimate.ps1               -> pull latest upstream, replace skills\reanimate (keeps a .bak), install deps
#   tools\update_reanimate.ps1 -InstallOnly  -> only install deps (bun if present, else npm) + Playwright Chromium
param([switch]$InstallOnly, [string]$Repo = "https://github.com/NiazMorshed2007/reanimate")
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$skill = Join-Path $root "skills\reanimate"
if (-not $InstallOnly) {
  $tmp = Join-Path $env:TEMP ("reanimate-" + [guid]::NewGuid().ToString("N"))
  git clone --depth 1 $Repo $tmp
  $srcSkill = if (Test-Path (Join-Path $tmp "SKILL.md")) { $tmp } else { (Get-ChildItem $tmp -Recurse -Filter SKILL.md | Select-Object -First 1).DirectoryName }
  if (Test-Path $skill) { Remove-Item -Recurse -Force "$skill.bak" -ErrorAction SilentlyContinue; Move-Item $skill "$skill.bak" }
  robocopy $srcSkill $skill /E /XD node_modules .git | Out-Null
  $commit = git -C $tmp rev-parse --short HEAD
  Set-Content -Encoding utf8 (Join-Path $skill "UPSTREAM.txt") "$Repo @ $commit ($(Get-Date -Format yyyy-MM-dd))"
  Remove-Item -Recurse -Force $tmp
}
Push-Location (Join-Path $skill "scripts")
if (Get-Command bun -ErrorAction SilentlyContinue) { bun install --silent; bunx playwright install chromium }
else { npm install --silent; npx playwright install chromium }
Pop-Location
Write-Host "reanimate ready: $skill"
