# V Video Downloader

A simple desktop video downloader built with Python, Tkinter, and `yt-dlp`.  
The app provides a small GUI where you can paste a video URL, choose a download folder, and save the video as an MP4 file.

## Features

- Simple Tkinter-based desktop interface
- Download videos from supported URLs via `yt-dlp`
- Choose a custom download directory (defaults to your `Downloads` folder)
- Progress display and status/log output
- FFmpeg integration for merging audio/video into MP4
- Windows build script for creating a standalone `.exe` with PyInstaller

## Requirements

### For running from source

- Python 3.10+ (recommended)
- `pip`
- FFmpeg (`ffmpeg` and `ffprobe`) available either:
  - in a local `ffmpeg/` directory, or
  - installed system-wide and available on `PATH`

Python dependencies are listed in `requirements.txt`:

- `yt-dlp`
- `certifi`
- `pyinstaller` (only needed for building the Windows executable)

## Project Structure

```text
.
├── build.bat              # Windows build script (PyInstaller)
├── requirements.txt       # Python dependencies
├── ffmpeg/                # Place ffmpeg binaries here (for bundled builds)
└── src/
    ├── v_downloader.py    # Tkinter GUI entry point
    ├── downloader.py      # Download logic (yt-dlp)
    ├── config.py          # App config and path/FFmpeg resolution
    ├── constants.py       # Shared constants and UI texts
    └── errors.py          # Custom application errors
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
   python src/v_downloader.py
   ```

## Build a Windows Executable

This project includes a Windows build script (`build.bat`) that creates a standalone executable using PyInstaller.

### Prerequisites

- Windows
- Python launcher (`py`) installed
- FFmpeg binaries placed in:
  - `ffmpeg\ffmpeg.exe`
  - `ffmpeg\ffprobe.exe`

### Build

Run:

```bat
build.bat
```

The script will:

- create a virtual environment (if missing)
- install required packages
- build a one-file, windowed executable with PyInstaller

Output:

```text
dist\V-Video-Downloader.exe
```

## Usage

1. Launch the application.
2. Paste a video URL (`http://` or `https://`).
3. (Optional) Change the download folder.
4. Click **Download starten**.
5. Wait for the download and processing to finish.

Downloaded files are saved to the selected folder using the video title as the filename.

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
- **Windows build issues**
  - Rebuild using the included `build.bat` after cleaning previous build artifacts (`build/`, `dist/`) if needed.

## License

No license file is currently included in this repository.
