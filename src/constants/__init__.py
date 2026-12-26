"""Shared constants for the V Video Downloader."""

from typing import Final, Literal

# Application configuration
APP_TITLE: Final[str] = "V Video Downloader"
WINDOW_SIZE: Final[str] = "600x600"
DOWNLOADS_DIR_NAME: Final[str] = "Downloads"

# Language settings
LANGUAGE_DE: Final[str] = "de"
LANGUAGE_EN: Final[str] = "en"
SUPPORTED_LANGUAGES: Final[tuple[str, str]] = (LANGUAGE_DE, LANGUAGE_EN)
DEFAULT_LANGUAGE: Final[str] = LANGUAGE_DE
LANGUAGE_LABELS: Final[dict[str, str]] = {
    LANGUAGE_DE: "Deutsch",
    LANGUAGE_EN: "English",
}
SETTINGS_DIRECTORY_NAME: Final[str] = ".v_video_downloader"
SETTINGS_FILE_NAME: Final[str] = "settings.json"
LANGUAGE_SETTING_KEY: Final[str] = "language"

# FFmpeg discovery
FFMPEG_EXECUTABLE_NAMES: Final[tuple[str, str]] = ("ffmpeg", "ffmpeg.exe")

# yt-dlp options and progress events
OUTPUT_TEMPLATE: Final[str] = "%(title)s.%(ext)s"
VIDEO_FORMAT: Final[str] = "bestvideo+bestaudio/best"
MERGE_OUTPUT_FORMAT: Final[str] = "mp4"
NO_PLAYLIST: Final[bool] = True
URL_SCHEMES: Final[tuple[str, str]] = ("http://", "https://")
QUALITY_DEBOUNCE_MS: Final[int] = 600

# Filename sanitization (cross-platform: Windows, macOS, Linux)
INVALID_FILENAME_CHARS_PATTERN: Final[str] = r'[<>:"/\\|?*\x00-\x1f]'
INVALID_FILENAME_CHARS_REPLACEMENT: Final[str] = "_"
INVALID_FILENAME_TRAILING_PATTERN: Final[str] = r"[ .]+$"
FILENAME_FALLBACK: Final[str] = "download"
PROGRESS_KEY_STATUS: Final[str] = "status"
PROGRESS_KEY_TOTAL_BYTES: Final[str] = "total_bytes"
PROGRESS_KEY_TOTAL_BYTES_ESTIMATE: Final[str] = "total_bytes_estimate"
PROGRESS_KEY_DOWNLOADED_BYTES: Final[str] = "downloaded_bytes"
PROGRESS_STATUS_DOWNLOADING: Final[str] = "downloading"
PROGRESS_STATUS_FINISHED: Final[str] = "finished"

# Fonts and colors
FONT_TITLE: Final[tuple[str, int, str]] = ("Segoe UI", 20, "bold")
FONT_SUBTITLE: Final[tuple[str, int]] = ("Segoe UI", 10)
FONT_FIELD_LABEL: Final[tuple[str, int, str]] = ("Segoe UI", 10, "bold")
FONT_ENTRY: Final[tuple[str, int]] = ("Segoe UI", 11)
FONT_PATH_LABEL: Final[tuple[str, int, str]] = ("Segoe UI", 9, "bold")
FONT_PATH_VALUE: Final[tuple[str, int]] = ("Segoe UI", 8)
FONT_DOWNLOAD_BUTTON: Final[tuple[str, int, str]] = (
    "Segoe UI",
    11,
    "bold",
)
FONT_STATUS: Final[tuple[str, int]] = ("Segoe UI", 9)
FONT_LOG: Final[tuple[str, int]] = ("Consolas", 9)
COLOR_PRIMARY: Final[str] = "#2563eb"
COLOR_PRIMARY_ACTIVE: Final[str] = "#1d4ed8"
COLOR_WHITE: Final[str] = "white"
COLOR_BLACK: Final[str] = "black"
COLOR_GRAY: Final[str] = "gray"
COLOR_LOG_INACTIVE_BG: Final[str] = "#f0f0f0"
BUTTON_RELIEF: Final[Literal["flat"]] = "flat"
BUTTON_CURSOR: Final[str] = "hand2"

