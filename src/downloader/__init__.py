"""Download service layer for yt-dlp."""

from __future__ import annotations

import os
from collections.abc import Callable
from typing import Any

import certifi
import yt_dlp
from yt_dlp.utils import DownloadError as YtDlpDownloadError

if __package__:
    from . import constants, i18n
    from .config import resolve_ffmpeg_location, validate_download_dir
    from .errors import DownloadError, InvalidURLError
    from .utils import FilenameUtils
else:
    import constants
    import i18n
    from config import resolve_ffmpeg_location, validate_download_dir
    from errors import DownloadError, InvalidURLError
    from utils import FilenameUtils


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
            raise InvalidURLError(i18n.translate(constants.ERROR_URL_MISSING))
        normalized = url.strip()
        if not normalized.startswith(constants.URL_SCHEMES):
            raise InvalidURLError(i18n.translate(constants.ERROR_URL_SCHEME))
        return normalized

    def build_options(self) -> dict[str, Any]:
        """Build the option dictionary passed to yt-dlp.

        Returns:
            dict[str, Any]: Options for the output template, format
            selection, FFmpeg location, progress hooks, and certificates.

        """
        return {
            "outtmpl": os.path.join(self.save_path, constants.OUTPUT_TEMPLATE),
            "format": constants.VIDEO_FORMAT,
            "merge_output_format": constants.MERGE_OUTPUT_FORMAT,
            "ca_certs": certifi.where(),
            "ffmpeg_location": self.ffmpeg_location,
            "progress_hooks": [self._progress_hook],
            "post_hooks": [self._sanitize_downloaded_file],
            "noplaylist": constants.NO_PLAYLIST,
        }

    def _sanitize_downloaded_file(self, filename: str) -> None:
        """Rename a downloaded file to a cross-platform-safe name.

        Args:
            filename (str): Path reported by yt-dlp after download.

        """
        if not filename:
            return
        safe_path = FilenameUtils.sanitize_path(filename)
        if safe_path == filename:
            return
        directory = os.path.dirname(safe_path) or "."
        base = os.path.basename(safe_path)
        stem, ext = os.path.splitext(base)
        candidate = safe_path
        counter = 1
        while os.path.exists(candidate) and os.path.abspath(candidate) != os.path.abspath(filename):
            candidate = os.path.join(directory, f"{stem}_{counter}{ext}")
            counter += 1
        try:
            os.replace(filename, candidate)
            self._log(
                i18n.translate(
                    constants.LOG_FILENAME_SANITIZED,
                    original=os.path.basename(filename),
                    sanitized=os.path.basename(candidate),
                )
            )
        except OSError:
            # If rename fails, keep the original file rather than failing download.
            return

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
            i18n.translate(
                constants.LOG_FFMPEG_FOUND, location=self.ffmpeg_location
            )
        )
        self._log(i18n.translate(constants.LOG_SAVE_PATH, path=self.save_path))

        try:
            with yt_dlp.YoutubeDL(options) as ydl:
                ydl.download([valid_url])
        except YtDlpDownloadError as exc:
            raise DownloadError(
                i18n.translate(constants.ERROR_DOWNLOAD_FAILED, error=exc)
            ) from exc
        except OSError as exc:
            raise DownloadError(
                i18n.translate(constants.ERROR_DOWNLOAD_FILESYSTEM, error=exc)
            ) from exc
        except Exception as exc:  # noqa: BLE001 - unexpected errors -> UI
            raise DownloadError(
                i18n.translate(constants.ERROR_DOWNLOAD_UNEXPECTED, error=exc)
            ) from exc
