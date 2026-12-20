"""Shared constants for the V Video Downloader."""

# Application configuration
APP_TITLE = "V Video Downloader"
WINDOW_SIZE = "600x450"
DOWNLOADS_DIR_NAME = "Downloads"

# Language settings
LANGUAGE_DE = "de"
LANGUAGE_EN = "en"
SUPPORTED_LANGUAGES = (LANGUAGE_DE, LANGUAGE_EN)
DEFAULT_LANGUAGE = LANGUAGE_DE
LANGUAGE_LABELS = {LANGUAGE_DE: "Deutsch", LANGUAGE_EN: "English"}
SETTINGS_DIRECTORY_NAME = ".v_video_downloader"
SETTINGS_FILE_NAME = "settings.json"
LANGUAGE_SETTING_KEY = "language"

# FFmpeg discovery
FFMPEG_EXECUTABLE_NAMES = ("ffmpeg", "ffmpeg.exe")

# yt-dlp options and progress events
OUTPUT_TEMPLATE = "%(title)s.%(ext)s"
VIDEO_FORMAT = "bestvideo+bestaudio/best"
MERGE_OUTPUT_FORMAT = "mp4"
NO_PLAYLIST = True
URL_SCHEMES = ("http://", "https://")
PROGRESS_KEY_STATUS = "status"
PROGRESS_KEY_TOTAL_BYTES = "total_bytes"
PROGRESS_KEY_TOTAL_BYTES_ESTIMATE = "total_bytes_estimate"
PROGRESS_KEY_DOWNLOADED_BYTES = "downloaded_bytes"
PROGRESS_STATUS_DOWNLOADING = "downloading"
PROGRESS_STATUS_FINISHED = "finished"

# Fonts and colors
FONT_TITLE = ("Segoe UI", 20, "bold")
FONT_SUBTITLE = ("Segoe UI", 10)
FONT_FIELD_LABEL = ("Segoe UI", 10, "bold")
FONT_ENTRY = ("Segoe UI", 11)
FONT_PATH_LABEL = ("Segoe UI", 9, "bold")
FONT_PATH_VALUE = ("Segoe UI", 8)
FONT_DOWNLOAD_BUTTON = ("Segoe UI", 11, "bold")
FONT_STATUS = ("Segoe UI", 9)
FONT_LOG = ("Consolas", 9)
COLOR_PRIMARY = "#2563eb"
COLOR_PRIMARY_ACTIVE = "#1d4ed8"
COLOR_WHITE = "white"
COLOR_GRAY = "gray"
BUTTON_RELIEF = "flat"
BUTTON_CURSOR = "hand2"

# Keyboard and context-menu bindings
BIND_CONTROL_V = "<Control-v>"
BIND_RIGHT_CLICK = "<Button-3>"
EVENT_COMBOBOX_SELECTED = "<<ComboboxSelected>>"
EVENT_PASTE = "<<Paste>>"
EVENT_CUT = "<<Cut>>"
EVENT_COPY = "<<Copy>>"

# Translation keys for UI labels, statuses, and messages
APP_HEADING = "app_heading"
APP_SUBTITLE = "app_subtitle"
LABEL_LANGUAGE = "label_language"
LABEL_VIDEO_URL = "label_video_url"
LABEL_SAVE_PATH = "label_save_path"
BUTTON_CHANGE_FOLDER = "button_change_folder"
BUTTON_START_DOWNLOAD = "button_start_download"
MENU_CUT = "menu_cut"
MENU_COPY = "menu_copy"
MENU_PASTE = "menu_paste"
STATUS_READY = "status_ready"
STATUS_PREPARING = "status_preparing"
STATUS_PROCESSING = "status_processing"
STATUS_DOWNLOAD_PROGRESS = "status_download_progress"
STATUS_DOWNLOAD_COMPLETE = "status_download_complete"
STATUS_DOWNLOAD_FAILED = "status_download_failed"
LOG_DOWNLOAD_STARTED = "log_download_started"
LOG_DOWNLOAD_SUCCESS = "log_download_success"
LOG_PREFIX_ERROR = "log_prefix_error"
LOG_PREFIX_FFMPEG = "log_prefix_ffmpeg"
LOG_FFMPEG_FOUND = "log_ffmpeg_found"
LOG_SAVE_PATH = "log_save_path"
DIALOG_INVALID_FOLDER_TITLE = "dialog_invalid_folder_title"
DIALOG_INPUT_ERROR_TITLE = "dialog_input_error_title"
DIALOG_SUCCESS_TITLE = "dialog_success_title"
DIALOG_SUCCESS_MESSAGE = "dialog_success_message"
DIALOG_FFMPEG_ERROR_TITLE = "dialog_ffmpeg_error_title"
DIALOG_DOWNLOAD_ERROR_TITLE = "dialog_download_error_title"
DIALOG_UNEXPECTED_ERROR_TITLE = "dialog_unexpected_error_title"
ERROR_FFMPEG_NOT_FOUND = "error_ffmpeg_not_found"
ERROR_NO_DOWNLOAD_DIR = "error_no_download_dir"
ERROR_DOWNLOAD_DIR_MISSING = "error_download_dir_missing"
ERROR_DOWNLOAD_DIR_NOT_DIRECTORY = "error_download_dir_not_directory"
ERROR_DOWNLOAD_DIR_NOT_WRITABLE = "error_download_dir_not_writable"
ERROR_URL_MISSING = "error_url_missing"
ERROR_URL_SCHEME = "error_url_scheme"
ERROR_DOWNLOAD_FAILED = "error_download_failed"
ERROR_DOWNLOAD_FILESYSTEM = "error_download_filesystem"
ERROR_DOWNLOAD_UNEXPECTED = "error_download_unexpected"
ERROR_SAVE_SETTINGS = "error_save_settings"
