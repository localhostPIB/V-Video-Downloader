"""Configuration and path resolution for the V Video Downloader."""

from __future__ import annotations

import glob
import os
import shutil
import sys
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import yt_dlp

from src import constants, i18n
from src.errors import (
    CookiesConfigError,
    DownloadDirectoryError,
    FFmpegNotFoundError,
)


@dataclass(frozen=True)
class AppConfig:
    """Immutable configuration values for the application window.

    Attributes:
        app_title (str): Title displayed in the window title bar.
        window_size (str): Tkinter geometry string for the initial size.
        default_download_dir (str): Directory offered before the user
            selects a different download location.

    """

    app_title: str = constants.APP_TITLE
    window_size: str = constants.WINDOW_SIZE
    default_download_dir: str = os.path.join(
        os.path.expanduser("~"), constants.DOWNLOADS_DIR_NAME
    )


@dataclass(frozen=True)
class CookiesConfig:
    """Authentication cookies for age-restricted or sign-in-required videos.

    Attributes:
        mode (str): One of ``constants.COOKIE_MODES``.
        file_path (str): Path to a Netscape ``cookies.txt`` file for file mode.
        browser (str): Browser name for direct cookie extraction.

    """

    mode: str = constants.COOKIE_MODE_NONE
    file_path: str = ""
    browser: str = constants.DEFAULT_COOKIE_BROWSER

    @classmethod
    def from_settings(cls) -> CookiesConfig:
        """Restore the cookie configuration from persistent settings.

        Returns:
            CookiesConfig: Saved configuration, or the default when unset
            or invalid.

        """
        mode = i18n.load_setting(constants.COOKIE_MODE_SETTING_KEY)
        if not isinstance(mode, str) or mode not in constants.COOKIE_MODES:
            mode = constants.COOKIE_MODE_NONE
        file_path = i18n.load_setting(constants.COOKIE_FILE_SETTING_KEY)
        browser = i18n.load_setting(constants.COOKIE_BROWSER_SETTING_KEY)
        return cls(
            mode=mode,
            file_path=file_path if isinstance(file_path, str) else "",
            browser=(
                browser
                if isinstance(browser, str)
                and browser in constants.SUPPORTED_COOKIE_BROWSERS
                else constants.DEFAULT_COOKIE_BROWSER
            ),
        )

    def save(self) -> None:
        """Persist the cookie configuration for the next application start.

        Raises:
            OSError: If the settings file cannot be written.

        """
        i18n.save_setting(constants.COOKIE_MODE_SETTING_KEY, self.mode)
        i18n.save_setting(constants.COOKIE_FILE_SETTING_KEY, self.file_path)
        i18n.save_setting(constants.COOKIE_BROWSER_SETTING_KEY, self.browser)

    def resolve_cookie_file(self) -> str:
        """Validate and normalize the selected cookies.txt path.

        Returns:
            str: Absolute path to the readable cookies file.

        Raises:
            CookiesConfigError: If no file is selected or it is unreadable.

        """
        path = self.file_path.strip()
        if not path:
            raise CookiesConfigError(
                i18n.translate(constants.ERROR_COOKIE_FILE_MISSING)
            )
        normalized = os.path.abspath(os.path.expanduser(path))
        if not os.path.isfile(normalized) or not os.access(normalized, os.R_OK):
            raise CookiesConfigError(
                i18n.translate(
                    constants.ERROR_COOKIE_FILE_UNREADABLE, path=normalized
                )
            )
        return normalized

    def yt_dlp_options(self) -> dict[str, Any]:
        """Build the yt-dlp options for the configured cookie source.

        Returns:
            dict[str, Any]: ``cookiefile`` or ``cookiesfrombrowser`` option,
            or an empty dict when no cookies are configured.

        Raises:
            CookiesConfigError: If the selected cookie source is invalid.

        """
        if self.mode == constants.COOKIE_MODE_FILE:
            return {"cookiefile": self.resolve_cookie_file()}
        if self.mode == constants.COOKIE_MODE_BROWSER:
            browser = self.browser.strip().lower()
            if browser not in constants.SUPPORTED_COOKIE_BROWSERS:
                raise CookiesConfigError(
                    i18n.translate(
                        constants.ERROR_COOKIE_BROWSER_UNSUPPORTED,
                        browser=browser,
                    )
                )
            return {"cookiesfrombrowser": (browser, None, None, None)}
        return {}

    def source_label(self) -> str:
        """Return a short description of the active cookie source for logs.

        Returns:
            str: Localized description of the selected source.

        """
        if self.mode == constants.COOKIE_MODE_FILE:
            return i18n.translate(constants.COOKIES_MODE_FILE)
        if self.mode == constants.COOKIE_MODE_BROWSER:
            return (
                f"{i18n.translate(constants.COOKIES_MODE_BROWSER)}: "
                f"{self.browser}"
            )
        return i18n.translate(constants.COOKIES_MODE_NONE)


