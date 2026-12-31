@echo off
REM Runs the test prompts. Usage: run_experiment.bat 3   (quick test)   or   run_experiment.bat   (all 30)
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python run_experiment.py %1
pause
