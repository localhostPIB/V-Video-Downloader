"""Utility helpers for filename handling."""

from __future__ import annotations

import os
import re

from src import constants


class FilenameUtils:
    """Utilities for validating and sanitizing file names."""

    _INVALID_CHARS_RE = re.compile(constants.INVALID_FILENAME_CHARS_PATTERN)
    _TRAILING_RE = re.compile(constants.INVALID_FILENAME_TRAILING_PATTERN)
    _QUOTE_CHARS_RE = re.compile(constants.QUOTE_CHARS_PATTERN)
    _MULTI_SPACE_RE = re.compile(r"\s+")

    @classmethod
    def sanitize_filename(cls, filename: str) -> str:
        """Return a cross-platform-safe file name.

        Problematic characters are replaced, quotation marks are
        replaced with a space, whitespace runs are collapsed, and
        trailing dots/spaces are removed from the name part. An empty
        result falls back to a default name.

        Args:
            filename (str): Original file name (without directory).

        Returns:
            str: Sanitized file name safe for common filesystems.

        """
        # Quotation marks must not appear in file names; replace them
        # with a space (e.g. 'Video ("Part 1")' -> 'Video ( Part 1 )').
        name = cls._QUOTE_CHARS_RE.sub(
            constants.QUOTE_CHARS_REPLACEMENT, filename
        )
        # Collapse whitespace runs left behind by the quote replacement.
        name = cls._MULTI_SPACE_RE.sub(" ", name).strip()
        name = cls._INVALID_CHARS_RE.sub(
            constants.INVALID_FILENAME_CHARS_REPLACEMENT, name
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
