"""Configuration and path resolution for the V Video Downloader."""

from __future__ import annotations

import os
import shutil
import sys
from dataclasses import dataclass
from typing import Optional

try:
    from .errors import DownloadDirectoryError, FFmpegNotFoundError
except ImportError:  # Allows running as a script from src/
    from errors import DownloadDirectoryError, FFmpegNotFoundError


@dataclass(frozen=True)
class AppConfig:
    """Immutable application configuration."""

    app_title: str = "V Video Downloader"
    window_size: str = "600x420"
    default_download_dir: str = os.path.join(os.path.expanduser("~"), "Downloads")


def _is_executable_file(path: str) -> bool:
    if not os.path.isfile(path):
        return False
    if os.name == "nt":
        return True
    return os.access(path, os.X_OK)


def get_project_root() -> str:
    """Return the project root (or bundle root when frozen)."""
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(sys.executable)))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def resolve_ffmpeg_location() -> str:
    """
    Resolve a usable FFmpeg location.

    Returns a directory containing ffmpeg/ffprobe executables or an executable path.
    Raises FFmpegNotFoundError if nothing usable is found.
    """
    root = get_project_root()
    candidates = [
        os.path.join(root, "ffmpeg"),
        os.path.join(root, "ffmpeg", "bin"),
        root,
    ]

    exe_names = ("ffmpeg.exe", "ffmpeg") if os.name == "nt" else ("ffmpeg", "ffmpeg.exe")

    for base in candidates:
        for name in exe_names:
            path = os.path.join(base, name)
            if _is_executable_file(path):
                # yt-dlp accepts either the executable or its containing directory.
                return base

    which_path = shutil.which("ffmpeg")
    if which_path and _is_executable_file(which_path):
        return os.path.dirname(which_path)

    searched = ", ".join(candidates)
    raise FFmpegNotFoundError(
        "FFmpeg wurde nicht gefunden. "
        f"Durchsuchte Orte: {searched}. "
        "Lege ffmpeg/ffprobe in den 'ffmpeg'-Ordner oder installiere FFmpeg systemweit."
    )


def validate_download_dir(path: Optional[str]) -> str:
    """Validate that the download directory exists and is writable."""
    if not path or not path.strip():
        raise DownloadDirectoryError("Es wurde kein Speicherort angegeben.")

    normalized = os.path.abspath(os.path.expanduser(path.strip()))
    if not os.path.exists(normalized):
        raise DownloadDirectoryError(f"Der Speicherort existiert nicht: {normalized}")
    if not os.path.isdir(normalized):
        raise DownloadDirectoryError(f"Der Speicherort ist kein Ordner: {normalized}")
    if not os.access(normalized, os.W_OK):
        raise DownloadDirectoryError(
            f"Keine Schreibrechte für den Speicherort: {normalized}"
        )
    return normalized
