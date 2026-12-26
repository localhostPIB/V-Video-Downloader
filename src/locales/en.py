"""English translations for the V Video Downloader."""

from typing import Final

TRANSLATIONS: Final[dict[str, str]] = {
    "app_heading": "V VIDEO DOWNLOADER",
    "app_subtitle": "Download videos with ease",
    "label_language": "Language:",
    "label_video_url": "Video URL",
    "label_quality": "Quality:",
    "label_save_path": "Save to:",
    "label_log": "Log",
    "button_change_folder": "Change",
    "button_start_download": "START DOWNLOAD",
    "menu_cut": "Cut",
    "menu_copy": "Copy",
    "menu_paste": "Paste",
    "quality_auto": "Best quality (Automatic)",
    "quality_height": "{height}p",
    "status_ready": "Ready",
    "status_fetching_qualities": "Fetching available qualities...",
    "status_preparing": "Preparing download...",
    "status_processing": "Processing video...",
    "status_download_progress": "Download: {percent:.1f}%",
    "status_download_complete": "Download finished!",
    "status_download_failed": "Download failed",
    "log_download_started": "Starting download...",
    "log_download_success": "Download successful!",
    "log_prefix_error": "Error",
    "log_prefix_ffmpeg": "FFmpeg error",
    "log_ffmpeg_found": "FFmpeg found: {location}",
    "log_save_path": "Save location: {path}",
    "log_filename_sanitized": "Sanitized filename: {original} -> {sanitized}",
    "log_qualities_found": "Found {count} quality levels",
    "log_quality_fetch_failed": "Could not fetch quality levels: {error}",
    "dialog_invalid_folder_title": "Invalid save location",
    "dialog_input_error_title": "Input error",
    "dialog_success_title": "Success",
    "dialog_success_message": "Video downloaded successfully!",
    "dialog_ffmpeg_error_title": "FFmpeg not found",
    "dialog_download_error_title": "Download error",
    "dialog_unexpected_error_title": "Unexpected error",
    "error_ffmpeg_not_found": (
        "FFmpeg not found. "
        "Searched locations: {searched}. "
        "Place ffmpeg/ffprobe in the 'ffmpeg' folder "
        "or install FFmpeg system-wide."
    ),
    "error_no_download_dir": "No save location specified.",
    "error_download_dir_missing": (
        "The save location does not exist: {path}"
    ),
    "error_download_dir_not_directory": (
        "The save location is not a folder: {path}"
    ),
    "error_download_dir_not_writable": (
        "No write permission for the save location: {path}"
    ),
    "error_url_missing": "Please enter a video URL.",
    "error_url_scheme": "The URL must start with http:// or https://.",
    "error_quality_fetch_failed": "Could not fetch quality levels: {error}",
    "error_download_failed": "Download failed: {error}",
    "error_download_filesystem": (
        "Filesystem error during download: {error}"
    ),
    "error_download_unexpected": (
        "Unexpected error during download: {error}"
    ),
    "error_save_settings": "Could not save the language setting.",
}
