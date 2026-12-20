"""Shared constants for the V Video Downloader."""

# Application configuration
APP_TITLE = "V Video Downloader"
WINDOW_SIZE = "600x420"
DOWNLOADS_DIR_NAME = "Downloads"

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
EVENT_PASTE = "<<Paste>>"
EVENT_CUT = "<<Cut>>"
EVENT_COPY = "<<Copy>>"

# UI labels, status texts, and log messages
APP_HEADING = "V VIDEO DOWNLOADER"
APP_SUBTITLE = "Videos einfach herunterladen"
LABEL_VIDEO_URL = "Video-URL"
LABEL_SAVE_PATH = "Speicherort:"
BUTTON_CHANGE_FOLDER = "Ändern"
BUTTON_START_DOWNLOAD = "DOWNLOAD STARTEN"
MENU_CUT = "Ausschneiden"
MENU_COPY = "Kopieren"
MENU_PASTE = "Einfügen"
STATUS_READY = "Bereit"
STATUS_PREPARING = "Download wird vorbereitet..."
STATUS_PROCESSING = "Video wird verarbeitet..."
STATUS_DOWNLOAD_PROGRESS = "Download: {percent:.1f}%"
STATUS_DOWNLOAD_COMPLETE = "Download abgeschlossen!"
STATUS_DOWNLOAD_FAILED = "Download fehlgeschlagen"
LOG_DOWNLOAD_STARTED = "Download wird gestartet..."
LOG_DOWNLOAD_SUCCESS = "Download erfolgreich!"
LOG_PREFIX_ERROR = "Fehler"
LOG_PREFIX_FFMPEG = "FFmpeg-Fehler"
LOG_FFMPEG_FOUND = "FFmpeg gefunden: {location}"
LOG_SAVE_PATH = "Speicherort: {path}"

# Dialog titles and messages
DIALOG_INVALID_FOLDER_TITLE = "Ungültiger Speicherort"
DIALOG_INPUT_ERROR_TITLE = "Eingabefehler"
DIALOG_SUCCESS_TITLE = "Erfolg"
DIALOG_SUCCESS_MESSAGE = "Video wurde heruntergeladen!"
DIALOG_FFMPEG_ERROR_TITLE = "FFmpeg nicht gefunden"
DIALOG_DOWNLOAD_ERROR_TITLE = "Download-Fehler"
DIALOG_UNEXPECTED_ERROR_TITLE = "Unerwarteter Fehler"

# Error messages
ERROR_FFMPEG_NOT_FOUND = (
    "FFmpeg wurde nicht gefunden. "
    "Durchsuchte Orte: {searched}. "
    "Lege ffmpeg/ffprobe in den 'ffmpeg'-Ordner "
    "oder installiere FFmpeg systemweit."
)
ERROR_NO_DOWNLOAD_DIR = "Es wurde kein Speicherort angegeben."
ERROR_DOWNLOAD_DIR_MISSING = "Der Speicherort existiert nicht: {path}"
ERROR_DOWNLOAD_DIR_NOT_DIRECTORY = "Der Speicherort ist kein Ordner: {path}"
ERROR_DOWNLOAD_DIR_NOT_WRITABLE = (
    "Keine Schreibrechte für den Speicherort: {path}"
)
ERROR_URL_MISSING = "Bitte eine Video-URL eingeben."
ERROR_URL_SCHEME = "Die URL muss mit http:// oder https:// beginnen."
ERROR_DOWNLOAD_FAILED = "Download fehlgeschlagen: {error}"
ERROR_DOWNLOAD_FILESYSTEM = "Dateisystemfehler beim Download: {error}"
ERROR_DOWNLOAD_UNEXPECTED = "Unerwarteter Fehler beim Download: {error}"
