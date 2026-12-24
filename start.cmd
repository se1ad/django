@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv
    if errorlevel 1 goto failed
)
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import django, PIL; assert django.VERSION[:2] == (5, 2)" >nul 2>nul
if errorlevel 1 (
    "%PY%" -m pip install -r requirements.txt
    if errorlevel 1 goto failed
)
set "DEMO="
if not exist "db.sqlite3" set "DEMO=yes"
"%PY%" manage.py migrate --noinput
if errorlevel 1 goto failed
if defined DEMO (
    "%PY%" manage.py seed_blog_demo
    if errorlevel 1 goto failed
)
echo Open http://127.0.0.1:8000/ in your browser. Press Ctrl+C to stop.
"%PY%" manage.py runserver 127.0.0.1:8000 --noreload
if errorlevel 1 goto failed
exit /b 0
:failed
echo Check Python 3.12, your network connection and the error above.
pause
exit /b 1
