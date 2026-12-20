"""Tkinter UI for the V Video Downloader."""

from __future__ import annotations

import os
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Any, Dict, Optional

# Allow running both as `python src/v_downloader.py` and as a bundled app.
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
BUNDLE_DIR = getattr(sys, "_MEIPASS", None)
for _path in (CURRENT_DIR, PARENT_DIR, BUNDLE_DIR):
    if _path and _path not in sys.path:
        sys.path.insert(0, _path)

try:
    from config import AppConfig, validate_download_dir
    from downloader import VideoDownloaderService
    from errors import (
        DownloadDirectoryError,
        FFmpegNotFoundError,
        InvalidURLError,
        VDownloaderError,
    )
except ImportError:
    from .config import AppConfig, validate_download_dir
    from .downloader import VideoDownloaderService
    from .errors import (
        DownloadDirectoryError,
        FFmpegNotFoundError,
        InvalidURLError,
        VDownloaderError,
    )


class VDownloaderApp:
    """Main application window."""

    def __init__(self, root: tk.Tk, config: Optional[AppConfig] = None) -> None:
        self.root = root
        self.config = config or AppConfig()
        self.save_path = self._init_save_path(self.config.default_download_dir)
        self._download_thread: Optional[threading.Thread] = None

        self._configure_window()
        self._build_ui()

    def _init_save_path(self, default_path: str) -> str:
        try:
            return validate_download_dir(default_path)
        except DownloadDirectoryError:
            return os.path.expanduser("~")

    def _configure_window(self) -> None:
        self.root.title(self.config.app_title)
        self.root.geometry(self.config.window_size)
        self.root.resizable(False, False)

    def _build_ui(self) -> None:
        title = tk.Label(
            self.root,
            text="V VIDEO DOWNLOADER",
            font=("Segoe UI", 20, "bold"),
        )
        title.pack(pady=(25, 5))

        subtitle = tk.Label(
            self.root,
            text="Videos einfach herunterladen",
            font=("Segoe UI", 10),
        )
        subtitle.pack(pady=(0, 25))

        tk.Label(
            self.root,
            text="Video-URL",
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", padx=40)

        self.url_entry = tk.Entry(self.root, font=("Segoe UI", 11), width=60)
        self.url_entry.pack(padx=40, pady=8, ipady=7)
        self.url_entry.bind("<Control-v>", lambda _event: self.url_entry.event_generate("<<Paste>>"))
        self._build_context_menu()

        path_frame = tk.Frame(self.root)
        path_frame.pack(fill="x", padx=40, pady=10)

        tk.Label(path_frame, text="Speicherort:", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.path_label = tk.Label(path_frame, text=self.save_path, font=("Segoe UI", 8), fg="gray")
        self.path_label.pack(side="left", padx=8)
        tk.Button(path_frame, text="Ändern", command=self.select_folder).pack(side="right")

        self.download_button = tk.Button(
            self.root,
            text="DOWNLOAD STARTEN",
            font=("Segoe UI", 11, "bold"),
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.start_download,
        )
        self.download_button.pack(fill="x", padx=40, pady=15, ipady=10)

        self.progress = ttk.Progressbar(self.root, length=500, mode="determinate")
        self.progress.pack(padx=40, pady=10)

        self.status_label = tk.Label(self.root, text="Bereit", font=("Segoe UI", 9), fg="gray")
        self.status_label.pack()

        self.log_text = tk.Text(self.root, height=5, font=("Consolas", 9), state="disabled")
        self.log_text.pack(fill="both", padx=40, pady=15)

    def _build_context_menu(self) -> None:
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(
            label="Ausschneiden",
            command=lambda: self.url_entry.event_generate("<<Cut>>"),
        )
        self.context_menu.add_command(
            label="Kopieren",
            command=lambda: self.url_entry.event_generate("<<Copy>>"),
        )
        self.context_menu.add_command(
            label="Einfügen",
            command=lambda: self.url_entry.event_generate("<<Paste>>"),
        )

        def show_context_menu(event: tk.Event) -> None:
            self.url_entry.focus_set()
            self.context_menu.tk_popup(event.x_root, event.y_root)
            self.context_menu.grab_release()

        self.url_entry.bind("<Button-3>", show_context_menu)

    def select_folder(self) -> None:
        folder = filedialog.askdirectory()
        if not folder:
            return
        try:
            self.save_path = validate_download_dir(folder)
        except DownloadDirectoryError as exc:
            messagebox.showerror("Ungültiger Speicherort", str(exc))
            return
        self.path_label.config(text=self.save_path)

    def write_log(self, text: str) -> None:
        self.root.after(0, self._write_log, text)

    def _write_log(self, text: str) -> None:
        self.log_text.config(state="normal")
        self.log_text.insert("end", text + "\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    def set_status(self, text: str) -> None:
        self.root.after(0, lambda: self.status_label.config(text=text))

    def set_progress(self, value: float) -> None:
        self.root.after(0, lambda: self.progress.config(value=value))

    def set_download_enabled(self, enabled: bool) -> None:
        state = "normal" if enabled else "disabled"
        self.root.after(0, lambda: self.download_button.config(state=state))

    def progress_hook(self, data: Dict[str, Any]) -> None:
        status = data.get("status")
        if status == "downloading":
            total = data.get("total_bytes") or data.get("total_bytes_estimate") or 0
            downloaded = data.get("downloaded_bytes", 0)
            if total:
                percent = (downloaded / total) * 100
                self.set_progress(percent)
                self.set_status(f"Download: {percent:.1f}%")
        elif status == "finished":
            self.set_status("Video wird verarbeitet...")

    def start_download(self) -> None:
        url = self.url_entry.get().strip()
        try:
            valid_url = VideoDownloaderService.validate_url(url)
            self.save_path = validate_download_dir(self.save_path)
        except (InvalidURLError, DownloadDirectoryError) as exc:
            messagebox.showwarning("Eingabefehler", str(exc))
            return

        self.set_download_enabled(False)
        self.set_progress(0)
        self.set_status("Download wird vorbereitet...")
        self.write_log("Download wird gestartet...")

        self._download_thread = threading.Thread(
            target=self._run_download,
            args=(valid_url,),
            daemon=True,
        )
        self._download_thread.start()

    def _run_download(self, url: str) -> None:
        try:
            service = VideoDownloaderService(
                self.save_path,
                progress_callback=self.progress_hook,
                log_callback=self.write_log,
            )
            service.download(url)
        except FFmpegNotFoundError as exc:
            self._handle_error("FFmpeg nicht gefunden", exc, log_prefix="FFmpeg-Fehler")
        except VDownloaderError as exc:
            self._handle_error("Download-Fehler", exc)
        except Exception as exc:  # noqa: BLE001 - final safety net for UI thread boundary
            self._handle_error("Unerwarteter Fehler", exc)
        else:
            self.write_log("Download erfolgreich!")
            self.set_status("Download abgeschlossen!")
            self.root.after(0, lambda: messagebox.showinfo("Erfolg", "Video wurde heruntergeladen!"))
        finally:
            self.set_download_enabled(True)

    def _handle_error(self, title: str, exc: Exception, *, log_prefix: str = "Fehler") -> None:
        message = str(exc)
        self.write_log(f"{log_prefix}: {message}")
        self.set_status("Download fehlgeschlagen")
        self.root.after(0, lambda: messagebox.showerror(title, message))


def main() -> None:
    root = tk.Tk()
    VDownloaderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
