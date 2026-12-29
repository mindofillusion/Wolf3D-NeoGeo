@echo off
setlocal
cd /d "%~dp0"
if "%~1"=="" (
  echo Deposer le ZIP de la demo WL1 sur ce fichier.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo Installer les dependances selon LISEZ-MOI.md.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -B importer.py "%~1" --sortie "Wolf3D-NeoGeo-WL1"
set "result=%ERRORLEVEL%"
pause
exit /b %result%