# Keyboard and context-menu bindings
BIND_RIGHT_CLICK: Final[str] = "<Button-3>"
EVENT_COMBOBOX_SELECTED: Final[str] = "<<ComboboxSelected>>"
EVENT_PASTE: Final[str] = "<<Paste>>"
EVENT_CUT: Final[str] = "<<Cut>>"
EVENT_COPY: Final[str] = "<<Copy>>"

# Translation keys for UI labels, statuses, and messages
APP_HEADING: Final[str] = "app_heading"
APP_SUBTITLE: Final[str] = "app_subtitle"
LABEL_LANGUAGE: Final[str] = "label_language"
LABEL_VIDEO_URL: Final[str] = "label_video_url"
LABEL_QUALITY: Final[str] = "label_quality"
LABEL_SAVE_PATH: Final[str] = "label_save_path"
LABEL_LOG: Final[str] = "label_log"
BUTTON_CHANGE_FOLDER: Final[str] = "button_change_folder"
BUTTON_START_DOWNLOAD: Final[str] = "button_start_download"
MENU_CUT: Final[str] = "menu_cut"
MENU_COPY: Final[str] = "menu_copy"
MENU_PASTE: Final[str] = "menu_paste"
QUALITY_AUTO: Final[str] = "quality_auto"
QUALITY_HEIGHT: Final[str] = "quality_height"
STATUS_READY: Final[str] = "status_ready"
STATUS_FETCHING_QUALITIES: Final[str] = "status_fetching_qualities"
STATUS_PREPARING: Final[str] = "status_preparing"
STATUS_PROCESSING: Final[str] = "status_processing"
STATUS_DOWNLOAD_PROGRESS: Final[str] = "status_download_progress"
STATUS_DOWNLOAD_COMPLETE: Final[str] = "status_download_complete"
STATUS_DOWNLOAD_FAILED: Final[str] = "status_download_failed"
LOG_DOWNLOAD_STARTED: Final[str] = "log_download_started"
LOG_DOWNLOAD_SUCCESS: Final[str] = "log_download_success"
LOG_PREFIX_ERROR: Final[str] = "log_prefix_error"
LOG_PREFIX_FFMPEG: Final[str] = "log_prefix_ffmpeg"
LOG_FFMPEG_FOUND: Final[str] = "log_ffmpeg_found"
LOG_SAVE_PATH: Final[str] = "log_save_path"
LOG_FILENAME_SANITIZED: Final[str] = "log_filename_sanitized"
LOG_QUALITIES_FOUND: Final[str] = "log_qualities_found"
LOG_QUALITY_FETCH_FAILED: Final[str] = "log_quality_fetch_failed"
DIALOG_INVALID_FOLDER_TITLE: Final[str] = "dialog_invalid_folder_title"
DIALOG_INPUT_ERROR_TITLE: Final[str] = "dialog_input_error_title"
DIALOG_SUCCESS_TITLE: Final[str] = "dialog_success_title"
DIALOG_SUCCESS_MESSAGE: Final[str] = "dialog_success_message"
DIALOG_FFMPEG_ERROR_TITLE: Final[str] = "dialog_ffmpeg_error_title"
DIALOG_DOWNLOAD_ERROR_TITLE: Final[str] = "dialog_download_error_title"
DIALOG_UNEXPECTED_ERROR_TITLE: Final[str] = "dialog_unexpected_error_title"
ERROR_FFMPEG_NOT_FOUND: Final[str] = "error_ffmpeg_not_found"
ERROR_NO_DOWNLOAD_DIR: Final[str] = "error_no_download_dir"
ERROR_DOWNLOAD_DIR_MISSING: Final[str] = "error_download_dir_missing"
ERROR_DOWNLOAD_DIR_NOT_DIRECTORY: Final[str] = (
    "error_download_dir_not_directory"
)
ERROR_DOWNLOAD_DIR_NOT_WRITABLE: Final[str] = (
    "error_download_dir_not_writable"
)
ERROR_URL_MISSING: Final[str] = "error_url_missing"
ERROR_URL_SCHEME: Final[str] = "error_url_scheme"
ERROR_QUALITY_FETCH_FAILED: Final[str] = "error_quality_fetch_failed"
ERROR_DOWNLOAD_FAILED: Final[str] = "error_download_failed"
ERROR_DOWNLOAD_FILESYSTEM: Final[str] = "error_download_filesystem"
ERROR_DOWNLOAD_UNEXPECTED: Final[str] = "error_download_unexpected"
ERROR_SAVE_SETTINGS: Final[str] = "error_save_settings"
