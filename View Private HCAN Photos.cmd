@echo off
setlocal
set "GALLERY=%~dp0private\web-review\en-gallery.html"
if not exist "%GALLERY%" (
    echo Private HCAN gallery not found.
    pause
    exit /b 1
)
powershell.exe -NoProfile -Command "Start-Process (([uri]$env:GALLERY).AbsoluteUri + '#photos')"
