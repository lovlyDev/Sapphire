@echo off
setlocal
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
    python -m venv .venv || goto failed
)
"%PY%" -c "import importlib.util,sys; sys.exit(importlib.util.find_spec('numpy') is None)" || (
    "%PY%" -m pip install -r requirements.txt || goto failed
)
"%PY%" -B eye.py || goto failed
exit /b 0
:failed
pause
exit /b 1
