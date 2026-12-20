"""Internationalization support for the V Video Downloader."""

from __future__ import annotations

import json
import locale
import os

if __package__:
    from .constants import (
        DEFAULT_LANGUAGE,
        LANGUAGE_DE,
        LANGUAGE_EN,
        LANGUAGE_LABELS,
        LANGUAGE_SETTING_KEY,
        SETTINGS_DIRECTORY_NAME,
        SETTINGS_FILE_NAME,
        SUPPORTED_LANGUAGES,
    )
    from .locales import de, en
else:
    from constants import (
        DEFAULT_LANGUAGE,
        LANGUAGE_DE,
        LANGUAGE_EN,
        LANGUAGE_LABELS,
        LANGUAGE_SETTING_KEY,
        SETTINGS_DIRECTORY_NAME,
        SETTINGS_FILE_NAME,
        SUPPORTED_LANGUAGES,
    )
    from locales import de, en


_TRANSLATIONS: dict[str, dict[str, str]] = {
    LANGUAGE_DE: de.TRANSLATIONS,
    LANGUAGE_EN: en.TRANSLATIONS,
}
_current_language = DEFAULT_LANGUAGE


def get_supported_languages() -> tuple[str, ...]:
    """Return the language codes supported by the application.

    Returns:
        tuple[str, ...]: Codes accepted by :func:`set_language`.

    """
    return SUPPORTED_LANGUAGES


def get_language_labels() -> dict[str, str]:
    """Return display labels for all supported languages.

    Returns:
        dict[str, str]: Mapping from language code to its native label.

    """
    return dict(LANGUAGE_LABELS)


def get_current_language() -> str:
    """Return the language currently used for translations.

    Returns:
        str: Active language code.

    """
    return _current_language


def set_language(language: str) -> str:
    """Activate a supported language for all subsequent translations.

    Args:
        language (str): Language code to activate.

    Returns:
        str: The activated language code.

    Raises:
        ValueError: If ``language`` is not supported.

    """
    global _current_language
    if language not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language: {language}")
    _current_language = language
    return language


def _language_from_name(name: str | None) -> str | None:
    """Extract a supported language code from a locale identifier.

    Args:
        name (str | None): Locale identifier such as ``de_DE``, ``en-GB``,
            or a Windows name such as ``German_Germany.1252``.

    Returns:
        str | None: Matching language code, or None if none matches.

    """
    if not name:
        return None
    normalized = name.replace("-", "_").lower()
    if normalized in SUPPORTED_LANGUAGES:
        return normalized
    for language in SUPPORTED_LANGUAGES:
        if normalized.startswith(f"{language}_"):
            return language
    if normalized.startswith("german"):
        return LANGUAGE_DE
    if normalized.startswith("english"):
        return LANGUAGE_EN
    return None


def detect_language() -> str:
    """Detect the preferred language from the environment.

    Returns:
        str: Detected supported language code, or the configured default.

    """
    for name in (
        os.environ.get("LC_ALL"),
        os.environ.get("LC_MESSAGES"),
        os.environ.get("LANG"),
        os.environ.get("LANGUAGE"),
    ):
        detected = _language_from_name(name)
        if detected:
            return detected

    locale_name: str | None = None
    try:
        locale.setlocale(locale.LC_ALL, "")
        # LC_MESSAGES is unavailable on Windows; LC_CTYPE is portable.
        locale_name = locale.getlocale(locale.LC_CTYPE)[0]
    except (locale.Error, ValueError):
        locale_name = None
    return _language_from_name(locale_name) or DEFAULT_LANGUAGE


def get_settings_path() -> str:
    """Return the path of the persistent settings file.

    Returns:
        str: Absolute path to the JSON settings file in the user's home.

    """
    return os.path.join(
        os.path.expanduser("~"),
        SETTINGS_DIRECTORY_NAME,
        SETTINGS_FILE_NAME,
    )


def _load_settings() -> dict[str, object]:
    """Load the settings file, ignoring missing or malformed files.

    Returns:
        dict[str, object]: Parsed settings, or an empty dictionary.

    """
    try:
        with open(get_settings_path(), encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def load_language_setting() -> str | None:
    """Load a previously saved language choice.

    Returns:
        str | None: Saved supported language code, or None if unavailable.

    """
    language = _load_settings().get(LANGUAGE_SETTING_KEY)
    if isinstance(language, str) and language in SUPPORTED_LANGUAGES:
        return language
    return None


def save_language_setting(language: str) -> None:
    """Persist a language choice without discarding other settings.

    Args:
        language (str): Supported language code to save.

    Raises:
        ValueError: If ``language`` is not supported.
        OSError: If the settings file cannot be written.

    """
    if language not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language: {language}")
    settings = _load_settings()
    settings[LANGUAGE_SETTING_KEY] = language
    path = get_settings_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=2, sort_keys=True)
        file.write("\n")


def initialize_language() -> str:
    """Initialize translations from the saved choice or the environment.

    Returns:
        str: Activated language code.

    """
    return set_language(load_language_setting() or detect_language())


def translate(key: str, **values: object) -> str:
    """Translate a key into the active language and format placeholders.

    Args:
        key (str): Translation key defined in the locale modules.
        **values (object): Values for placeholders in the translated text.

    Returns:
        str: Translated and formatted text, or the key if it is unknown.

    """
    table = _TRANSLATIONS[_current_language]
    message = table.get(key)
    if message is None:
        message = _TRANSLATIONS[DEFAULT_LANGUAGE].get(key, key)
    if not values:
        return message
    return message.format(**values)
