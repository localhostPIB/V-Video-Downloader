import tkinter as tk
import sys
from tkinter import ttk, filedialog, messagebox
import threading
import os
import certifi
import yt_dlp

if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )

FFMPEG_PATH = os.path.join(BASE_DIR, "ffmpeg")

class VDownloader:

    def __init__(self, root):
        self.root = root
        self.root.title("V Video Downloader")
        self.root.geometry("600x420")
        self.root.resizable(False, False)

        self.save_path = os.path.join(
            os.path.expanduser("~"), "Downloads"
        )

        self.create_ui()

    def create_ui(self):

        # Titel
        title = tk.Label(
            self.root,
            text="V VIDEO DOWNLOADER",
            font=("Segoe UI", 20, "bold")
        )
        title.pack(pady=(25, 5))

        subtitle = tk.Label(
            self.root,
            text="Videos einfach herunterladen",
            font=("Segoe UI", 10)
        )
        subtitle.pack(pady=(0, 25))

        # URL
        tk.Label(
            self.root,
            text="Video-URL",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=40)

        self.url_entry = tk.Entry(
            self.root,
            font=("Segoe UI", 11),
            width=60
        )
        self.url_entry.pack(padx=40, pady=8, ipady=7)
        
        
        # STRG + V aktivieren
        self.url_entry.bind(
            "<Control-v>",
            lambda event: self.url_entry.event_generate("<<Paste>>")
        )

        # Kontextmenü für rechte Maustaste
        self.context_menu = tk.Menu(self.root, tearoff=0)

        self.context_menu.add_command(
            label="Ausschneiden",
            command=lambda: self.url_entry.event_generate("<<Cut>>")
        )

        self.context_menu.add_command(
            label="Kopieren",
            command=lambda: self.url_entry.event_generate("<<Copy>>")
        )

        self.context_menu.add_command(
            label="Einfügen",
            command=lambda: self.url_entry.event_generate("<<Paste>>")
        )

        def show_context_menu(event):
            self.url_entry.focus_set()
            self.context_menu.tk_popup(event.x_root, event.y_root)
            self.context_menu.grab_release()

        self.url_entry.bind("<Button-3>", show_context_menu)


        # Speicherort
        path_frame = tk.Frame(self.root)
        path_frame.pack(fill="x", padx=40, pady=10)

        tk.Label(
            path_frame,
            text="Speicherort:",
            font=("Segoe UI", 9, "bold")
        ).pack(side="left")

        self.path_label = tk.Label(
            path_frame,
            text=self.save_path,
            font=("Segoe UI", 8),
            fg="gray"
        )
        self.path_label.pack(side="left", padx=8)

        tk.Button(
            path_frame,
            text="Ändern",
            command=self.select_folder
        ).pack(side="right")

        # Download Button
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
            command=self.start_download
        )
        self.download_button.pack(
            fill="x", padx=40, pady=15, ipady=10
        )

        # Fortschritt
        self.progress = ttk.Progressbar(
            self.root,
            length=500,
            mode="determinate"
        )
        self.progress.pack(padx=40, pady=10)

        self.status = tk.Label(
            self.root,
            text="Bereit",
            font=("Segoe UI", 9),
            fg="gray"
        )
        self.status.pack()

        # Log
        self.log = tk.Text(
            self.root,
            height=5,
            font=("Consolas", 9),
            state="disabled"
        )
        self.log.pack(fill="both", padx=40, pady=15)

    def select_folder(self):
        folder = filedialog.askdirectory()

        if folder:
            self.save_path = folder
            self.path_label.config(text=folder)

    def write_log(self, text):
        self.root.after(0, self._write_log, text)

    def _write_log(self, text):
        self.log.config(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def progress_hook(self, data):

        if data["status"] == "downloading":
            total = data.get("total_bytes") or data.get(
                "total_bytes_estimate", 0
            )
            downloaded = data.get("downloaded_bytes", 0)

            if total:
                percent = downloaded / total * 100
                self.root.after(
                    0, self.progress.config,
                    {"value": percent}
                )

                self.root.after(
                    0,
                    self.status.config,
                    {"text": f"Download: {percent:.1f}%"}
                )

        elif data["status"] == "finished":
            self.root.after(
                0,
                self.status.config,
                {"text": "Video wird verarbeitet..."}
            )

    def start_download(self):

        url = self.url_entry.get().strip()

        if not url:
            messagebox.showwarning(
                "Fehler", "Bitte eine Video-URL eingeben."
            )
            return

        self.download_button.config(state="disabled")
        self.progress["value"] = 0
        self.write_log("Download wird gestartet...")

        threading.Thread(
            target=self.download_video,
            args=(url,),
            daemon=True
        ).start()

    def download_video(self, url):

        options = {
            "outtmpl": os.path.join(
                self.save_path, "%(title)s.%(ext)s"
            ),
            "format": "bestvideo+bestaudio/best",
            "merge_output_format": "mp4",
            "ca_certs": certifi.where(),
            "ffmpeg_location": FFMPEG_PATH,
            "progress_hooks": [self.progress_hook],
            "noplaylist": True,
        }

        try:
            with yt_dlp.YoutubeDL(options) as ydl:
                ydl.download([url])

            self.write_log("Download erfolgreich!")
            self.root.after(
                0,
                self.status.config,
                {"text": "Download abgeschlossen!"}
            )
            self.root.after(
                0,
                lambda: messagebox.showinfo(
                    "Erfolg", "Video wurde heruntergeladen!"
                )
            )

        except Exception as e:
            self.write_log(f"Fehler: {e}")
            self.root.after(
                0,
                self.status.config,
                {"text": "Download fehlgeschlagen"}
            )
            self.root.after(
                0,
                lambda: messagebox.showerror("Download-Fehler", str(e))
            )

        finally:
            self.root.after(
                0,
                lambda: self.download_button.config(state="normal")
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = VDownloader(root)
    root.mainloop()
