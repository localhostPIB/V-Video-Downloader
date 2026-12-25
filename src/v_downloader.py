"""Tkinter UI for the V Video Downloader."""

from __future__ import annotations

import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Any

if __package__:
    from . import constants, i18n
    from .config import AppConfig, validate_download_dir
    from .downloader import VideoDownloaderService
    from .errors import (
        DownloadDirectoryError,
        FFmpegNotFoundError,
        InvalidURLError,
        VDownloaderError,
    )
else:
    import constants
    import i18n
    from config import AppConfig, validate_download_dir
    from downloader import VideoDownloaderService
    from errors import (
        DownloadDirectoryError,
        FFmpegNotFoundError,
        InvalidURLError,
        VDownloaderError,
    )


class VDownloaderApp:
    """Main application window of the video downloader.

    Attributes:
        root (tk.Tk): Root widget that hosts the application.
        config (AppConfig): Title, geometry, and default download path.
        save_path (str): Currently selected download directory.
        language_combo (ttk.Combobox): Widget for switching the UI language.

    """

    def __init__(self, root: tk.Tk, config: AppConfig | None = None) -> None:
        """Create the window and build all of its widgets.

        Args:
            root (tk.Tk): Root widget to attach the UI to.
            config (AppConfig | None): UI configuration. A default
                configuration is used when omitted.

        """
        self.root = root
        self.config = config or AppConfig()
        self.save_path = self._init_save_path(self.config.default_download_dir)
        self._download_thread: threading.Thread | None = None
        self._download_active = False
        self._status_key: str = constants.STATUS_READY
        self._status_kwargs: dict[str, object] = {}
        self._language_labels = i18n.get_language_labels()
        self._language_codes = {
            label: code for code, label in self._language_labels.items()
        }

        self._configure_window()
        self._build_ui()

    def _init_save_path(self, default_path: str) -> str:
        """Determine the initial download directory.

        Args:
            default_path (str): Preferred directory from the configuration.

        Returns:
            str: The validated preferred directory, or the user's home
            directory if validation fails.

        """
        try:
            return validate_download_dir(default_path)
        except DownloadDirectoryError:
            return os.path.expanduser("~")

    def _configure_window(self) -> None:
        """Apply title, geometry, and resize rules to the root window."""
        self.root.title(self.config.app_title)
        self.root.geometry(self.config.window_size)
        self.root.resizable(False, False)

    def _build_ui(self) -> None:
        """Create and pack all widgets of the main window."""
        self.title_label = tk.Label(
            self.root,
            text=i18n.translate(constants.APP_HEADING),
            font=constants.FONT_TITLE,
        )
        self.title_label.pack(pady=(25, 5))

        self.subtitle_label = tk.Label(
            self.root,
            text=i18n.translate(constants.APP_SUBTITLE),
            font=constants.FONT_SUBTITLE,
        )
        self.subtitle_label.pack(pady=(0, 10))

        language_frame = tk.Frame(self.root)
        language_frame.pack(anchor="e", padx=40, pady=(0, 10))
        self.language_label = tk.Label(
            language_frame,
            text=i18n.translate(constants.LABEL_LANGUAGE),
            font=constants.FONT_PATH_VALUE,
        )
        self.language_label.pack(side="left", padx=(0, 8))
        self.language_combo = ttk.Combobox(
            language_frame,
            values=[
                self._language_labels[code]
                for code in i18n.get_supported_languages()
            ],
            state="readonly",
            width=10,
        )
        self.language_combo.set(
            self._language_labels[i18n.get_current_language()]
        )
        self.language_combo.bind(
            constants.EVENT_COMBOBOX_SELECTED, self._on_language_selected
        )
        self.language_combo.pack(side="left")

        self.url_label = tk.Label(
            self.root,
            text=i18n.translate(constants.LABEL_VIDEO_URL),
            font=constants.FONT_FIELD_LABEL,
        )
        self.url_label.pack(anchor="w", padx=40)

        self.url_entry = tk.Entry(
            self.root, font=constants.FONT_ENTRY, width=60
        )
        self.url_entry.pack(padx=40, pady=8, ipady=7)
        self._build_context_menu()

        path_frame = tk.Frame(self.root)
        path_frame.pack(fill="x", padx=40, pady=10)

        self.save_path_label = tk.Label(
            path_frame,
            text=i18n.translate(constants.LABEL_SAVE_PATH),
            font=constants.FONT_PATH_LABEL,
        )
        self.save_path_label.pack(side="left")
        self.path_label = tk.Label(
            path_frame,
            text=self.save_path,
            font=constants.FONT_PATH_VALUE,
            fg=constants.COLOR_GRAY,
        )
        self.path_label.pack(side="left", padx=8)
        self.change_folder_button = tk.Button(
            path_frame,
            text=i18n.translate(constants.BUTTON_CHANGE_FOLDER),
            command=self.select_folder,
        )
        self.change_folder_button.pack(side="right")
        self._change_folder_default_bg = self.change_folder_button.cget("bg")
        self._change_folder_default_active_bg = (
            self.change_folder_button.cget("activebackground")
        )

        self.download_button = tk.Button(
            self.root,
            text=i18n.translate(constants.BUTTON_START_DOWNLOAD),
            font=constants.FONT_DOWNLOAD_BUTTON,
            bg=constants.COLOR_PRIMARY,
            fg=constants.COLOR_WHITE,
            activebackground=constants.COLOR_PRIMARY_ACTIVE,
            activeforeground=constants.COLOR_WHITE,
            relief=constants.BUTTON_RELIEF,
            cursor=constants.BUTTON_CURSOR,
            command=self.start_download,
        )
        self.download_button.pack(fill="x", padx=40, pady=15, ipady=10)

        self.progress = ttk.Progressbar(
            self.root, length=500, mode="determinate"
        )
        self.progress.pack(padx=40, pady=10)

        self.status_label = tk.Label(
            self.root,
            text=i18n.translate(constants.STATUS_READY),
            font=constants.FONT_STATUS,
            fg=constants.COLOR_GRAY,
        )
        self.status_label.pack()

        self.log_label = tk.Label(
            self.root,
            text=i18n.translate(constants.LABEL_LOG),
            font=constants.FONT_FIELD_LABEL,
        )
        self.log_label.pack(anchor="w", padx=40, pady=(10, 0))

        self.log_text = tk.Text(
            self.root, height=10, font=constants.FONT_LOG, state="disabled"
        )
        self._set_log_active(False)
        self.log_text.pack(fill="both", padx=40, pady=(5, 15))

    def _build_context_menu(self) -> None:
        """Attach a cut/copy/paste menu to the URL entry."""
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(
            label=i18n.translate(constants.MENU_CUT),
            command=lambda: self.url_entry.event_generate(constants.EVENT_CUT),
        )
        self.context_menu.add_command(
            label=i18n.translate(constants.MENU_COPY),
            command=lambda: self.url_entry.event_generate(
                constants.EVENT_COPY
            ),
        )
        self.context_menu.add_command(
            label=i18n.translate(constants.MENU_PASTE),
            command=lambda: self.url_entry.event_generate(
                constants.EVENT_PASTE
            ),
        )

        def show_context_menu(event: tk.Event) -> None:
            """Open the context menu at the pointer position.

            Args:
                event (tk.Event): Right-click event carrying the screen
                    coordinates of the pointer.

            """
            self.url_entry.focus_set()
            self.context_menu.tk_popup(event.x_root, event.y_root)
            self.context_menu.grab_release()

        self.url_entry.bind(constants.BIND_RIGHT_CLICK, show_context_menu)

    def _on_language_selected(self, _event: tk.Event) -> None:
        """Handle a selection in the language combo box.

        Args:
            _event (tk.Event): Tkinter selection event; it is unused.

        """
        label = self.language_combo.get()
        language = self._language_codes.get(label)
        if language is None:
            return
        self.change_language(language)

    def change_language(self, language: str) -> None:
        """Switch the UI language and persist the choice.

        Args:
            language (str): Supported language code to activate.

        Raises:
            ValueError: If ``language`` is not supported.

        """
        if language not in constants.SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported language: {language}")
        if self._download_active:
            return
        active = i18n.set_language(language)
        try:
            i18n.save_language_setting(active)
        except OSError:
            self.write_log(i18n.translate(constants.ERROR_SAVE_SETTINGS))
        self.language_combo.set(self._language_labels[active])
        self._update_translations()

    def _update_translations(self) -> None:
        """Refresh all static texts after a language change."""
        self.title_label.config(text=i18n.translate(constants.APP_HEADING))
        self.subtitle_label.config(text=i18n.translate(constants.APP_SUBTITLE))
        self.language_label.config(
            text=i18n.translate(constants.LABEL_LANGUAGE)
        )
        self.url_label.config(text=i18n.translate(constants.LABEL_VIDEO_URL))
        self.save_path_label.config(
            text=i18n.translate(constants.LABEL_SAVE_PATH)
        )
        self.change_folder_button.config(
            text=i18n.translate(constants.BUTTON_CHANGE_FOLDER)
        )
        self.download_button.config(
            text=i18n.translate(constants.BUTTON_START_DOWNLOAD)
        )
        self.log_label.config(text=i18n.translate(constants.LABEL_LOG))
        self.context_menu.entryconfig(
            0, label=i18n.translate(constants.MENU_CUT)
        )
        self.context_menu.entryconfig(
            1, label=i18n.translate(constants.MENU_COPY)
        )
        self.context_menu.entryconfig(
            2, label=i18n.translate(constants.MENU_PASTE)
        )
        self.set_status_key(self._status_key, **self._status_kwargs)

    def select_folder(self) -> None:
        """Prompt for a folder and update the selected download path.

        Cancelled or invalid selections leave the current path unchanged.
        """
        folder = filedialog.askdirectory()
        if not folder:
            return
        try:
            self.save_path = validate_download_dir(folder)
        except DownloadDirectoryError as exc:
            messagebox.showerror(
                i18n.translate(constants.DIALOG_INVALID_FOLDER_TITLE), str(exc)
            )
            return
        self.path_label.config(text=self.save_path)

    def write_log(self, text: str) -> None:
        """Schedule a log line to be appended on the UI thread.

        Args:
            text (str): Message to append to the log widget.

        """
        self.root.after(0, self._write_log, text)

    def _set_log_active(self, active: bool) -> None:
        """Switch the read-only log box between greyed-out and active colors.

        Args:
            active (bool): True shows the active look, False greys it out.

        """
        bg = (
            constants.COLOR_WHITE
            if active
            else constants.COLOR_LOG_INACTIVE_BG
        )
        fg = constants.COLOR_BLACK if active else constants.COLOR_GRAY
        self.log_text.config(
            state="disabled", bg=bg, fg=fg
        )

    def _write_log(self, text: str) -> None:
        """Append a line to the log widget and scroll to the end.

        Args:
            text (str): Message to append.

        """
        self._set_log_active(True)
        self.log_text.config(state="normal")
        self.log_text.insert("end", text + "\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    def set_status(self, text: str) -> None:
        """Schedule a status-label update on the UI thread.

        Args:
            text (str): New text for the status label.

        """
        self.root.after(0, lambda: self.status_label.config(text=text))

    def set_status_key(self, key: str, **values: object) -> None:
        """Store and display a translated status message.

        Args:
            key (str): Translation key for the status text.
            **values (object): Values for placeholders in the text.

        """
        self._status_key = key
        self._status_kwargs = values
        self.set_status(i18n.translate(key, **values))

    def set_progress(self, value: float) -> None:
        """Schedule a progress-bar update on the UI thread.

        Args:
            value (float): Progress percentage between 0 and 100.

        """
        self.root.after(0, lambda: self.progress.config(value=value))

    def set_download_enabled(self, enabled: bool) -> None:
        """Schedule control states on the UI thread.

        Args:
            enabled (bool): True enables the controls, False disables them.

        """
        self.root.after(0, lambda: self._apply_controls_enabled(enabled))

    def _apply_controls_enabled(self, enabled: bool) -> None:
        """Enable or disable download-related controls.

        Args:
            enabled (bool): True enables the controls, False disables them.

        """
        self.language_combo.config(
            state="readonly" if enabled else "disabled"
        )
        state = "normal" if enabled else "disabled"
        self.url_entry.config(state=state)

        if enabled:
            download_bg = constants.COLOR_PRIMARY
            download_fg = constants.COLOR_WHITE
            download_active_bg = constants.COLOR_PRIMARY_ACTIVE
            download_active_fg = constants.COLOR_WHITE
            folder_bg = self._change_folder_default_bg
            folder_active_bg = self._change_folder_default_active_bg
        else:
            download_bg = constants.COLOR_GRAY
            download_fg = constants.COLOR_WHITE
            download_active_bg = constants.COLOR_GRAY
            download_active_fg = constants.COLOR_WHITE
            folder_bg = constants.COLOR_GRAY
            folder_active_bg = constants.COLOR_GRAY

        self.download_button.config(
            state=state,
            bg=download_bg,
            fg=download_fg,
            activebackground=download_active_bg,
            activeforeground=download_active_fg,
            disabledforeground=constants.COLOR_WHITE,
        )
        self.change_folder_button.config(
            state=state,
            bg=folder_bg,
            activebackground=folder_active_bg,
        )

    def progress_hook(self, data: dict[str, Any]) -> None:
        """Translate a yt-dlp progress event into UI updates.

        Args:
            data (dict[str, Any]): Progress payload from yt-dlp. Relevant
                keys are ``status``, ``total_bytes``,
                ``total_bytes_estimate``, and ``downloaded_bytes``.

        """
        status = data.get(constants.PROGRESS_KEY_STATUS)
        if status == constants.PROGRESS_STATUS_DOWNLOADING:
            total = (
                data.get(constants.PROGRESS_KEY_TOTAL_BYTES)
                or data.get(constants.PROGRESS_KEY_TOTAL_BYTES_ESTIMATE)
                or 0
            )
            downloaded = data.get(constants.PROGRESS_KEY_DOWNLOADED_BYTES, 0)
            if total:
                percent = (downloaded / total) * 100
                self.set_progress(percent)
                self.set_status_key(
                    constants.STATUS_DOWNLOAD_PROGRESS, percent=percent
                )
        elif status == constants.PROGRESS_STATUS_FINISHED:
            self.set_status_key(constants.STATUS_PROCESSING)

    def start_download(self) -> None:
        """Validate the input and start the download in a worker thread.

        Invalid input is reported in a message box without starting a
        thread.
        """
        url = self.url_entry.get().strip()
        try:
            valid_url = VideoDownloaderService.validate_url(url)
            self.save_path = validate_download_dir(self.save_path)
        except (InvalidURLError, DownloadDirectoryError) as exc:
            messagebox.showwarning(
                i18n.translate(constants.DIALOG_INPUT_ERROR_TITLE), str(exc)
            )
            return

        self._download_active = True
        self.set_download_enabled(False)
        self.set_progress(0)
        self.set_status_key(constants.STATUS_PREPARING)
        self.write_log(i18n.translate(constants.LOG_DOWNLOAD_STARTED))

        self._download_thread = threading.Thread(
            target=self._run_download,
            args=(valid_url,),
            daemon=True,
        )
        self._download_thread.start()

    def _run_download(self, url: str) -> None:
        """Run the download service and report its outcome in the UI.

        Args:
            url (str): Validated video URL to download.

        """
        try:
            service = VideoDownloaderService(
                self.save_path,
                progress_callback=self.progress_hook,
                log_callback=self.write_log,
            )
            service.download(url)
        except FFmpegNotFoundError as exc:
            self._handle_error(
                constants.DIALOG_FFMPEG_ERROR_TITLE,
                exc,
                log_prefix_key=constants.LOG_PREFIX_FFMPEG,
            )
        except VDownloaderError as exc:
            self._handle_error(constants.DIALOG_DOWNLOAD_ERROR_TITLE, exc)
        except Exception as exc:  # noqa: BLE001 - safety net at UI boundary
            self._handle_error(constants.DIALOG_UNEXPECTED_ERROR_TITLE, exc)
        else:
            self.write_log(i18n.translate(constants.LOG_DOWNLOAD_SUCCESS))
            self.set_status_key(constants.STATUS_DOWNLOAD_COMPLETE)
            self.root.after(
                0,
                lambda: messagebox.showinfo(
                    i18n.translate(constants.DIALOG_SUCCESS_TITLE),
                    i18n.translate(constants.DIALOG_SUCCESS_MESSAGE),
                ),
            )
        finally:
            self._download_active = False
            self.set_download_enabled(True)

    def _handle_error(
        self,
        title_key: str,
        exc: Exception,
        *,
        log_prefix_key: str = constants.LOG_PREFIX_ERROR,
    ) -> None:
        """Report an error through the log, status label, and dialog.

        Args:
            title_key (str): Translation key for the dialog title.
            exc (Exception): Error whose message will be displayed.
            log_prefix_key (str): Translation key for the log prefix.

        """
        title = i18n.translate(title_key)
        log_prefix = i18n.translate(log_prefix_key)
        message = str(exc)
        self.write_log(f"{log_prefix}: {message}")
        self.set_status_key(constants.STATUS_DOWNLOAD_FAILED)
        self.root.after(0, lambda: messagebox.showerror(title, message))


def main() -> None:
    """Initialize localization, create the root window, and run the loop."""
    i18n.initialize_language()
    root = tk.Tk()
    VDownloaderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
