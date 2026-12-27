"""German translations for the V Video Downloader."""

from typing import Final

TRANSLATIONS: Final[dict[str, str]] = {
    "app_heading": "V VIDEO DOWNLOADER",
    "app_subtitle": "Videos einfach herunterladen",
    "label_language": "Sprache:",
    "label_video_url": "Video-URL",
    "label_quality": "Qualität:",
    "label_cookies": "Cookies:",
    "label_save_path": "Speicherort:",
    "label_log": "Log",
    "button_change_folder": "Ändern",
    "button_select_cookies": "cookies.txt wählen...",
    "button_retry_qualities": "Neu prüfen",
    "button_start_download": "DOWNLOAD STARTEN",
    "cookies_mode_none": "Keine",
    "cookies_mode_file": "Aus cookies.txt",
    "cookies_mode_browser": "Aus Browser",
    "menu_cut": "Ausschneiden",
    "menu_copy": "Kopieren",
    "menu_paste": "Einfügen",
    "quality_auto": "Beste Qualität (Automatisch)",
    "quality_height": "{height}p",
    "status_ready": "Bereit",
    "status_fetching_qualities": "Verfügbare Qualitäten werden ermittelt...",
    "status_preparing": "Download wird vorbereitet...",
    "status_processing": "Video wird verarbeitet...",
    "status_download_progress": "Download: {percent:.1f}%",
    "status_download_complete": "Download abgeschlossen!",
    "status_download_failed": "Download fehlgeschlagen",
    "log_download_started": "Download wird gestartet...",
    "log_download_success": "Download erfolgreich!",
    "log_prefix_error": "Fehler",
    "log_prefix_warning": "Warnung",
    "log_prefix_ffmpeg": "FFmpeg-Fehler",
    "log_ffmpeg_found": "FFmpeg gefunden: {location}",
    "log_ytdlp_version": "yt-dlp-Version: {version}",
    "log_js_runtime_found": "JavaScript-Runtime: {runtimes}",
    "log_js_runtime_missing": (
        "Keine nutzbare JavaScript-Runtime gefunden. Für YouTube werden "
        "Deno ab 2.3 oder Node.js ab 22 benötigt; installiere/aktualisiere "
        "sie und starte die App neu."
    ),
    "log_js_runtime_details": "JS-Runtime-Prüfung: {details}",
    "js_runtime_issue_missing": "{name}: nicht im PATH gefunden",
    "js_runtime_issue_unusable": "{name}: nicht ausführbar ({path})",
    "js_runtime_issue_old": (
        "{name}: Version {version} zu alt (mindestens {minimum} nötig)"
    ),
    "log_save_path": "Speicherort: {path}",
    "log_cookies_active": "Cookies aktiv: {source}",
    "log_filename_sanitized": "Dateiname bereinigt: {original} -> {sanitized}",
    "log_qualities_found": "{count} Qualitätsstufen gefunden",
    "log_quality_fetch_failed": (
        "Qualitätsstufen konnten nicht ermittelt werden: {error}"
    ),
    "log_quality_fallback": (
        "Download mit bester verfügbarer Qualität (Automatisch) ist "
        "weiterhin möglich."
    ),
    "dialog_invalid_folder_title": "Ungültiger Speicherort",
    "dialog_input_error_title": "Eingabefehler",
    "dialog_cookies_error_title": "Cookie-Fehler",
    "dialog_age_restricted_title": "Altersbeschränktes Video",
    "dialog_format_error_title": "Kein nutzbares Format gefunden",
    "dialog_success_title": "Erfolg",
    "dialog_success_message": "Video wurde heruntergeladen!",
    "dialog_ffmpeg_error_title": "FFmpeg nicht gefunden",
    "dialog_download_error_title": "Download-Fehler",
    "dialog_unexpected_error_title": "Unerwarteter Fehler",
    "error_ffmpeg_not_found": (
        "FFmpeg wurde nicht gefunden. "
        "Durchsuchte Orte: {searched}. "
        "Lege ffmpeg/ffprobe in den 'ffmpeg'-Ordner "
        "oder installiere FFmpeg systemweit."
    ),
    "error_no_download_dir": "Es wurde kein Speicherort angegeben.",
    "error_download_dir_missing": (
        "Der Speicherort existiert nicht: {path}"
    ),
    "error_download_dir_not_directory": (
        "Der Speicherort ist kein Ordner: {path}"
    ),
    "error_download_dir_not_writable": (
        "Keine Schreibrechte für den Speicherort: {path}"
    ),
    "error_url_missing": "Bitte eine Video-URL eingeben.",
    "error_url_scheme": (
        "Die URL muss mit http:// oder https:// beginnen."
    ),
    "error_quality_fetch_failed": (
        "Qualitätsstufen konnten nicht ermittelt werden: {error}"
    ),
    "error_age_restricted": (
        "Dieses Video ist altersbeschränkt. Wähle unter „Cookies“ eine "
        "Cookie-Datei (cookies.txt) oder deinen Browser aus, um dich mit "
        "einem altersverifizierten Konto anzumelden."
    ),
    "error_age_restricted_with_cookies": (
        "Dieses Video ist altersbeschränkt und die eingestellten Cookies "
        "waren nicht ausreichend. Melde dich im Browser mit einem "
        "altersverifizierten Konto an, exportiere frische Cookies "
        "(cookies.txt) oder wähle den passenden Browser und versuche es erneut."
    ),
    "error_format_unavailable": (
        "Für dieses Video sind derzeit keine nutzbaren Formate verfügbar. "
        "Prüfe im Log die JavaScript-Runtime und Warnungen zum Challenge-Solver "
        "(Deno ab 2.3 oder Node.js ab 22, Zugriff auf github.com muss möglich "
        "sein). Prüfe außerdem, ob yt-dlp aktuell ist und das Konto in den "
        "Cookies altersverifiziert ist."
    ),
    "error_cookie_file_missing": (
        "Bitte wähle eine Cookie-Datei (cookies.txt) aus."
    ),
    "error_cookie_file_unreadable": (
        "Die Cookie-Datei existiert nicht oder ist nicht lesbar: {path}"
    ),
    "error_cookie_file_load_failed": (
        "Die Cookie-Datei konnte nicht gelesen werden. Exportiere sie im "
        "Netscape-Format (cookies.txt) und versuche es erneut."
    ),
    "error_cookie_browser_unsupported": (
        "Nicht unterstützter Browser: {browser}"
    ),
    "error_cookie_browser_load_failed": (
        "Cookies konnten nicht aus dem Browser '{browser}' gelesen werden. "
        "Schließe den Browser, melde dich dort mit einem altersverifizierten "
        "Konto an oder exportiere stattdessen eine cookies.txt-Datei."
    ),
    "error_download_failed": "Download fehlgeschlagen: {error}",
    "error_download_filesystem": (
        "Dateisystemfehler beim Download: {error}"
    ),
    "error_download_unexpected": (
        "Unerwarteter Fehler beim Download: {error}"
    ),
    "error_save_settings": "Die Einstellungen konnten nicht gespeichert werden.",
}
