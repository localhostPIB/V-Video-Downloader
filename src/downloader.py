"""Download service layer for yt-dlp."""

from __future__ import annotations

import os
from collections.abc import Callable
from typing import Any

import certifi
import yt_dlp
from yt_dlp.utils import DownloadError as YtDlpDownloadError

if __package__:
    from . import i18n
    from .config import resolve_ffmpeg_location, validate_download_dir
    from .constants import (
        ERROR_DOWNLOAD_FAILED,
        ERROR_DOWNLOAD_FILESYSTEM,
        ERROR_DOWNLOAD_UNEXPECTED,
        ERROR_URL_MISSING,
        ERROR_URL_SCHEME,
        LOG_FFMPEG_FOUND,
        LOG_SAVE_PATH,
        MERGE_OUTPUT_FORMAT,
        NO_PLAYLIST,
        OUTPUT_TEMPLATE,
        URL_SCHEMES,
        VIDEO_FORMAT,
    )
    from .errors import DownloadError, InvalidURLError
else:
    import i18n
    from config import resolve_ffmpeg_location, validate_download_dir
    from constants import (
        ERROR_DOWNLOAD_FAILED,
        ERROR_DOWNLOAD_FILESYSTEM,
        ERROR_DOWNLOAD_UNEXPECTED,
        ERROR_URL_MISSING,
        ERROR_URL_SCHEME,
        LOG_FFMPEG_FOUND,
        LOG_SAVE_PATH,
        MERGE_OUTPUT_FORMAT,
        NO_PLAYLIST,
        OUTPUT_TEMPLATE,
        URL_SCHEMES,
        VIDEO_FORMAT,
    )
    from errors import DownloadError, InvalidURLError


ProgressCallback = Callable[[dict[str, Any]], None]
LogCallback = Callable[[str], None]


class VideoDownloaderService:
    """Encapsulate yt-dlp configuration and download execution.

    Attributes:
        save_path (str): Validated directory for downloaded files.
        ffmpeg_location (str): Directory containing the FFmpeg binaries.
        progress_callback (ProgressCallback | None): Receives yt-dlp
            progress events when provided.
        log_callback (LogCallback | None): Receives log messages when
            provided.

    """

    def __init__(
        self,
        save_path: str,
        *,
        progress_callback: ProgressCallback | None = None,
        log_callback: LogCallback | None = None,
    ) -> None:
        """Initialize the service with a validated output directory.

        Args:
            save_path (str): Directory where downloads will be saved.
            progress_callback (ProgressCallback | None): Receives yt-dlp
                progress dictionaries. Optional.
            log_callback (LogCallback | None): Receives human-readable
                log messages. Optional.

        Raises:
            DownloadDirectoryError: If ``save_path`` is invalid.
            FFmpegNotFoundError: If no usable FFmpeg installation exists.

        """
        self.save_path = validate_download_dir(save_path)
        self.ffmpeg_location = resolve_ffmpeg_location()
        self.progress_callback = progress_callback
        self.log_callback = log_callback

    def _log(self, message: str) -> None:
        """Forward a message to the configured log callback.

        Args:
            message (str): Text to log.

        """
        if self.log_callback is not None:
            self.log_callback(message)

    def _progress_hook(self, data: dict[str, Any]) -> None:
        """Forward a yt-dlp progress event to the UI callback.

        Args:
            data (dict[str, Any]): Progress payload emitted by yt-dlp.

        """
        if self.progress_callback is not None:
            self.progress_callback(data)

    @staticmethod
    def validate_url(url: str) -> str:
        """Validate and normalize a video URL.

        Args:
            url (str): Raw URL entered by the user.

        Returns:
            str: The trimmed URL with an ``http://`` or ``https://``
            scheme.

        Raises:
            InvalidURLError: If the URL is empty or uses another scheme.

        """
        if not url or not url.strip():
            raise InvalidURLError(i18n.translate(ERROR_URL_MISSING))
        normalized = url.strip()
        if not normalized.startswith(URL_SCHEMES):
            raise InvalidURLError(i18n.translate(ERROR_URL_SCHEME))
        return normalized

    def build_options(self) -> dict[str, Any]:
        """Build the option dictionary passed to yt-dlp.

        Returns:
            dict[str, Any]: Options for the output template, format
            selection, FFmpeg location, progress hooks, and certificates.

        """
        return {
            "outtmpl": os.path.join(self.save_path, OUTPUT_TEMPLATE),
            "format": VIDEO_FORMAT,
            "merge_output_format": MERGE_OUTPUT_FORMAT,
            "ca_certs": certifi.where(),
            "ffmpeg_location": self.ffmpeg_location,
            "progress_hooks": [self._progress_hook],
            "noplaylist": NO_PLAYLIST,
        }

    def download(self, url: str) -> None:
        """Download a single video to the configured directory.

        Args:
            url (str): URL of the video to download.

        Raises:
            InvalidURLError: If ``url`` is invalid.
            DownloadError: If yt-dlp, the filesystem, or an unexpected
                error aborts the download.

        """
        valid_url = self.validate_url(url)
        # yt-dlp's type stubs model options as a strict TypedDict.
        options: Any = self.build_options()

        self._log(
            i18n.translate(LOG_FFMPEG_FOUND, location=self.ffmpeg_location)
        )
        self._log(i18n.translate(LOG_SAVE_PATH, path=self.save_path))

        try:
            with yt_dlp.YoutubeDL(options) as ydl:
                ydl.download([valid_url])
        except YtDlpDownloadError as exc:
            raise DownloadError(
                i18n.translate(ERROR_DOWNLOAD_FAILED, error=exc)
            ) from exc
        except OSError as exc:
            raise DownloadError(
                i18n.translate(ERROR_DOWNLOAD_FILESYSTEM, error=exc)
            ) from exc
        except Exception as exc:  # noqa: BLE001 - unexpected errors -> UI
            raise DownloadError(
                i18n.translate(ERROR_DOWNLOAD_UNEXPECTED, error=exc)
            ) from exc