def _is_executable_file(path: str) -> bool:
    """Check whether a path points to a file that can be executed.

    Args:
        path (str): Candidate path to inspect.

    Returns:
        bool: True if the path is a file with execute permission,
        False otherwise. On Windows any existing file qualifies because
        ``os.access`` ignores ``X_OK`` there.

    """
    # On Windows, os.access() ignores X_OK and accepts any accessible file.
    return os.path.isfile(path) and os.access(path, os.X_OK)


def get_project_root() -> str:
    """Return the root directory of the project or bundled application.

    Returns:
        str: Absolute path to the project root when running from source,
        or to the PyInstaller extraction directory when frozen.

    """
    if getattr(sys, "frozen", False):
        return getattr(
            sys,
            "_MEIPASS",
            os.path.dirname(os.path.abspath(sys.executable)),
        )
    # __file__ is src/<package>/__init__.py, so go up three levels.
    return os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )


def resolve_ffmpeg_location() -> str:
    """Find a directory that yt-dlp can use to locate FFmpeg.

    Local FFmpeg directories are checked first, followed by the executable
    on ``PATH``.

    Returns:
        str: Directory containing the FFmpeg and FFprobe executables.

    Raises:
        FFmpegNotFoundError: If no usable FFmpeg installation was found.

    """
    root = get_project_root()
    candidates = [
        os.path.join(root, "ffmpeg"),
        os.path.join(root, "ffmpeg", "bin"),
        root,
    ]

    exe_names = constants.FFMPEG_EXECUTABLE_NAMES

    for base in candidates:
        for name in exe_names:
            path = os.path.join(base, name)
            if _is_executable_file(path):
                # yt-dlp accepts the executable or its containing directory.
                return base

    which_path = shutil.which("ffmpeg")
    if which_path and _is_executable_file(which_path):
        return os.path.dirname(which_path)

    searched = ", ".join(candidates)
    raise FFmpegNotFoundError(
        i18n.translate(constants.ERROR_FFMPEG_NOT_FOUND, searched=searched)
    )


@dataclass(frozen=True)
class JsRuntimeResult:
    """Usable JavaScript runtimes plus diagnostics for missing/old ones.

    Attributes:
        runtimes (dict[str, dict[str, str]]): yt-dlp ``js_runtimes`` mapping.
        found (tuple[str, ...]): Descriptions of usable runtimes for logging.
        issues (tuple[str, ...]): Reasons why other runtimes were skipped.

    """

    runtimes: dict[str, dict[str, str]]
    found: tuple[str, ...]
    issues: tuple[str, ...]


