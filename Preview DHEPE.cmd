@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto failed
if not exist "db.sqlite3" goto failed
if not exist "private\web-review\en-gallery.html" goto failed
".venv\Scripts\python.exe" manage.py check
if errorlevel 1 goto failed
".venv\Scripts\python.exe" preview_local.py
if not errorlevel 1 exit /b 0
:failed
echo Unable to open the local DHEPE photo preview.
pause
exit /b 1
