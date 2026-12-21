@echo off
setlocal

cd /d "%~dp0"
python tools\update_samples_from_local_excel.py %*
pause
