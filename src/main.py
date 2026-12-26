"""Application launcher for the V Video Downloader."""

from __future__ import annotations

import os
import sys
import tkinter as tk

if __package__ in (None, ""):
    # Allow direct execution: python3 main.py / python3 src/main.py
    sys.path.insert(
        0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )

from src import i18n  # noqa: E402
from src.config import AppConfig  # noqa: E402
from src.v_downloader.__main__ import VDownloaderApp  # noqa: E402


class Main:
    """Start the V Video Downloader desktop application.

    Attributes:
        config (AppConfig | None): Optional configuration for the main
            window. A default configuration is used when omitted.

    """

    def __init__(self, config: AppConfig | None = None) -> None:
        """Store the optional window configuration.

        Args:
            config (AppConfig | None): UI configuration. Defaults to None.

        """
        self.config = config

    def run(self) -> None:
        """Initialize localization and run the Tkinter event loop."""
        i18n.initialize_language()
        root = tk.Tk()
        VDownloaderApp(root, config=self.config)
        root.mainloop()

    @classmethod
    def start(cls, config: AppConfig | None = None) -> None:
        """Create a launcher instance and start the application.

        Args:
            config (AppConfig | None): UI configuration. Defaults to None.

        """
        cls(config).run()


if __name__ == "__main__":
    Main().run()
