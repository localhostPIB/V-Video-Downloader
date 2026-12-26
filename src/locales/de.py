"""German translations for the V Video Downloader."""

from typing import Final

TRANSLATIONS: Final[dict[str, str]] = {
    "app_heading": "V VIDEO DOWNLOADER",
    "app_subtitle": "Videos einfach herunterladen",
    "label_language": "Sprache:",
    "label_video_url": "Video-URL",
    "label_quality": "Qualität:",
    "label_save_path": "Speicherort:",
    "label_log": "Log",
    "button_change_folder": "Ändern",
    "button_start_download": "DOWNLOAD STARTEN",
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
    "log_prefix_ffmpeg": "FFmpeg-Fehler",
    "log_ffmpeg_found": "FFmpeg gefunden: {location}",
    "log_save_path": "Speicherort: {path}",
    "log_filename_sanitized": "Dateiname bereinigt: {original} -> {sanitized}",
    "log_qualities_found": "{count} Qualitätsstufen gefunden",
    "log_quality_fetch_failed": (
        "Qualitätsstufen konnten nicht ermittelt werden: {error}"
    ),
    "dialog_invalid_folder_title": "Ungültiger Speicherort",
    "dialog_input_error_title": "Eingabefehler",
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
    "error_download_failed": "Download fehlgeschlagen: {error}",
    "error_download_filesystem": (
        "Dateisystemfehler beim Download: {error}"
    ),
    "error_download_unexpected": (
        "Unerwarteter Fehler beim Download: {error}"
    ),
    "error_save_settings": (
        "Die Spracheinstellung konnte nicht gespeichert werden."
    ),
}
