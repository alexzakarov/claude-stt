@echo off
echo Building STT Client Executable...
echo.

REM Change to client directory
cd /d "%~dp0"

REM Run PyInstaller
pyinstaller --noconfirm ^
    --onefile ^
    --console ^
    --name "STT-Client" ^
    --icon=NONE ^
    --add-data "requirements.txt;." ^
    --hidden-import "numpy.core._methods" ^
    --hidden-import "numpy.lib.format" ^
    --hidden-import "scipy.special._ufuncs_cxx" ^
    --hidden-import "sounddevice" ^
    --hidden-import "websockets" ^
    --hidden-import "keyboard" ^
    --hidden-import "pyautogui" ^
    --hidden-import "pyperclip" ^
    --collect-all sounddevice ^
    --collect-all scipy ^
    client.py

echo.
echo Build complete! Executable located at: dist\STT-Client.exe
echo.
pause
