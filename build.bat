@echo off
setlocal
cd /d "%~dp0"

python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller

python -m PyInstaller --noconfirm --onefile --windowed ^
  --icon="nstools.ico" ^
  --add-data "nstools.ico;." ^
  --name="NSTools" ^
  --collect-all customtkinter ^
  nstools.py

echo.
echo Build complete: dist\NSTools.exe
pause
