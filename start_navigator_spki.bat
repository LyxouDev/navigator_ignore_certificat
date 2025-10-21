@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
set "PY=%SCRIPT_DIR%.env\Scripts\python.exe"
set "SCRIPT=%SCRIPT_DIR%launch_browser.py"
set "PROFILE=%SCRIPT_DIR%browser_profile"

REM Lance Edge en mode app, sans plein écran par défaut, ignore les certificats auto-signés et applique SPKI auto
if exist "%PY%" (
    "%PY%" "%SCRIPT%" --browser edge --mode app --url "https://192.168.1.65" --spki-auto --user-data-dir "%PROFILE%"
) else (
    python "%SCRIPT%" --browser edge --mode app --url "https://192.168.1.65" --spki-auto --user-data-dir "%PROFILE%"
)

endlocal