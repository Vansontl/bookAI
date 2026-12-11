@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title TLU SmartBook Studio - Dev Mode (Backend + Vite HMR)

if not exist ".venv\Scripts\python.exe" (
    echo [LOI] Khong tim thay .venv\Scripts\python.exe. Hay chay scripts\setup.ps1 truoc.
    pause
    exit /b 1
)

echo [DEV] Khoi dong FastAPI backend tren http://127.0.0.1:8000 (cua so rieng)...
start "TLU SmartBook Backend (8000)" cmd /k "cd /d ""%~dp0"" && "".venv\Scripts\python.exe"" -m uvicorn services.api.app.main:app --host 127.0.0.1 --port 8000"

echo [DEV] Khoi dong Vite dev server tren http://localhost:5173 ...
cd /d "%~dp0apps\web"
start "" "http://localhost:5173/"
call npm run dev -- --port 5173
