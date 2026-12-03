@echo off
rem Start in the launcher folder so shortcuts work too.
cd /d "%~dp0"
python app.py
if errorlevel 1 pause
