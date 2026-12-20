"""Configuration and path resolution for the V Video Downloader."""

from __future__ import annotations

import os
import shutil
import sys
from dataclasses import dataclass

if __package__:
    from . import i18n
    from .constants import (
        APP_TITLE,
        DOWNLOADS_DIR_NAME,
        ERROR_DOWNLOAD_DIR_MISSING,
        ERROR_DOWNLOAD_DIR_NOT_DIRECTORY,
        ERROR_DOWNLOAD_DIR_NOT_WRITABLE,
        ERROR_FFMPEG_NOT_FOUND,
        ERROR_NO_DOWNLOAD_DIR,
        FFMPEG_EXECUTABLE_NAMES,
        WINDOW_SIZE,
    )
    from .errors import DownloadDirectoryError, FFmpegNotFoundError
else:
    import i18n
    from constants import (
        APP_TITLE,
        DOWNLOADS_DIR_NAME,
        ERROR_DOWNLOAD_DIR_MISSING,
        ERROR_DOWNLOAD_DIR_NOT_DIRECTORY,
        ERROR_DOWNLOAD_DIR_NOT_WRITABLE,
        ERROR_FFMPEG_NOT_FOUND,
        ERROR_NO_DOWNLOAD_DIR,
        FFMPEG_EXECUTABLE_NAMES,
        WINDOW_SIZE,
    )
    from errors import DownloadDirectoryError, FFmpegNotFoundError


@dataclass(frozen=True)
class AppConfig:
    """Immutable configuration values for the application window.

    Attributes:
        app_title (str): Title displayed in the window title bar.
        window_size (str): Tkinter geometry string for the initial size.
        default_download_dir (str): Directory offered before the user
            selects a different download location.

    """

    app_title: str = APP_TITLE
    window_size: str = WINDOW_SIZE
    default_download_dir: str = os.path.join(
        os.path.expanduser("~"), DOWNLOADS_DIR_NAME
    )


def _is_executable_file(path: str) -> bool:
    """Check whether a path points to a file that can be executed.

    Args:
        path (str): Candidate path to inspect.

    Returns:
        bool: True if the path is a file with execute permission,
        False otherwise. On Windows any existing file qualifies because
        ``os.access`` ignores ``X_OK`` there.

    """
    # On Windows, os.access() ignores X_OK and accepts any accessible file.
    return os.path.isfile(path) and os.access(path, os.X_OK)


def get_project_root() -> str:
    """Return the root directory of the project or bundled application.

    Returns:
        str: Absolute path to the project root when running from source,
        or to the PyInstaller extraction directory when frozen.

    """
    if getattr(sys, "frozen", False):
        return getattr(
            sys,
            "_MEIPASS",
            os.path.dirname(os.path.abspath(sys.executable)),
        )
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def resolve_ffmpeg_location() -> str:
    """Find a directory that yt-dlp can use to locate FFmpeg.

    Local FFmpeg directories are checked first, followed by the executable
    on ``PATH``.

    Returns:
        str: Directory containing the FFmpeg and FFprobe executables.

    Raises:
        FFmpegNotFoundError: If no usable FFmpeg installation was found.

    """
    root = get_project_root()
    candidates = [
        os.path.join(root, "ffmpeg"),
        os.path.join(root, "ffmpeg", "bin"),
        root,
    ]

    exe_names = FFMPEG_EXECUTABLE_NAMES

    for base in candidates:
        for name in exe_names:
            path = os.path.join(base, name)
            if _is_executable_file(path):
                # yt-dlp accepts the executable or its containing directory.
                return base

    which_path = shutil.which("ffmpeg")
    if which_path and _is_executable_file(which_path):
        return os.path.dirname(which_path)

    searched = ", ".join(candidates)
    raise FFmpegNotFoundError(
        i18n.translate(ERROR_FFMPEG_NOT_FOUND, searched=searched)
    )


def validate_download_dir(path: str | None) -> str:
    """Validate and normalize a user-supplied download directory.

    Args:
        path (str | None): Directory to validate. Blank values are
            treated as missing.

    Returns:
        str: Absolute, normalized path to the writable directory.

    Raises:
        DownloadDirectoryError: If the path is empty, does not exist,
            is not a directory, or is not writable.

    """
    if not path or not path.strip():
        raise DownloadDirectoryError(i18n.translate(ERROR_NO_DOWNLOAD_DIR))

    normalized = os.path.abspath(os.path.expanduser(path.strip()))
    if not os.path.exists(normalized):
        raise DownloadDirectoryError(
            i18n.translate(ERROR_DOWNLOAD_DIR_MISSING, path=normalized)
        )
    if not os.path.isdir(normalized):
        raise DownloadDirectoryError(
            i18n.translate(ERROR_DOWNLOAD_DIR_NOT_DIRECTORY, path=normalized)
        )
    if not os.access(normalized, os.W_OK):
        raise DownloadDirectoryError(
            i18n.translate(ERROR_DOWNLOAD_DIR_NOT_WRITABLE, path=normalized)
        )
    return normalized
