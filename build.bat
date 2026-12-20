@echo off
title V Player - Build

cd /d "%~dp0"

echo =====================================
echo       V PLAYER - BUILD SYSTEM
echo =====================================

if not exist "venv" (
    echo Creating venv...
    py -m venv venv
)

echo.
echo Install dependency...

venv\Scripts\python.exe -m pip install --upgrade pip
venv\Scripts\python.exe -m pip install yt-dlp certifi pyinstaller

echo.
echo Creating EXE...

venv\Scripts\python.exe -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --onefile ^
    --windowed ^
    --name "V-Video-Downloader" ^
    --paths "src" ^
    --hidden-import config ^
    --hidden-import downloader ^
    --hidden-import errors ^
    --hidden-import constants ^
    --hidden-import i18n ^
    --hidden-import locales ^
    --hidden-import locales.de ^
    --hidden-import locales.en ^
    --collect-all yt_dlp ^
    --collect-data certifi ^
    --add-binary "ffmpeg\ffmpeg.exe;ffmpeg" ^
    --add-binary "ffmpeg\ffprobe.exe;ffmpeg" ^
    src\v_downloader.py

echo.
echo BUILD FERTIG!
echo EXE: dist\V-Video-Downloader.exe
pause
