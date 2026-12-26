@echo off
setlocal EnableExtensions

set "PROJECT_DIR=%~dp0"
cd /d "%PROJECT_DIR%"
set "PYTHON=%PROJECT_DIR%.venv\Scripts\python.exe"
if not defined DHEPE_SOURCE set "DHEPE_SOURCE=%USERPROFILE%\Downloads\Photos & Video with Each Condition Document"

if not exist "%PROJECT_DIR%db.sqlite3" (
    echo DHEPE Nepal: existing database missing. No database will be created.
    goto :failed
)
if not exist "%PYTHON%" (
    echo DHEPE Nepal: the existing .venv was not found.
    pause
    exit /b 1
)

echo DHEPE Nepal: checking the existing environment...
"%PYTHON%" -c "import django, PIL.Image, pillow_heif, pypdfium2, axes, whitenoise"
if errorlevel 1 (
    echo DHEPE Nepal: required dependencies are unavailable in .venv.
    pause
    exit /b 1
)

"%PYTHON%" manage.py check
if errorlevel 1 goto :failed
"%PYTHON%" manage.py makemigrations --check --dry-run
if errorlevel 1 goto :failed
"%PYTHON%" manage.py migrate --check
if errorlevel 1 goto :failed

if exist "%DHEPE_SOURCE%" (
    echo DHEPE Nepal: verifying staged educational materials...
    "%PYTHON%" manage.py import_dhepe_assets --source "%DHEPE_SOURCE%" --dry-run
    if errorlevel 1 goto :failed
    if defined DHEPE_EDITOR (
        echo DHEPE Nepal: backing up before importing private drafts...
        "%PYTHON%" manage.py shell -c "from pathlib import Path; from django.conf import settings; from django.db import connection; import sqlite3, shutil, tempfile; assert Path(connection.settings_dict['NAME']).resolve()==Path('db.sqlite3').resolve(); Path('backups').mkdir(exist_ok=True); dest=Path(tempfile.mkdtemp(prefix='launch-',dir='backups')); db=sqlite3.connect(dest/'db.sqlite3'); connection.ensure_connection(); connection.connection.backup(db); db.close(); shutil.copytree(settings.MEDIA_ROOT,dest/'private') if settings.MEDIA_ROOT.exists() else (dest/'private').mkdir(); print(dest)"
        if errorlevel 1 goto :failed
        "%PYTHON%" manage.py shell -c "import os; from django.core.management import call_command; call_command('import_dhepe_assets','--source',os.environ['DHEPE_SOURCE'],'--draft',editor=os.environ['DHEPE_EDITOR'])"
        if errorlevel 1 goto :failed
    ) else (
        echo DHEPE Nepal: no DHEPE_EDITOR was supplied; no database records were imported.
        echo Set DHEPE_EDITOR to an existing authorised bilingual Content Editor username before relaunching.
    )
) else (
    echo DHEPE Nepal: Source directory was not found; skipping material import.
)

echo Opening both public homepages...
set "CHECK_SITE=try { foreach ($lang in 'en','ne') { $url = 'http://127.0.0.1:8000/' + $lang + '/'; $r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 3 -MaximumRedirection 0 $url; if ($r.StatusCode -ne 200 -or $r.Content -notmatch 'DHEPE|dhepe') { return $false } }; return $true } catch { return $false }"
set "OPEN_SITE=Start-Process 'http://127.0.0.1:8000/en/'; Start-Process 'http://127.0.0.1:8000/ne/'"
powershell.exe -NoProfile -Command "if (& { %CHECK_SITE% }) { %OPEN_SITE%; exit 0 }; exit 1"
if not errorlevel 1 exit /b 0
start "" /b powershell.exe -NoProfile -Command "foreach ($attempt in 1..60) { if (& { %CHECK_SITE% }) { %OPEN_SITE%; exit }; Start-Sleep -Milliseconds 500 }; Write-Warning 'DHEPE Nepal did not respond on port 8000.'"
echo English: http://127.0.0.1:8000/en/
echo Nepali:  http://127.0.0.1:8000/ne/
echo Admin:   http://127.0.0.1:8000/admin/
echo.
echo The Django server will remain active until this window is closed.
"%PYTHON%" manage.py runserver 127.0.0.1:8000 --noreload
exit /b %errorlevel%

:failed
echo DHEPE Nepal: startup checks failed; the server was not started.
pause
exit /b 1
