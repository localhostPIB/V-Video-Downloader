"""English translations for the V Video Downloader."""

from typing import Final

TRANSLATIONS: Final[dict[str, str]] = {
    "app_heading": "V VIDEO DOWNLOADER",
    "app_subtitle": "Download videos with ease",
    "label_language": "Language:",
    "label_video_url": "Video URL",
    "label_quality": "Quality:",
    "label_cookies": "Cookies:",
    "label_save_path": "Save to:",
    "label_log": "Log",
    "button_change_folder": "Change",
    "button_select_cookies": "Choose cookies.txt...",
    "button_retry_qualities": "Retry",
    "button_start_download": "START DOWNLOAD",
    "cookies_mode_none": "None",
    "cookies_mode_file": "From cookies.txt",
    "cookies_mode_browser": "From browser",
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
    "log_prefix_warning": "Warning",
    "log_prefix_ffmpeg": "FFmpeg error",
    "log_ffmpeg_found": "FFmpeg found: {location}",
    "log_ytdlp_version": "yt-dlp version: {version}",
    "log_js_runtime_found": "JavaScript runtime: {runtimes}",
    "log_js_runtime_missing": (
        "No usable JavaScript runtime found. YouTube requires Deno 2.3+ or "
        "Node.js 22+; install/update it and restart the app."
    ),
    "log_js_runtime_details": "JS runtime check: {details}",
    "js_runtime_issue_missing": "{name}: not found on PATH",
    "js_runtime_issue_unusable": "{name}: not executable ({path})",
    "js_runtime_issue_old": (
        "{name}: version {version} is too old (at least {minimum} required)"
    ),
    "log_save_path": "Save location: {path}",
    "log_cookies_active": "Cookies active: {source}",
    "log_filename_sanitized": "Sanitized filename: {original} -> {sanitized}",
    "log_qualities_found": "Found {count} quality levels",
    "log_quality_fetch_failed": "Could not fetch quality levels: {error}",
    "log_quality_fallback": (
        "You can still download with the best available quality (Automatic)."
    ),
    "dialog_invalid_folder_title": "Invalid save location",
    "dialog_input_error_title": "Input error",
    "dialog_cookies_error_title": "Cookie error",
    "dialog_age_restricted_title": "Age-restricted video",
    "dialog_format_error_title": "No usable format found",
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
    "error_age_restricted": (
        "This video is age-restricted. Select a cookies file (cookies.txt) "
        "or your browser under \"Cookies\" to sign in with an age-verified "
        "account."
    ),
    "error_age_restricted_with_cookies": (
        "This video is age-restricted and the configured cookies were not "
        "sufficient. Sign in with an age-verified account in your browser, "
        "export fresh cookies (cookies.txt), or select the matching browser "
        "and try again."
    ),
    "error_format_unavailable": (
        "No usable formats are currently available for this video. Check the "
        "log for JavaScript runtime and challenge solver warnings (Deno 2.3+ "
        "or Node.js 22+, and access to github.com must be available). Also "
        "check that yt-dlp is up to date and that the account in your cookies "
        "is age-verified."
    ),
    "error_cookie_file_missing": "Please choose a cookies file (cookies.txt).",
    "error_cookie_file_unreadable": (
        "The cookies file does not exist or cannot be read: {path}"
    ),
    "error_cookie_file_load_failed": (
        "The cookies file could not be read. Export it in Netscape format "
        "(cookies.txt) and try again."
    ),
    "error_cookie_browser_unsupported": "Unsupported browser: {browser}",
    "error_cookie_browser_load_failed": (
        "Could not read cookies from browser '{browser}'. Close the browser, "
        "sign in there with an age-verified account, or export a cookies.txt "
        "file instead."
    ),
    "error_download_failed": "Download failed: {error}",
    "error_download_filesystem": (
        "Filesystem error during download: {error}"
    ),
    "error_download_unexpected": (
        "Unexpected error during download: {error}"
    ),
    "error_save_settings": "Could not save the settings.",
}
