param(
    [ValidateSet("preview","full")][string]$Mode = "preview",
    [ValidateSet("BLENDER_EEVEE_NEXT","CYCLES")][string]$Engine = "BLENDER_EEVEE_NEXT",
    [string]$BlenderPath = ""
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
if (-not $BlenderPath -and $env:BLENDER_EXECUTABLE) {
    $BlenderPath = $env:BLENDER_EXECUTABLE
}
if (-not $BlenderPath) {
    $dotenv = Join-Path $root ".env"
    if (Test-Path -LiteralPath $dotenv) {
        $line = Get-Content -LiteralPath $dotenv | Where-Object { $_ -match '^\s*BLENDER_EXECUTABLE\s*=' } | Select-Object -First 1
        if ($line) { $BlenderPath = (($line -split '=',2)[1]).Trim().Trim('"').Trim("'") }
    }
}
if (-not $BlenderPath) {
    $cmd = Get-Command blender -ErrorAction SilentlyContinue
    if ($cmd) { $BlenderPath = $cmd.Source }
}
if (-not $BlenderPath) {
    $base = Join-Path $env:ProgramFiles "Blender Foundation"
    if (Test-Path -LiteralPath $base) {
        $found = Get-ChildItem -LiteralPath $base -Directory | Sort-Object Name -Descending | ForEach-Object { Join-Path $_.FullName "blender.exe" } | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
        if ($found) { $BlenderPath = $found }
    }
}
if (-not $BlenderPath -or -not (Test-Path -LiteralPath $BlenderPath -PathType Leaf)) {
    throw "Blender not found. Use -BlenderPath 'C:\path\to\blender.exe'."
}
foreach ($exe in @("ffmpeg","ffprobe")) {
    if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { throw "$exe not found on PATH." }
}
Push-Location $root
try {
    & $BlenderPath --background --python-exit-code 1 --python "blender/pipeline/render_cinematic_v33.py" -- --mode $Mode --engine $Engine
    if ($LASTEXITCODE -ne 0) { throw "Blender pipeline failed (exit $LASTEXITCODE). Published media unchanged." }
} finally {
    Pop-Location
}
