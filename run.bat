@echo off
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo Python install nahi hai. python.org se Python 3.11 ya 3.12 install karo aur Add Python to PATH tick karna.
  pause
  exit /b
)

if not exist ".venv" python -m venv .venv
call ".venv\Scripts\activate.bat"

if not exist ".venv\installed.flag" (
  echo Pehli baar setup ho raha hai, 5 se 10 minute lag sakte hain...
  python -m pip install --upgrade pip
  pip install -r requirements.txt
  pip install pyaudio
  echo done> ".venv\installed.flag"
)

python saathi.py %*
pause
