"""Tkinter UI for the V Video Downloader."""

from __future__ import annotations

import os
import sys
import threading
import tkinter as tk
from dataclasses import replace
from tkinter import filedialog, messagebox, ttk
from typing import Any
from urllib.parse import urlparse

if __package__ in (None, ""):
    # Allow direct execution: python3 src/v_downloader/__main__.py
    sys.path.insert(
        0,
        os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ),
    )

from src import constants, i18n  # noqa: E402
from src.config import (  # noqa: E402
    AppConfig,
    CookiesConfig,
    get_project_root,
    resolve_js_runtimes,
    validate_download_dir,
)
from src.downloader import (  # noqa: E402
    QualityOption,
    VideoDownloaderService,
    quality_option_label,
)
from src.errors import (  # noqa: E402
    AgeRestrictedError,
    CookiesConfigError,
    DownloadDirectoryError,
    FFmpegNotFoundError,
    FormatUnavailableError,
    InvalidURLError,
    VDownloaderError,
)


class VDownloaderApp:
    """Main application window of the video downloader.

    Attributes:
        root (tk.Tk): Root widget that hosts the application.
        config (AppConfig): Title, geometry, and default download path.
        save_path (str): Currently selected download directory.
        cookies (CookiesConfig): Active cookie authentication settings.
        language_combo (ttk.Combobox): Widget for switching the UI language.
        quality_combo (ttk.Combobox): Widget for selecting the video quality.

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
        self._quality_options: list[QualityOption] = [
            QualityOption(
                height=None, format_selector=constants.VIDEO_FORMAT
            )
        ]
        self._quality_fetch_generation = 0
        self._quality_debounce_id: str | None = None
        self._quality_fetch_active = False
        self._last_fetched_url: str | None = None
        self.cookies = CookiesConfig.from_settings()
        self._cookie_mode_keys = {
            constants.COOKIE_MODE_NONE: constants.COOKIES_MODE_NONE,
            constants.COOKIE_MODE_FILE: constants.COOKIES_MODE_FILE,
            constants.COOKIE_MODE_BROWSER: constants.COOKIES_MODE_BROWSER,
        }
        self._cookie_mode_values = {
            i18n.translate(key): mode
            for mode, key in self._cookie_mode_keys.items()
        }
        self._cookies_widgets_ready = False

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
        """Apply title, geometry, icon, and resize rules to the root window."""
        self.root.title(self.config.app_title)
        self.root.geometry(self.config.window_size)
        self.root.resizable(False, False)
        self._set_window_icon()

    def _set_window_icon(self) -> None:
        """Load the bundled icon for the window and taskbar/dock."""
        resources_dir = os.path.join(get_project_root(), "resources")
        ico_path = os.path.join(resources_dir, "icon.ico")
        png_path = os.path.join(resources_dir, "icon.png")
        try:
            if sys.platform == "win32" and os.path.isfile(ico_path):
                self.root.iconbitmap(ico_path)
            elif os.path.isfile(png_path):
                self._icon_image = tk.PhotoImage(file=png_path)
                self.root.iconphoto(True, self._icon_image)
        except tk.TclError:
            # Some Tk builds (notably older macOS) do not support iconphoto.
            pass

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
        self._bind_url_events()

        quality_frame = tk.Frame(self.root)
        quality_frame.pack(anchor="w", padx=40, pady=(0, 5))
        self.quality_label = tk.Label(
            quality_frame,
            text=i18n.translate(constants.LABEL_QUALITY),
            font=constants.FONT_PATH_LABEL,
        )
        self.quality_label.pack(side="left", padx=(0, 8))
        self.quality_combo = ttk.Combobox(
            quality_frame,
            state="disabled",
            width=32,
        )
        self._refresh_quality_display()
        self.quality_combo.pack(side="left")
        self.retry_qualities_button = tk.Button(
            quality_frame,
            text=i18n.translate(constants.BUTTON_RETRY_QUALITIES),
            command=self.retry_quality_fetch,
        )
        self.retry_qualities_button.pack(side="left", padx=(8, 0))

        self._build_cookies_row()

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

    def _cookie_mode_label(self, mode: str) -> str:
        """Return the translated label for a cookie authentication mode.

        Args:
            mode (str): Mode constant from ``constants.COOKIE_MODES``.

        Returns:
            str: Display label for the mode dropdown.

        """
        return i18n.translate(
            self._cookie_mode_keys.get(mode, constants.COOKIES_MODE_NONE)
        )

    def _cookie_mode_choices(self) -> list[str]:
        """Return the translated choices for the cookie mode dropdown.

        Returns:
            list[str]: Labels in the order of ``constants.COOKIE_MODES``.

        """
        return [self._cookie_mode_label(mode) for mode in constants.COOKIE_MODES]

    def _cookies_file_button_text(self) -> str:
        """Return a compact label for the cookies file picker button.

        Returns:
            str: Selected filename, or the translated picker prompt.

        """
        path = self.cookies.file_path.strip()
        if path:
            name = os.path.basename(os.path.expanduser(path))
            if len(name) > 20:
                name = f"{name[:17]}..."
            return name
        return i18n.translate(constants.BUTTON_SELECT_COOKIES)

    def _build_cookies_row(self) -> None:
        """Create the row for configuring age-restriction cookie login."""
        cookies_frame = tk.Frame(self.root)
        cookies_frame.pack(anchor="w", padx=40, pady=(0, 5))
        self.cookies_label = tk.Label(
            cookies_frame,
            text=i18n.translate(constants.LABEL_COOKIES),
            font=constants.FONT_PATH_LABEL,
        )
        self.cookies_label.pack(side="left", padx=(0, 8))
        self.cookies_mode_combo = ttk.Combobox(
            cookies_frame,
            values=self._cookie_mode_choices(),
            state="readonly",
            width=17,
        )
        self.cookies_mode_combo.bind(
            constants.EVENT_COMBOBOX_SELECTED, self._on_cookies_mode_selected
        )
        self.cookies_mode_combo.pack(side="left")
        self.cookies_file_button = tk.Button(
            cookies_frame,
            text=self._cookies_file_button_text(),
            cursor=constants.BUTTON_CURSOR,
            command=self.select_cookies_file,
        )
        self.cookies_browser_combo = ttk.Combobox(
            cookies_frame,
            values=list(constants.SUPPORTED_COOKIE_BROWSERS),
            state="readonly",
            width=12,
        )
        self.cookies_browser_combo.bind(
            constants.EVENT_COMBOBOX_SELECTED,
            self._on_cookies_browser_selected,
        )
        self._cookies_widgets_ready = True
        self._refresh_cookies_display()

    def _refresh_cookies_display(self) -> None:
        """Show the widgets matching the active cookie authentication mode."""
        self.cookies_mode_combo.set(self._cookie_mode_label(self.cookies.mode))
        self.cookies_browser_combo.set(self.cookies.browser)
        self.cookies_file_button.config(text=self._cookies_file_button_text())
        self.cookies_file_button.pack_forget()
        self.cookies_browser_combo.pack_forget()
        if self.cookies.mode == constants.COOKIE_MODE_FILE:
            self.cookies_file_button.pack(side="left", padx=(8, 0))
        elif self.cookies.mode == constants.COOKIE_MODE_BROWSER:
            self.cookies_browser_combo.pack(side="left", padx=(8, 0))
        self._update_cookies_state()

    def _update_cookies_state(self) -> None:
        """Enable or disable the cookie controls while a task is running."""
        if not self._cookies_widgets_ready:
            return
        locked = self._download_active or self._quality_fetch_active
        combo_state = "disabled" if locked else "readonly"
        self.cookies_mode_combo.config(state=combo_state)
        self.cookies_browser_combo.config(state=combo_state)
        self.cookies_file_button.config(
            state="disabled" if locked else "normal"
        )

    def _save_cookies_settings(self) -> None:
        """Persist the cookie configuration, logging failures."""
        try:
            self.cookies.save()
        except OSError:
            self.write_log(i18n.translate(constants.ERROR_SAVE_SETTINGS))

    def _refresh_qualities_for_cookies(self) -> None:
        """Re-detect qualities because the cookie source changed."""
        self._last_fetched_url = None
        if self.url_entry.get().strip():
            self._start_quality_fetch(force=True)

    def _on_cookies_mode_selected(self, _event: tk.Event) -> None:
        """Handle a change of the cookie authentication mode.

        Args:
            _event (tk.Event): Tkinter selection event; it is unused.

        """
        mode = self._cookie_mode_values.get(self.cookies_mode_combo.get())
        if mode is None or mode == self.cookies.mode:
            return
        self.cookies = replace(self.cookies, mode=mode)
        self._save_cookies_settings()
        self._refresh_cookies_display()
        self._refresh_qualities_for_cookies()

    def select_cookies_file(self) -> None:
        """Prompt for a cookies.txt file and persist the chosen path."""
        path = filedialog.askopenfilename(
            title=i18n.translate(constants.BUTTON_SELECT_COOKIES),
            filetypes=constants.COOKIE_FILE_DIALOG_TYPES,
        )
        if not path:
            return
        candidate = replace(self.cookies, file_path=path)
        try:
            candidate.resolve_cookie_file()
        except CookiesConfigError as exc:
            messagebox.showerror(
                i18n.translate(constants.DIALOG_COOKIES_ERROR_TITLE), str(exc)
            )
            return
        self.cookies = candidate
        self._save_cookies_settings()
        self._refresh_cookies_display()
        self._refresh_qualities_for_cookies()

    def _on_cookies_browser_selected(self, _event: tk.Event) -> None:
        """Handle a change of the browser used for cookie extraction.

        Args:
            _event (tk.Event): Tkinter selection event; it is unused.

        """
        browser = self.cookies_browser_combo.get().strip().lower()
        if not browser:
            return
        self.cookies = replace(self.cookies, browser=browser)
        self._save_cookies_settings()
        self._refresh_qualities_for_cookies()

    def _bind_url_events(self) -> None:
        """Detect URL edits and pastes to refresh available qualities."""
        self.url_entry.bind("<KeyRelease>", self._on_url_changed)
        self.url_entry.bind(constants.EVENT_PASTE, self._on_url_changed)

    def _on_url_changed(self, _event: tk.Event) -> None:
        """Debounce URL changes before fetching the quality levels.

        Args:
            _event (tk.Event): Key or paste event; it is unused.

        """
        if self._quality_debounce_id is not None:
            self.root.after_cancel(self._quality_debounce_id)
        self._quality_debounce_id = self.root.after(
            constants.QUALITY_DEBOUNCE_MS, self._start_quality_fetch
        )

    def retry_quality_fetch(self) -> None:
        """Force a new quality lookup (e.g. after configuring cookies)."""
        if self._download_active or self._quality_fetch_active:
            return
        self._start_quality_fetch(force=True)

    def _start_quality_fetch(self, *, force: bool = False) -> None:
        """Start a background quality lookup for the current URL.

        Args:
            force (bool): Skip the cached-result check when True.

        """
        self._quality_debounce_id = None
        if self._download_active or self._quality_fetch_active:
            return
        url = self.url_entry.get().strip()
        try:
            valid_url = VideoDownloaderService.validate_url(url)
        except InvalidURLError:
            self._reset_quality_options()
            return
        if not urlparse(valid_url).netloc:
            return
        if (
            not force
            and valid_url == self._last_fetched_url
            and len(self._quality_options) > 1
        ):
            return

        self._quality_fetch_generation += 1
        generation = self._quality_fetch_generation
        self._quality_fetch_active = True
        self._update_quality_state()
        self.set_status_key(constants.STATUS_FETCHING_QUALITIES)

        cookies = self.cookies
        threading.Thread(
            target=self._run_quality_fetch,
            args=(valid_url, generation, cookies),
            daemon=True,
        ).start()

    def _run_quality_fetch(
        self, url: str, generation: int, cookies: CookiesConfig
    ) -> None:
        """Fetch quality options off the UI thread.

        Args:
            url (str): Validated video URL to inspect.
            generation (int): Identifier used to discard outdated results.
            cookies (CookiesConfig): Cookie configuration snapshot to use.

        """
        try:
            options = VideoDownloaderService.fetch_quality_options(
                url, cookies=cookies, log_callback=self.write_log
            )
        except Exception as exc:  # noqa: BLE001 - log and keep auto fallback
            self.root.after(
                0,
                lambda error=exc: self._finish_quality_fetch_failure(
                    error, generation
                ),
            )
        else:
            self.root.after(
                0,
                lambda: self._apply_quality_options(
                    options, generation, url
                ),
            )

    def _apply_quality_options(
        self, options: list[QualityOption], generation: int, url: str
    ) -> None:
        """Show the fetched quality levels in the dropdown.

        Args:
            options (list[QualityOption]): Detected quality levels.
            generation (int): Identifier used to discard outdated results.
            url (str): URL the options were fetched for.

        """
        if generation != self._quality_fetch_generation:
            return
        self._quality_fetch_active = False
        if self._download_active:
            return
        previous_height = self._selected_quality().height
        self._quality_options = options
        self._last_fetched_url = url
        self._refresh_quality_display(preferred_height=previous_height)
        self.write_log(
            i18n.translate(
                constants.LOG_QUALITIES_FOUND, count=len(options) - 1
            )
        )
        self.set_status_key(constants.STATUS_READY)

    def _finish_quality_fetch_failure(
        self, exc: Exception, generation: int
    ) -> None:
        """Keep the automatic option when quality detection fails.

        Args:
            exc (Exception): Cause of the failed extraction.
            generation (int): Identifier used to discard outdated results.

        """
        if generation != self._quality_fetch_generation:
            return
        self._quality_fetch_active = False
        if self._download_active:
            return
        self._quality_options = [
            QualityOption(
                height=None, format_selector=constants.VIDEO_FORMAT
            )
        ]
        self._last_fetched_url = None
        self._refresh_quality_display()
        self.write_log(
            i18n.translate(
                constants.LOG_QUALITY_FETCH_FAILED, error=exc
            )
        )
        if not isinstance(exc, FormatUnavailableError):
            self.write_log(i18n.translate(constants.LOG_QUALITY_FALLBACK))
        self.set_status_key(constants.STATUS_READY)

    def _reset_quality_options(self) -> None:
        """Clear detected qualities when the URL is no longer usable."""
        self._quality_fetch_generation += 1
        self._quality_fetch_active = False
        self._last_fetched_url = None
        self._quality_options = [
            QualityOption(
                height=None, format_selector=constants.VIDEO_FORMAT
            )
        ]
        self._refresh_quality_display()
        self.set_status_key(constants.STATUS_READY)

    def _quality_labels(self) -> list[str]:
        """Return the translated labels of the available quality options.

        Returns:
            list[str]: Display labels for the quality dropdown.

        """
        return [
            quality_option_label(option) for option in self._quality_options
        ]

    def _selected_quality(self) -> QualityOption:
        """Return the quality option currently selected in the dropdown.

        Returns:
            QualityOption: Matching option, or the automatic default.

        """
        selected_label = self.quality_combo.get()
        for option in self._quality_options:
            if quality_option_label(option) == selected_label:
                return option
        return self._quality_options[0]

    def _refresh_quality_display(
        self, preferred_height: int | None = None
    ) -> None:
        """Update dropdown values and restore a previously chosen height.

        Args:
            preferred_height (int | None): Height to re-select if present.

        """
        labels = self._quality_labels()
        self.quality_combo.config(values=labels)
        if preferred_height is not None:
            for option in self._quality_options:
                if option.height == preferred_height:
                    self.quality_combo.set(quality_option_label(option))
                    break
            else:
                self.quality_combo.set(labels[0])
        else:
            self.quality_combo.set(labels[0])
        self._update_quality_state()

    def _update_quality_state(self) -> None:
        """Enable the quality dropdown only while idle."""
        state = (
            "disabled"
            if self._download_active or self._quality_fetch_active
            else "readonly"
        )
        self.quality_combo.config(state=state)
        if hasattr(self, "retry_qualities_button"):
            self.retry_qualities_button.config(
                state="disabled" if state == "disabled" else "normal"
            )
        self._update_cookies_state()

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
        resolve_js_runtimes.cache_clear()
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
        self.quality_label.config(text=i18n.translate(constants.LABEL_QUALITY))
        self.retry_qualities_button.config(
            text=i18n.translate(constants.BUTTON_RETRY_QUALITIES)
        )
        previous_height = self._selected_quality().height
        self._refresh_quality_display(preferred_height=previous_height)
        self._cookie_mode_values = {
            self._cookie_mode_label(mode): mode
            for mode in constants.COOKIE_MODES
        }
        self.cookies_label.config(text=i18n.translate(constants.LABEL_COOKIES))
        self.cookies_mode_combo.config(values=self._cookie_mode_choices())
        self._refresh_cookies_display()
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
        self._update_quality_state()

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
        try:
            self.cookies.yt_dlp_options()
        except CookiesConfigError as exc:
            messagebox.showerror(
                i18n.translate(constants.DIALOG_COOKIES_ERROR_TITLE), str(exc)
            )
            return

        if self._quality_debounce_id is not None:
            self.root.after_cancel(self._quality_debounce_id)
            self._quality_debounce_id = None

        format_selector = self._selected_quality().format_selector
        cookies = self.cookies
        self._download_active = True
        self.set_download_enabled(False)
        self.set_progress(0)
        self.set_status_key(constants.STATUS_PREPARING)
        self.write_log(i18n.translate(constants.LOG_DOWNLOAD_STARTED))

        self._download_thread = threading.Thread(
            target=self._run_download,
            args=(valid_url, format_selector, cookies),
            daemon=True,
        )
        self._download_thread.start()

    def _run_download(
        self,
        url: str,
        format_selector: str | None,
        cookies: CookiesConfig,
    ) -> None:
        """Run the download service and report its outcome in the UI.

        Args:
            url (str): Validated video URL to download.
            format_selector (str | None): yt-dlp format expression for the
                selected quality.
            cookies (CookiesConfig): Cookie configuration snapshot to use.

        """
        try:
            service = VideoDownloaderService(
                self.save_path,
                cookies=cookies,
                progress_callback=self.progress_hook,
                log_callback=self.write_log,
            )
            service.download(url, format_selector=format_selector)
        except AgeRestrictedError as exc:
            self._handle_error(constants.DIALOG_AGE_RESTRICTED_TITLE, exc)
        except FormatUnavailableError as exc:
            self._handle_error(constants.DIALOG_FORMAT_ERROR_TITLE, exc)
        except CookiesConfigError as exc:
            self._handle_error(constants.DIALOG_COOKIES_ERROR_TITLE, exc)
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
    from src.main import Main

    Main().run()


if __name__ == "__main__":
    main()
