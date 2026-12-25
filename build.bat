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
echo Checking FFmpeg...

if exist "ffmpeg\ffmpeg.exe" if exist "ffmpeg\ffprobe.exe" (
    echo FFmpeg already present in ffmpeg folder.
    goto :ffmpeg_ready
)

echo Downloading FFmpeg to ffmpeg folder...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
    "$ErrorActionPreference='Stop';" ^
    "$ProgressPreference='SilentlyContinue';" ^
    "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12;" ^
    "$url='https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip';" ^
    "$tmp=Join-Path $env:TEMP 'vvd_ffmpeg_download';" ^
    "if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force };" ^
    "New-Item -ItemType Directory -Path $tmp -Force | Out-Null;" ^
    "try {" ^
    "    $zip=Join-Path $tmp 'ffmpeg.zip';" ^
    "    $extracted=Join-Path $tmp 'extracted';" ^
    "    Write-Host 'Downloading ffmpeg-release-essentials.zip ...';" ^
    "    Invoke-WebRequest -Uri $url -OutFile $zip -UseBasicParsing -TimeoutSec 300;" ^
    "    Expand-Archive -Path $zip -DestinationPath $extracted;" ^
    "    $ffmpeg=Get-ChildItem -Path $extracted -Recurse -Filter 'ffmpeg.exe' | Select-Object -First 1;" ^
    "    $ffprobe=Get-ChildItem -Path $extracted -Recurse -Filter 'ffprobe.exe' | Select-Object -First 1;" ^
    "    if (-not $ffmpeg -or -not $ffprobe) { throw 'ffmpeg.exe or ffprobe.exe missing in downloaded archive.' };" ^
    "    $dest=Join-Path (Get-Location).Path 'ffmpeg';" ^
    "    New-Item -ItemType Directory -Path $dest -Force | Out-Null;" ^
    "    Copy-Item $ffmpeg.FullName (Join-Path $dest 'ffmpeg.exe') -Force;" ^
    "    Copy-Item $ffprobe.FullName (Join-Path $dest 'ffprobe.exe') -Force;" ^
    "    Write-Host 'FFmpeg downloaded successfully.';" ^
    "} finally {" ^
    "    if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force };" ^
    "}"

if errorlevel 1 (
    echo.
    echo ERROR: FFmpeg download failed.
    echo Place ffmpeg.exe and ffprobe.exe in the ffmpeg folder manually and run build.bat again.
    pause
    exit /b 1
)

:ffmpeg_ready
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
