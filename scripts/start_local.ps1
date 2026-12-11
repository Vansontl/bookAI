# Launch FastAPI Backend + Static/Dev Frontend for TLU SmartBook Studio
param(
    [switch]$Prod
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "Khoi dong FastAPI backend tren http://127.0.0.1:8000 ..."
Start-Process -FilePath "$Root\.venv\Scripts\python.exe" -ArgumentList "-m uvicorn services.api.app.main:app --host 127.0.0.1 --port 8000" -WorkingDirectory $Root

Set-Location "$Root\apps\web"
if ($Prod) {
    Write-Host "Khoi dong Vite preview tren http://127.0.0.1:5173 ..."
    npx vite preview --port 5173 --strictPort
} else {
    Write-Host "Khoi dong Vite dev server tren http://127.0.0.1:5173 ..."
    npx vite --port 5173
}
