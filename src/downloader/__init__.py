"""Download service layer for yt-dlp."""

from __future__ import annotations

import os
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import certifi
import yt_dlp
from yt_dlp.utils import DownloadError as YtDlpDownloadError

from src import constants, i18n
from src.config import resolve_ffmpeg_location, validate_download_dir
from src.errors import (
    DownloadError,
    InvalidURLError,
    QualityExtractionError,
)
from src.utils import FilenameUtils


ProgressCallback = Callable[[dict[str, Any]], None]
LogCallback = Callable[[str], None]


@dataclass(frozen=True)
class QualityOption:
    """A selectable video quality and its yt-dlp format selector.

    Attributes:
        height (int | None): Vertical resolution in pixels, or None for
            the automatic best-quality choice.
        format_selector (str): Format expression passed to yt-dlp.

    """

    height: int | None
    format_selector: str


def quality_option_label(option: QualityOption) -> str:
    """Return the translated display label for a quality option.

    Args:
        option (QualityOption): Quality option to label.

    Returns:
        str: Localized label such as ``1080p`` or the automatic option.

    """
    if option.height is None:
        return i18n.translate(constants.QUALITY_AUTO)
    return i18n.translate(constants.QUALITY_HEIGHT, height=option.height)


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

    @staticmethod
    def fetch_quality_options(url: str) -> list[QualityOption]:
        """Extract available quality levels for a URL without downloading.

        Args:
            url (str): URL of the video to inspect.

        Returns:
            list[QualityOption]: Automatic best quality first, followed by
            one option per distinct video height, ordered from highest to
            lowest resolution.

        Raises:
            InvalidURLError: If ``url`` is missing or uses another scheme.
            QualityExtractionError: If yt-dlp cannot read the video info.

        """
        valid_url = VideoDownloaderService.validate_url(url)
        options: Any = {
            "quiet": True,
            "no_warnings": True,
            "noplaylist": constants.NO_PLAYLIST,
            "skip_download": True,
            "ca_certs": certifi.where(),
        }
        try:
            with yt_dlp.YoutubeDL(options) as ydl:
                info = ydl.extract_info(valid_url, download=False)
        except YtDlpDownloadError as exc:
            raise QualityExtractionError(
                i18n.translate(
                    constants.ERROR_QUALITY_FETCH_FAILED, error=exc
                )
            ) from exc
        except Exception as exc:  # noqa: BLE001 - unexpected errors -> UI
            raise QualityExtractionError(
                i18n.translate(
                    constants.ERROR_QUALITY_FETCH_FAILED, error=exc
                )
            ) from exc

        if isinstance(info, dict) and "entries" in info:
            info = next(
                (
                    entry
                    for entry in info["entries"]
                    if isinstance(entry, dict)
                ),
                None,
            )
        if not isinstance(info, dict):
            raise QualityExtractionError(
                i18n.translate(
                    constants.ERROR_QUALITY_FETCH_FAILED,
                    error=i18n.translate(constants.ERROR_URL_MISSING),
                )
            )

        heights: set[int] = set()
        for fmt in info.get("formats") or []:
            if not isinstance(fmt, dict) or fmt.get("vcodec") == "none":
                continue
            try:
                height = int(fmt.get("height"))
            except (TypeError, ValueError):
                continue
            if height > 0:
                heights.add(height)

        results = [
            QualityOption(height=None, format_selector=constants.VIDEO_FORMAT)
        ]
        for height in sorted(heights, reverse=True):
            selector = (
                f"bestvideo[height={height}]+bestaudio/"
                f"best[height={height}]"
            )
            results.append(
                QualityOption(height=height, format_selector=selector)
            )
        return results

    def build_options(
        self, format_selector: str | None = None
    ) -> dict[str, Any]:
        """Build the option dictionary passed to yt-dlp.

        Args:
            format_selector (str | None): Selected yt-dlp format expression.
                The configured default is used when omitted.

        Returns:
            dict[str, Any]: Options for the output template, format
            selection, FFmpeg location, progress hooks, and certificates.

        """
        return {
            "outtmpl": os.path.join(self.save_path, constants.OUTPUT_TEMPLATE),
            "format": format_selector or constants.VIDEO_FORMAT,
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

    def download(
        self, url: str, format_selector: str | None = None
    ) -> None:
        """Download a single video to the configured directory.

        Args:
            url (str): URL of the video to download.
            format_selector (str | None): Selected yt-dlp format expression.
                The configured default is used when omitted.

        Raises:
            InvalidURLError: If ``url`` is invalid.
            DownloadError: If yt-dlp, the filesystem, or an unexpected
                error aborts the download.

        """
        valid_url = self.validate_url(url)
        # yt-dlp's type stubs model options as a strict TypedDict.
        options: Any = self.build_options(format_selector)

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
