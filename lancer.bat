@echo off
rem Double-cliquer pour installer les librairies et ouvrir l'application
cd /d "%~dp0"
if not exist .venv python -m venv .venv
.venv\Scripts\python -m pip install -q -r requirements.txt
echo Lancement de l application, le navigateur va s ouvrir...
.venv\Scripts\python app\app.py
pause
