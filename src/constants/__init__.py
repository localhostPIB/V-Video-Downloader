"""Shared constants for the V Video Downloader."""

from typing import Final, Literal

# Application configuration
APP_TITLE: Final[str] = "V Video Downloader"
WINDOW_SIZE: Final[str] = "600x680"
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

# Cookie-based authentication (required for age-restricted videos)
COOKIE_MODE_NONE: Final[str] = "none"
COOKIE_MODE_FILE: Final[str] = "file"
COOKIE_MODE_BROWSER: Final[str] = "browser"
COOKIE_MODES: Final[tuple[str, str, str]] = (
    COOKIE_MODE_NONE,
    COOKIE_MODE_FILE,
    COOKIE_MODE_BROWSER,
)
SUPPORTED_COOKIE_BROWSERS: Final[tuple[str, ...]] = (
    "chrome",
    "firefox",
    "edge",
    "safari",
    "brave",
    "chromium",
    "opera",
    "vivaldi",
)
DEFAULT_COOKIE_BROWSER: Final[str] = "chrome"
COOKIE_MODE_SETTING_KEY: Final[str] = "cookie_mode"
COOKIE_FILE_SETTING_KEY: Final[str] = "cookie_file"
COOKIE_BROWSER_SETTING_KEY: Final[str] = "cookie_browser"
COOKIE_FILE_DIALOG_TYPES: Final[tuple[tuple[str, str], ...]] = (
    ("Cookies (*.txt)", "*.txt"),
    ("All files", "*"),
)
AGE_RESTRICTION_MARKERS: Final[tuple[str, ...]] = (
    "confirm your age",
    "age-restricted",
    "age restricted",
    "inappropriate",
    "age_verification_required",
    "age_check_required",
)

# JavaScript runtimes used by yt-dlp for YouTube player challenges
JS_RUNTIME_EXECUTABLES: Final[dict[str, str]] = {
    "deno": "deno",
    "node": "node",
    "bun": "bun",
    "quickjs": "qjs",
}
# Allow yt-dlp to fetch its challenge solver script when needed for YouTube
REMOTE_COMPONENTS: Final[tuple[str, ...]] = ("ejs:github",)
FORMAT_UNAVAILABLE_MARKERS: Final[tuple[str, ...]] = (
    "requested format is not available",
    "only images are available",
)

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
INVALID_FILENAME_CHARS_PATTERN: Final[str] = r'[<>:/\\|?*\x00-\x1f]'
INVALID_FILENAME_CHARS_REPLACEMENT: Final[str] = "_"
INVALID_FILENAME_TRAILING_PATTERN: Final[str] = r"[ .]+$"
# Quotation marks are replaced with a single space in file names.
# Includes fullwidth quotes (＂＇) produced by yt-dlp's Windows sanitization.
QUOTE_CHARS_PATTERN: Final[str] = r'["\'“”‘’„«»‚‛‟‹›＂＇]'
QUOTE_CHARS_REPLACEMENT: Final[str] = " "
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
LABEL_COOKIES: Final[str] = "label_cookies"
LABEL_SAVE_PATH: Final[str] = "label_save_path"
LABEL_LOG: Final[str] = "label_log"
BUTTON_CHANGE_FOLDER: Final[str] = "button_change_folder"
BUTTON_SELECT_COOKIES: Final[str] = "button_select_cookies"
BUTTON_RETRY_QUALITIES: Final[str] = "button_retry_qualities"
BUTTON_START_DOWNLOAD: Final[str] = "button_start_download"
COOKIES_MODE_NONE: Final[str] = "cookies_mode_none"
COOKIES_MODE_FILE: Final[str] = "cookies_mode_file"
COOKIES_MODE_BROWSER: Final[str] = "cookies_mode_browser"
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
LOG_PREFIX_WARNING: Final[str] = "log_prefix_warning"
LOG_PREFIX_FFMPEG: Final[str] = "log_prefix_ffmpeg"
LOG_FFMPEG_FOUND: Final[str] = "log_ffmpeg_found"
LOG_YTDLP_VERSION: Final[str] = "log_ytdlp_version"
LOG_JS_RUNTIME_FOUND: Final[str] = "log_js_runtime_found"
LOG_JS_RUNTIME_MISSING: Final[str] = "log_js_runtime_missing"
LOG_JS_RUNTIME_DETAILS: Final[str] = "log_js_runtime_details"
JS_RUNTIME_ISSUE_MISSING: Final[str] = "js_runtime_issue_missing"
JS_RUNTIME_ISSUE_UNUSABLE: Final[str] = "js_runtime_issue_unusable"
JS_RUNTIME_ISSUE_OLD: Final[str] = "js_runtime_issue_old"
LOG_SAVE_PATH: Final[str] = "log_save_path"
LOG_COOKIES_ACTIVE: Final[str] = "log_cookies_active"
LOG_FILENAME_SANITIZED: Final[str] = "log_filename_sanitized"
LOG_QUALITIES_FOUND: Final[str] = "log_qualities_found"
LOG_QUALITY_FETCH_FAILED: Final[str] = "log_quality_fetch_failed"
LOG_QUALITY_FALLBACK: Final[str] = "log_quality_fallback"
DIALOG_INVALID_FOLDER_TITLE: Final[str] = "dialog_invalid_folder_title"
DIALOG_INPUT_ERROR_TITLE: Final[str] = "dialog_input_error_title"
DIALOG_COOKIES_ERROR_TITLE: Final[str] = "dialog_cookies_error_title"
DIALOG_AGE_RESTRICTED_TITLE: Final[str] = "dialog_age_restricted_title"
DIALOG_FORMAT_ERROR_TITLE: Final[str] = "dialog_format_error_title"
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
ERROR_AGE_RESTRICTED: Final[str] = "error_age_restricted"
ERROR_AGE_RESTRICTED_WITH_COOKIES: Final[str] = (
    "error_age_restricted_with_cookies"
)
ERROR_FORMAT_UNAVAILABLE: Final[str] = "error_format_unavailable"
ERROR_COOKIE_FILE_MISSING: Final[str] = "error_cookie_file_missing"
ERROR_COOKIE_FILE_UNREADABLE: Final[str] = "error_cookie_file_unreadable"
ERROR_COOKIE_FILE_LOAD_FAILED: Final[str] = "error_cookie_file_load_failed"
ERROR_COOKIE_BROWSER_UNSUPPORTED: Final[str] = (
    "error_cookie_browser_unsupported"
)
ERROR_COOKIE_BROWSER_LOAD_FAILED: Final[str] = (
    "error_cookie_browser_load_failed"
)
ERROR_DOWNLOAD_FAILED: Final[str] = "error_download_failed"
ERROR_DOWNLOAD_FILESYSTEM: Final[str] = "error_download_filesystem"
ERROR_DOWNLOAD_UNEXPECTED: Final[str] = "error_download_unexpected"
ERROR_SAVE_SETTINGS: Final[str] = "error_save_settings"
