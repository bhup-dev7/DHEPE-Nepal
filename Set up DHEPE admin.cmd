@echo off
setlocal
cd /d "%~dp0"
set "PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%PYTHON%" goto failed
if not exist "db.sqlite3" goto failed
if /i "%DHEPE_ENV%"=="production" goto failed
"%PYTHON%" manage.py shell -c "from django.contrib.auth import get_user_model; from django.db import connection; from pathlib import Path; import sys; sys.exit(1 if Path(connection.settings_dict['NAME']).resolve()!=Path('db.sqlite3').resolve() else 2 if get_user_model().objects.filter(is_active=True,is_staff=True).exists() else 0)"
if errorlevel 3 goto failed
if errorlevel 2 goto existing
if errorlevel 1 goto failed
echo Create the first local Django administrator.
echo Choose your own username and private password. Press Ctrl+C to cancel.
"%PYTHON%" manage.py createsuperuser
if errorlevel 1 goto failed
"%PYTHON%" manage.py shell -c "from django.core.management import call_command; from django.contrib.auth.models import Group; Group.objects.exists() or call_command('setup_roles')"
if errorlevel 1 goto failed
:existing
echo Staff access is configured. Start DHEPE Nepal before signing in.
start "" "http://127.0.0.1:8000/admin/"
exit /b 0
:failed
echo Setup did not finish. Check the project environment and existing local database.
pause
exit /b 1
