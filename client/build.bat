@echo off
python -m pip install pyinstaller keyboard websockets pillow emoji
for /f %%v in ('python -c "import client; print(client.APP_VERSION)"') do set VER=%%v
python -m PyInstaller --noconfirm --onedir --windowed --name Sync --icon sync.ico --collect-data emoji client.py
if errorlevel 1 exit /b 1
set ISCC=
for %%p in ("%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" "%ProgramFiles%\Inno Setup 6\ISCC.exe") do if exist %%p set ISCC=%%~p
if "%ISCC%"=="" (
  echo Inno Setup 6 not found. Install it from jrsoftware.org and run this again.
  exit /b 1
)
"%ISCC%" /DAppVersion=%VER% installer.iss
