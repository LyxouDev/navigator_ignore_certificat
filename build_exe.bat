@echo off
setlocal enableextensions

REM Dossier du projet
set "PROJECT_DIR=%~dp0"

REM Cherche Python dans le venv puis sur le système
set "PY_VENV=%PROJECT_DIR%.env\Scripts\python.exe"
if exist "%PY_VENV%" (
  set "PY=%PY_VENV%"
) else (
  where python >nul 2>&1
  if %errorlevel%==0 (
    for /f "delims=" %%i in ('where python') do set "PY=%%i"
  ) else (
    echo [ERREUR] Python introuvable. Installez Python ou creez .env.
    exit /b 1
  )
)

REM Argument optionnel: "console" pour garder la console, sinon noconsole
set "MODE=%~1"
if /I "%MODE%"=="console" (
  set "CONSOLE_SWITCH="
) else (
  set "CONSOLE_SWITCH=--noconsole"
)

echo [INFO] Mise a jour de pip et installation de PyInstaller...
"%PY%" -m pip install --upgrade pip
if errorlevel 1 (
  echo [ERREUR] Echec mise a jour de pip.
  exit /b 1
)
"%PY%" -m pip install --upgrade pyinstaller
if errorlevel 1 (
  echo [ERREUR] Echec installation de PyInstaller.
  exit /b 1
)

REM Compilation en executable unique (OneFile)
echo [INFO] Compilation de launch_browser.py en executable...
"%PY%" -m PyInstaller --name PyNavigator --onefile %CONSOLE_SWITCH% --collect-all cryptography --hidden-import cryptography.hazmat.bindings._rust "%PROJECT_DIR%launch_browser.py"
if errorlevel 1 (
  echo [ERREUR] Echec de la compilation.
  exit /b 1
)

echo [SUCCES] Executable genere : "%PROJECT_DIR%dist\PyNavigator.exe"
echo Utilisation: dist\PyNavigator.exe --browser edge --mode app --url "https://192.168.1.65" --spki-auto

endlocal