def _js_runtime_candidate_paths(name: str, executable: str) -> list[str]:
    """Collect PATH matches and common OS-specific install locations.

    Args:
        name (str): Runtime key such as ``node`` or ``deno``.
        executable (str): Executable basename to look for.

    Returns:
        list[str]: Deduplicated candidate executable paths.

    """
    candidates: list[str] = []
    which_path = shutil.which(executable)
    if which_path:
        candidates.append(which_path)

    if sys.platform == "win32":
        exe = f"{executable}.exe"
        home = os.path.expanduser("~")
        program_files = [
            os.environ.get("ProgramFiles", ""),
            os.environ.get("ProgramFiles(x86)", ""),
        ]
        patterns: list[str] = []
        if name == "node":
            patterns += [
                os.path.join(base, "nodejs", exe)
                for base in program_files
                if base
            ]
            patterns += [
                os.path.join(home, "AppData", "Local", "Programs", "nodejs", exe),
                os.path.join(home, "AppData", "Roaming", "nvm", "v*", exe),
                os.path.join(
                    home, "scoop", "apps", "nodejs", "current", "bin", exe
                ),
            ]
            for base in (
                os.environ.get("LOCALAPPDATA", ""),
                os.environ.get("APPDATA", ""),
            ):
                if base:
                    patterns.append(os.path.join(base, "nvm", "v*", exe))
        elif name == "deno":
            patterns += [
                os.path.join(home, ".deno", "bin", exe),
                os.path.join(
                    home, "AppData", "Local", "Programs", "Deno", "bin", exe
                ),
            ]
        elif name == "bun":
            patterns.append(os.path.join(home, ".bun", "bin", exe))
        elif name == "quickjs":
            patterns.append(os.path.join(home, ".quickjs", "bin", exe))
        for pattern in patterns:
            candidates.extend(sorted(glob.glob(pattern), reverse=True))

    unique: list[str] = []
    seen: set[str] = set()
    for path in candidates:
        key = os.path.normcase(os.path.abspath(path))
        if key not in seen:
            seen.add(key)
            unique.append(path)
    return unique


@lru_cache(maxsize=1)
def resolve_js_runtimes() -> JsRuntimeResult:
    """Find JavaScript runtimes that yt-dlp can actually use.

    Candidates are validated with yt-dlp's own version checks so outdated
    installations (e.g. Node.js < 22) are reported instead of silently used.

    Returns:
        JsRuntimeResult: Usable runtimes and diagnostic messages.

    """
    runtime_classes = yt_dlp.supported_js_runtimes.value
    runtimes: dict[str, dict[str, str]] = {}
    found: list[str] = []
    issues: list[str] = []

    for name, executable in constants.JS_RUNTIME_EXECUTABLES.items():
        runtime_cls = runtime_classes.get(name)
        if runtime_cls is None:
            continue
        issue = i18n.translate(
            constants.JS_RUNTIME_ISSUE_MISSING, name=name
        )
        for path in _js_runtime_candidate_paths(name, executable):
            info = runtime_cls(path=path).info
            if info is None:
                issue = i18n.translate(
                    constants.JS_RUNTIME_ISSUE_UNUSABLE,
                    name=name,
                    path=path,
                )
                continue
            if not info.supported:
                minimum = ".".join(
                    str(part) for part in runtime_cls.MIN_SUPPORTED_VERSION
                )
                issue = i18n.translate(
                    constants.JS_RUNTIME_ISSUE_OLD,
                    name=name,
                    version=info.version,
                    minimum=minimum,
                )
                continue
            resolved = info.path or path
            runtimes[name] = {"path": resolved}
            found.append(f"{name} {info.version} ({resolved})")
            break
        else:
            issues.append(issue)

    return JsRuntimeResult(
        runtimes=runtimes, found=tuple(found), issues=tuple(issues)
    )


def validate_download_dir(path: str | None) -> str:
    """Validate and normalize a user-supplied download directory.

    Args:
        path (str | None): Directory to validate. Blank values are
            treated as missing.

    Returns:
        str: Absolute, normalized path to the writable directory.

    Raises:
        DownloadDirectoryError: If the path is empty, does not exist,
            is not a directory, or is not writable.

    """
    if not path or not path.strip():
        raise DownloadDirectoryError(
            i18n.translate(constants.ERROR_NO_DOWNLOAD_DIR)
        )

    normalized = os.path.abspath(os.path.expanduser(path.strip()))
    if not os.path.exists(normalized):
        raise DownloadDirectoryError(
            i18n.translate(
                constants.ERROR_DOWNLOAD_DIR_MISSING, path=normalized
            )
        )
    if not os.path.isdir(normalized):
        raise DownloadDirectoryError(
            i18n.translate(
                constants.ERROR_DOWNLOAD_DIR_NOT_DIRECTORY, path=normalized
            )
        )
    if not os.access(normalized, os.W_OK):
        raise DownloadDirectoryError(
            i18n.translate(
                constants.ERROR_DOWNLOAD_DIR_NOT_WRITABLE, path=normalized
            )
        )
    return normalized
