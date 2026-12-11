# Setup script for TLU SmartBook Studio (Windows PowerShell)
param()
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "=== 1. Kiem tra Python virtualenv & Dependencies ==="
if (!(Test-Path ".venv\Scripts\python.exe")) {
    python -m venv .venv
}
.\.venv\Scripts\pip.exe install -r requirements.lock.txt

Write-Host "=== 2. Kiem tra Frontend Dependencies & Build ==="
Set-Location "$Root\apps\web"
npm ci
npx tsc -b
npm run build

Set-Location $Root
Write-Host "=== 3. Chay Doctor kiem tra Blender, FFmpeg, Word, GPU ==="
.\.venv\Scripts\python.exe scripts\doctor.py
Write-Host "Hoan tat cai dat TLU SmartBook Studio!"
