@echo off
rem Default: open the visualisation in the browser. "run.bat headless [args]" runs without it.
cd /d "%~dp0"
if not exist .venv python -m venv .venv
call .venv\Scripts\activate.bat
pip install -q --disable-pip-version-check -r requirements.txt
if "%1"=="headless" (shift & python run.py %1 %2 %3 %4) else (solara run server.py --open)
