@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title TLU SmartBook Studio - Launcher

echo ==============================================================
echo   TLU SMARTBOOK STUDIO v2.0 - Khoi dong Ung dung
echo   Truong Dai hoc Thuy loi - Nhom phat trien PentaMind
echo ==============================================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [LOI] Khong tim thay moi truong Python tai .venv\Scripts\python.exe
    echo Hay chay .\scripts\setup.ps1 bang PowerShell truoc.
    pause
    exit /b 1
)

if not exist "apps\web\dist\index.html" (
    echo [INFO] Chua co ban build frontend. Dang chay npm run build...
    pushd apps\web
    call npm run build
    set "BUILD_RC=%ERRORLEVEL%"
    popd
    if not "%BUILD_RC%"=="0" (
        echo [LOI] Build frontend that bai!
        pause
        exit /b %BUILD_RC%
    )
)

for /f "usebackq delims=" %%P in (`".venv\Scripts\python.exe" scripts\launcher_helper.py --find-port`) do set "PORT_STATE=%%P"

for /f "tokens=1,2 delims=:" %%A in ("%PORT_STATE%") do (
    set "STATE_KIND=%%A"
    set "PORT=%%B"
)

if "%STATE_KIND%"=="NONE" (
    echo [LOI] Khong tim thay cong trong tu 8000 den 8010.
    pause
    exit /b 1
)

if "%STATE_KIND%"=="RUNNING" (
    echo [INFO] Ung dung TLU SmartBook Studio dang chay san tai http://127.0.0.1:%PORT%/
    if /i "%~1"=="--check" (
        echo [CHECK PASS] Server health verified on port %PORT%.
        exit /b 0
    )
    if /i not "%~1"=="--no-browser" start "" "http://127.0.0.1:%PORT%/"
    exit /b 0
)

if /i "%~1"=="--check" (
    echo [CHECK] Dang kiem thu khoi dong server tren http://127.0.0.1:%PORT%/ ...
    ".venv\Scripts\python.exe" scripts\launcher_helper.py --check-port %PORT%
    exit /b %ERRORLEVEL%
)

echo [INFO] Dang khoi dong may chu tai: http://127.0.0.1:%PORT%/
echo [INFO] Trinh duyet se tu dong mo khi may chu san sang.
echo [INFO] Giu cua so nay mo khi su dung; nhan Ctrl+C hoac dong cua so de tat.
echo.

if /i not "%~1"=="--no-browser" (
    start "" /b ".venv\Scripts\python.exe" scripts\launcher_helper.py --wait-open %PORT%
)

".venv\Scripts\python.exe" -m uvicorn services.api.app.main:app --host 127.0.0.1 --port %PORT%
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" (
    echo.
    echo [LOI] May chu dung voi ma loi %RC%.
    pause
)
exit /b %RC%
