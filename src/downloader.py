"""Download service layer for yt-dlp."""

from __future__ import annotations

import os
from typing import Any, Callable, Dict, Optional

import certifi
import yt_dlp

try:
    from .config import resolve_ffmpeg_location, validate_download_dir
    from .errors import DownloadError, InvalidURLError
except ImportError:  # Allows running as a script from src/
    from config import resolve_ffmpeg_location, validate_download_dir
    from errors import DownloadError, InvalidURLError


ProgressCallback = Callable[[Dict[str, Any]], None]
LogCallback = Callable[[str], None]


class VideoDownloaderService:
    """Encapsulates video download logic and dependency validation."""

    def __init__(
        self,
        save_path: str,
        *,
        progress_callback: Optional[ProgressCallback] = None,
        log_callback: Optional[LogCallback] = None,
    ) -> None:
        self.save_path = validate_download_dir(save_path)
        self.ffmpeg_location = resolve_ffmpeg_location()
        self.progress_callback = progress_callback
        self.log_callback = log_callback

    def _log(self, message: str) -> None:
        if self.log_callback:
            self.log_callback(message)

    def _progress_hook(self, data: Dict[str, Any]) -> None:
        if self.progress_callback:
            self.progress_callback(data)

    @staticmethod
    def validate_url(url: str) -> str:
        if not url or not url.strip():
            raise InvalidURLError("Bitte eine Video-URL eingeben.")
        normalized = url.strip()
        if not (normalized.startswith("http://") or normalized.startswith("https://")):
            raise InvalidURLError("Die URL muss mit http:// oder https:// beginnen.")
        return normalized

    def build_options(self) -> Dict[str, Any]:
        return {
            "outtmpl": os.path.join(self.save_path, "%(title)s.%(ext)s"),
            "format": "bestvideo+bestaudio/best",
            "merge_output_format": "mp4",
            "ca_certs": certifi.where(),
            "ffmpeg_location": self.ffmpeg_location,
            "progress_hooks": [self._progress_hook],
            "noplaylist": True,
        }

    def download(self, url: str) -> None:
        """Download a single video from the given URL."""
        valid_url = self.validate_url(url)
        options = self.build_options()

        self._log(f"FFmpeg gefunden: {self.ffmpeg_location}")
        self._log(f"Speicherort: {self.save_path}")

        try:
            with yt_dlp.YoutubeDL(options) as ydl:
                ydl.download([valid_url])
        except yt_dlp.utils.DownloadError as exc:
            raise DownloadError(f"Download fehlgeschlagen: {exc}") from exc
        except OSError as exc:
            raise DownloadError(f"Dateisystemfehler beim Download: {exc}") from exc
        except Exception as exc:  # noqa: BLE001 - surface unexpected errors in UI
            raise DownloadError(f"Unerwarteter Fehler beim Download: {exc}") from exc
