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

python -m pip install --upgrade pip
pip install -r requirements.txt
pip install pyaudio
pip install pyinstaller

echo.
echo EXE ban raha hai, 3 se 8 minute lag sakte hain...
pyinstaller --onefile --name Saathi ^
  --collect-all speech_recognition ^
  --collect-all pywhatkit ^
  --collect-all pywinauto ^
  --collect-submodules pyttsx3 ^
  --hidden-import win32com ^
  --hidden-import win32com.client ^
  --hidden-import comtypes ^
  saathi.py

echo.
if exist "dist\Saathi.exe" (
  echo Ho gaya. Application yahan hai: %~dp0dist\Saathi.exe
) else (
  echo Build fail hua. Upar ka error text mujhe bhej do.
)
pause
