#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

echo "====================================="
echo "    V VIDEO DOWNLOADER - BUILD"
echo "====================================="

if [ ! -d "venv" ]; then
    echo "Creating venv..."
    python3 -m venv venv
fi

echo "Installing dependencies..."
venv/bin/python -m pip install --upgrade pip
venv/bin/python -m pip install --upgrade -r requirements.txt

icon_options=()
case "$(uname -s)" in
    Darwin)
        icon_options=(--icon "resources/icon.icns" --osx-bundle-identifier "com.v-video-downloader.app")
        ;;
    *)
        # Linux uses the bundled PNG for the window icon via Tkinter iconphoto.
        ;;
esac

echo "Creating executable..."
venv/bin/python -m PyInstaller \
    --noconfirm \
    --clean \
    --onefile \
    --windowed \
    --name "V-Video-Downloader" \
    "${icon_options[@]}" \
    --paths "." \
    --hidden-import src.config \
    --hidden-import src.constants \
    --hidden-import src.downloader \
    --hidden-import src.errors \
    --hidden-import src.i18n \
    --hidden-import src.main \
    --hidden-import src.locales \
    --hidden-import src.locales.de \
    --hidden-import src.locales.en \
    --hidden-import src.utils \
    --hidden-import src.v_downloader \
    --hidden-import src.v_downloader.__main__ \
    --collect-all yt_dlp \
    --collect-data certifi \
    --add-data "resources/icon.png:resources" \
    --add-data "resources/icon.ico:resources" \
    --add-data "resources/icon.icns:resources" \
    src/main.py

echo "BUILD DONE!"
echo "Output: dist/V-Video-Downloader"
