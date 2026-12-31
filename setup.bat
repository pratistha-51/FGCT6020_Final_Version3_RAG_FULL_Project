@echo off
REM ===== One-click setup for Version 3 (Windows) =====
REM Double-click this file, or in PowerShell run:  .\setup.bat
cd /d "%~dp0"
echo.
echo === Step 1: looking for Python 3.11 or 3.12 ===
set PYV=
py -3.11 --version >nul 2>nul
if not errorlevel 1 set PYV=3.11
if not defined PYV (
  py -3.12 --version >nul 2>nul
  if not errorlevel 1 set PYV=3.12
)
if not defined PYV (
  echo ERROR: Python 3.11 was not found.
  echo Install it from https://www.python.org/downloads/ and tick "Add python.exe to PATH".
  pause
  exit /b 1
)
echo Using Python %PYV%

echo.
echo === Step 2: creating the virtual environment (.venv) ===
if not exist .venv\Scripts\python.exe py -%PYV% -m venv .venv
call .venv\Scripts\activate.bat
python -c "import sys; sys.exit(0 if sys.version_info[:2] in [(3,11),(3,12)] else 1)"
if errorlevel 1 (
  echo ERROR: the .venv folder was made with the wrong Python version.
  echo Delete the .venv folder, then run setup.bat again.
  pause
  exit /b 1
)

echo.
echo === Step 3: installing all packages (this can take a few minutes) ===
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo ERROR: package installation failed. Scroll up, copy the last 20 lines and ask for help.
  pause
  exit /b 1
)

echo.
echo === Step 4: checking everything works ===
python check_setup.py
echo.
echo Setup finished. Start the app by double-clicking run_app.bat
pause
