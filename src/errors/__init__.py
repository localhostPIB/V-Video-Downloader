"""Custom exceptions for the V Video Downloader application."""


class VDownloaderError(Exception):
    """Base exception for application-specific errors."""


class InvalidURLError(VDownloaderError):
    """Raised when a provided video URL is missing or invalid."""


class DownloadDirectoryError(VDownloaderError):
    """Raised when the target download directory is invalid or unavailable."""


class FFmpegNotFoundError(VDownloaderError):
    """Raised when no usable FFmpeg executable can be found."""


class QualityExtractionError(VDownloaderError):
    """Raised when available video qualities cannot be retrieved."""


class DownloadError(VDownloaderError):
    """Raised when a video download or post-processing step fails."""
