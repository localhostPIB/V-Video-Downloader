"""Utility helpers for filename handling."""

from __future__ import annotations

import os
import re

if __package__:
    from . import constants
else:
    import constants


class FilenameUtils:
    """Utilities for validating and sanitizing file names."""

    _INVALID_CHARS_RE = re.compile(constants.INVALID_FILENAME_CHARS_PATTERN)
    _TRAILING_RE = re.compile(constants.INVALID_FILENAME_TRAILING_PATTERN)

    @classmethod
    def sanitize_filename(cls, filename: str) -> str:
        """Return a cross-platform-safe file name.

        Problematic characters are replaced, trailing dots/spaces are
        removed from the name part, and an empty result falls back to a
        default name.

        Args:
            filename (str): Original file name (without directory).

        Returns:
            str: Sanitized file name safe for common filesystems.

        """
        name = cls._INVALID_CHARS_RE.sub(
            constants.INVALID_FILENAME_CHARS_REPLACEMENT, filename
        )
        stem, ext = os.path.splitext(name)
        stem = cls._TRAILING_RE.sub("", stem)
        ext = cls._TRAILING_RE.sub("", ext)
        name = f"{stem}{ext}"
        if not name or name in {".", ".."}:
            return constants.FILENAME_FALLBACK
        if not stem and ext:
            # e.g. ".mp4" after sanitization
            name = f"{constants.FILENAME_FALLBACK}{ext}"
        return name

    @classmethod
    def sanitize_path(cls, path: str) -> str:
        """Return a path with its file name component sanitized.

        Args:
            path (str): Full file path.

        Returns:
            str: Path with the directory preserved and file name sanitized.

        """
        directory, filename = os.path.split(path)
        sanitized = cls.sanitize_filename(filename)
        if directory:
            return os.path.join(directory, sanitized)
        return sanitized

    @classmethod
    def is_safe_filename(cls, filename: str) -> bool:
        """Check whether a file name contains no problematic characters.

        Args:
            filename (str): File name to check.

        Returns:
            bool: True if the name is already safe, otherwise False.

        """
        return filename == cls.sanitize_filename(filename)
