# AI Storytelling Assistant - Version 3 (Final: RAG memory) - FULL PACKAGE

## Easiest way (Windows)
1. Install Python 3.11 (python.org, tick "Add python.exe to PATH") and the Ollama app.
2. Open a terminal and run:  ollama pull llama3.2:3b   (or llama3.2:1b, then edit config.py)
3. Double-click setup.bat   (or in PowerShell:  .\setup.bat)  - creates .venv, installs ALL packages, runs checks
4. Double-click run_app.bat   (or:  .venv\Scripts\activate  then  python -m streamlit run app.py)

## Manual way (PowerShell, inside this folder)
   py -3.11 -m venv .venv
   .venv\Scripts\activate
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   python check_setup.py
   python -m streamlit run app.py

## Experiment and tests
   run_experiment.bat 3     (quick test)  |  run_experiment.bat   (all 30 prompts -> outputs\results_v3.csv)
   run_tests.bat            (or: python -m pytest -q)

## Troubleshooting
- "No module named chromadb"  -> .venv not active, or install not run. Do the manual steps above.
- "enable_truncation"         -> python -m pip install "tokenizers>=0.21,<0.22"
- "Microsoft Visual C++ 14.0 required" -> install Microsoft C++ Build Tools, then run setup.bat again
- "Could not reach the AI model" -> open the Ollama app; run ollama pull <model in config.py>
- Wrong Python version (3.13+)  -> delete the .venv folder, install Python 3.11, run setup.bat again

## Files
app.py | lore.py | retrieve.py | prompts.py | llm_utils.py | logger.py | config.py
world.json (story world) | test_prompts.json (30 prompts) | check_setup.py | run_experiment.py
requirements.txt (every package) | setup.bat run_app.bat run_experiment.bat run_tests.bat
