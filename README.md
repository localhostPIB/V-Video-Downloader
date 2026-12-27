# V Video Downloader

A simple desktop video downloader built with Python, Tkinter, and `yt-dlp`.  
The app provides a small GUI where you can paste a video URL, choose a download folder, and save the video as an MP4 file.

## Features

- Simple Tkinter-based desktop interface
- English and German UI with automatic language detection and a language switcher
- Download videos from supported URLs via `yt-dlp`
- Automatic detection of available quality levels as soon as a URL is entered, selectable in the **Quality** / **Qualität** dropdown
- Cookie-based authentication for age-restricted videos (via `cookies.txt` or directly from a browser)
- Choose a custom download directory (defaults to your `Downloads` folder)
- Progress display and status/log output
- FFmpeg integration for merging audio/video into MP4
- Build scripts for Windows (`build.bat`), Linux, and macOS (`build.sh`) with platform-specific icons

## Requirements

### For running from source

- Python 3.10+ (recommended)
- `pip`
- FFmpeg (`ffmpeg` and `ffprobe`) available either:
  - in a local `ffmpeg/` directory, or
  - installed system-wide and available on `PATH`
- For YouTube: a supported JavaScript runtime — **Deno 2.3+** (recommended), **Node.js 22+**, Bun 1.2.11+, or QuickJS 2023-12-09+ — and internet access to `github.com` (the app enables `yt-dlp`'s `ejs:github` remote component so the challenge solver script can be downloaded automatically). The app detects runtimes automatically (including common Windows install locations such as Program Files, nvm, and Scoop) and passes them to `yt-dlp`; without a supported runtime, YouTube often drops most formats and downloads fail with "Requested format is not available". If runtime detection fails, the log lists the exact reason for each runtime (e.g. outdated Node.js version).

Python dependencies are listed in `requirements.txt`:

- `yt-dlp`
- `certifi`
- `pyinstaller` (only needed for building standalone executables)

## Project Structure

```text
.
├── build.bat              # Windows build script (PyInstaller)
├── build.sh               # Linux/macOS build script (PyInstaller)
├── requirements.txt       # Python dependencies
├── ffmpeg/                # Place ffmpeg binaries here (for bundled builds)
├── resources/             # Application icons
│   ├── icon.ico           # Windows (embedded EXE icon + window icon)
│   ├── icon.icns          # macOS (app bundle / Dock icon)
│   └── icon.png           # Linux & Tkinter window icon
└── src/                   # Top-level Python package
    ├── __init__.py
    ├── main.py            # Main launcher class (``python -m src.main``)
    ├── v_downloader/      # Tkinter GUI (__init__.py, __main__.py)
    │   ├── __init__.py
    │   └── __main__.py
    ├── downloader/        # Download logic (yt-dlp)
    │   └── __init__.py
    ├── config/            # App config and path/FFmpeg resolution
    │   └── __init__.py
    ├── constants/         # Shared constants and translation keys
    │   └── __init__.py
    ├── i18n/              # Language detection, settings, and translation
    │   └── __init__.py
    ├── locales/           # Translation dictionaries (de.py, en.py)
    │   ├── __init__.py
    │   ├── de.py
    │   └── en.py
    ├── utils/             # Filename sanitization helpers
    │   └── __init__.py
    └── errors/            # Custom application errors
        └── __init__.py
```

## Run From Source

1. Clone the repository and open it in a terminal:

   ```bash
   git clone <your-repo-url>
   cd V-Video-Downloader
   ```

2. (Optional but recommended) Create and activate a virtual environment.

   **Windows (PowerShell):**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   **Linux/macOS:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Make sure FFmpeg is available:
   - either install FFmpeg system-wide, or
   - place the FFmpeg binaries in the `ffmpeg/` folder.

5. Start the app:

   ```bash
   python -m src.main
   ```

   Running `main.py` directly also works (from the `src/` folder or from the project root):

   ```bash
   cd src && python3 main.py
   # or: python3 src/main.py
   ```

   Alternatively, start it via the `Main` class directly:

   ```python
   from src.main import Main

   Main().run()  # or Main.start()
   ```

## Build Standalone Executables

Two PyInstaller build scripts are included: `build.bat` for Windows and `build.sh` for Linux/macOS. Both create a virtual environment (if missing), install `requirements.txt`, bundle the icons from `resources/`, and build a one-file, windowed application.

### Windows (`build.bat`)

Prerequisites:

- Windows with the Python launcher (`py`) installed
- FFmpeg binaries in `ffmpeg\ffmpeg.exe` and `ffmpeg\ffprobe.exe`:
  - `build.bat` downloads them automatically if they are missing
  - you can also place them there manually

Run:

```bat
build.bat
```

Embeds `resources\icon.ico` as the EXE and window/taskbar icon. Output:

```text
dist\V-Video-Downloader.exe
```

### Linux and macOS (`build.sh`)

Prerequisites:

- Linux or macOS with `python3`
- FFmpeg (`ffmpeg` and `ffprobe`) installed system-wide and available on `PATH` (the script does not download FFmpeg binaries)

Run from the project root:

```bash
./build.sh
```

- **macOS:** embeds `resources/icon.icns` into `dist/V-Video-Downloader.app` (Finder/Dock icon)
- **Linux:** bundles `resources/icon.png`, which Tkinter sets as the window icon; it can also be referenced by a `.desktop` launcher. Linux executables cannot embed an icon into the ELF file itself.

Output:

```text
dist/V-Video-Downloader          # Linux
dist/V-Video-Downloader.app      # macOS
```

### Application Icon

All icons in `resources/` have a transparent exterior background and are bundled into every build:

| Platform | File | Usage |
| --- | --- | --- |
| Windows | `resources/icon.ico` | EXE icon (`--icon`) and window/taskbar icon (`iconbitmap`) |
| macOS | `resources/icon.icns` | `.app` bundle / Finder / Dock icon (`--icon`) |
| Linux | `resources/icon.png` | Tkinter window icon (`iconphoto`) and desktop entry |

Source: [pixabay.com/illustrations/download-cloud-data-online-1956182/](https://pixabay.com/illustrations/download-cloud-data-online-1956182/)  
Creator: [coffeebeanworks](https://pixabay.com/users/coffeebeanworks-558718/)

## Usage

1. Launch the application.
2. If needed, change the language in the **Language** / **Sprache** selector. The choice is saved for the next start.
3. Paste a video URL (`http://` or `https://`).
4. (Optional) Choose a quality level from the **Quality** / **Qualität** dropdown once the available levels have been detected ("Best quality (Automatic)" / "Beste Qualität (Automatisch)" is selected by default). If detection fails (e.g. for an age-restricted video before cookies are set), the download still works using automatic best quality; after configuring cookies, use **Retry** / **Neu prüfen** to detect the quality levels again.
5. (Optional) For age-restricted videos, select a cookie source under **Cookies** (see below).
6. (Optional) Change the download folder.
7. Click **START DOWNLOAD** / **DOWNLOAD STARTEN**.
8. Wait for the download and processing to finish.

Downloaded files are saved to the selected folder using the video title as the filename.

## Age-Restricted Videos

Platforms like YouTube require a signed-in, age-verified account to access age-restricted videos. `yt-dlp` cannot bypass this check on its own; the app therefore supports two cookie sources:

1. **Cookies file** / **Cookie-Datei**: Export your browser cookies in Netscape `cookies.txt` format (e.g. with a browser extension such as "Get cookies.txt LOCALLY") while signed in and age-verified, then choose the file in the app.
2. **Browser** / **Browser**: Select your browser (`chrome`, `firefox`, `edge`, `safari`, `brave`, `chromium`, `opera`, `vivaldi`); `yt-dlp` reads its cookies directly. Close the browser first if reading fails, or fall back to a `cookies.txt` file.

The selected mode, file path, and browser are saved in `~/.v_video_downloader/settings.json` and used both for quality detection and for the download.

> **Note:** Cookies contain session credentials. Keep your `cookies.txt` file private and do not share it. If an age-restricted video still fails, re-export fresh cookies and make sure the account is age-verified.

## Language

The app starts with the language from your system locale. If no supported locale is found, German is used. You can switch between **Deutsch** and **English** at any time in the UI; the selection is stored in:

```text
~/.v_video_downloader/settings.json
```

## Notes

- The app uses `yt-dlp`, so supported sites depend on `yt-dlp` extractor support.
- FFmpeg is required for proper merging/conversion to MP4.
- If FFmpeg is missing, the app will show an error with guidance.

## Troubleshooting

- **FFmpeg not found**
  - Ensure `ffmpeg`/`ffprobe` are in the `ffmpeg/` folder or installed on your system `PATH`.
- **Download fails for a specific URL**
  - Verify the URL is valid and supported by `yt-dlp`.
  - Try updating `yt-dlp` to the latest version.
- **Age-restricted video fails**
  - Sign in with an age-verified account and configure cookies (see [Age-Restricted Videos](#age-restricted-videos)).
- **`Requested format is not available` (YouTube)**
  - Check the log for `JS-Runtime-Prüfung` / `JS runtime check` and `challenge solver` warnings. Install Deno 2.3+ (`https://deno.com`) or upgrade Node.js to 22+, then restart the app so the new `PATH` is picked up. The app enables `ejs:github` so `yt-dlp` can fetch its challenge solver script; make sure `github.com` is reachable.
  - On Windows, Node.js installed via nvm or Scoop may not be on the `PATH` of a standalone EXE; the app also checks common install folders, but adding `node.exe` to your user `PATH` is recommended.
  - Rebuild the app so the latest `yt-dlp` is bundled, and make sure the account used for cookies is age-verified.
- **Build issues**
  - Rebuild using `build.bat` (Windows) or `./build.sh` (Linux/macOS) after cleaning previous build artifacts (`build/`, `dist/`) if needed.
  - On Linux/macOS, ensure `ffmpeg` and `ffprobe` are on `PATH` before building.

## License

No license file is currently included in this repository.
