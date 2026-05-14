import json
import os
import threading
import requests
import customtkinter as ctk
from tkinter import messagebox


# ── config ──────────────────────────────────────────────

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
DOWNLOADS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")


def load_api_key():
    if not os.path.exists(CONFIG_PATH):
        return ""
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("api_key", "")


def save_api_key(key):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump({"api_key": key}, f)


# ── filename utilities ──────────────────────────────────

ILLEGAL_CHARS = r'/\:*?"<>|'


def sanitize_filename(name):
    for c in ILLEGAL_CHARS:
        name = name.replace(c, "")
    return name


def generate_filenames(base_name, count):
    base = sanitize_filename(base_name)
    if "." not in base:
        base += ".jpg"
    if count <= 1:
        return [base]
    name, ext = base.rsplit(".", 1)
    return [f"{name}_{i}.{ext}" for i in range(1, count + 1)]


def parse_input_lines(text):
    lines = []
    for part in text.replace(",", "\n").splitlines():
        stripped = part.strip()
        if stripped:
            lines.append(stripped)
    return lines


# ── Unsplash API ────────────────────────────────────────

UNSPLASH_SEARCH_URL = "https://api.unsplash.com/search/photos"


def search_photos(query, per_page, api_key):
    response = requests.get(
        UNSPLASH_SEARCH_URL,
        params={"query": query, "per_page": per_page},
        headers={"Authorization": f"Client-ID {api_key}"},
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()
    return [item["urls"]["raw"] for item in data.get("results", [])]


def download_image(url, filepath):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    with open(filepath, "wb") as f:
        f.write(response.content)


# ── GUI ─────────────────────────────────────────────────

class ApiKeyDialog(ctk.CTkToplevel):
    def __init__(self, parent, on_save):
        super().__init__(parent)
        self.on_save = on_save
        self.title("API Key Required")
        self.geometry("420x200")
        self.resizable(False, False)
        self.grab_set()

        ctk.CTkLabel(
            self,
            text="Enter your Unsplash Access Key:",
            font=ctk.CTkFont(size=13),
        ).pack(pady=(20, 5))

        ctk.CTkLabel(
            self,
            text="Get one at https://unsplash.com/developers",
            font=ctk.CTkFont(size=11),
            text_color="gray",
        ).pack(pady=(0, 10))

        self.entry = ctk.CTkEntry(self, width=360, show="*")
        self.entry.pack(pady=(0, 15))

        ctk.CTkButton(self, text="Save", width=120, command=self._save).pack()

    def _save(self):
        key = self.entry.get().strip()
        if key:
            save_api_key(key)
            self.on_save(key)
            self.destroy()


class ImageDownloaderApp:
    def __init__(self):
        self.window = ctk.CTk()
        self.window.title("Image Downloader")
        self.window.geometry("500x460")
        self.window.resizable(False, False)

        self.api_key = load_api_key()
        self.setup_ui()

        if not self.api_key:
            self.window.after(100, self._show_api_key_dialog)

    def _show_api_key_dialog(self):
        ApiKeyDialog(self.window, on_save=self._on_api_key_saved)

    def _on_api_key_saved(self, key):
        self.api_key = key

    def setup_ui(self):
        ctk.CTkLabel(
            self.window,
            text="Image Downloader",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).pack(pady=(15, 10))

        ctk.CTkLabel(self.window, text="Search Names (one per line):").pack(anchor="w", padx=30)
        self.names_text = ctk.CTkTextbox(self.window, height=80, width=440)
        self.names_text.pack(padx=30, pady=(2, 10))

        ctk.CTkLabel(self.window, text="Filenames (one per line):").pack(anchor="w", padx=30)
        self.filenames_text = ctk.CTkTextbox(self.window, height=80, width=440)
        self.filenames_text.pack(padx=30, pady=(2, 10))

        count_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        count_frame.pack(pady=(5, 10))
        ctk.CTkLabel(count_frame, text="Images per name:").pack(side="left", padx=(0, 8))
        self.count_var = ctk.StringVar(value="1")
        ctk.CTkOptionMenu(
            count_frame,
            values=[str(i) for i in range(1, 11)],
            variable=self.count_var,
            width=60,
        ).pack(side="left")

        self.download_btn = ctk.CTkButton(
            self.window,
            text="Download",
            width=200,
            height=36,
            command=self.start_download,
        )
        self.download_btn.pack(pady=(5, 10))

        self.progress = ctk.CTkProgressBar(self.window, width=440)
        self.progress.set(0)
        self.progress.pack(pady=(5, 5))

        self.status_label = ctk.CTkLabel(
            self.window,
            text="Ready",
            font=ctk.CTkFont(size=11),
            text_color="gray",
        )
        self.status_label.pack()

        ctk.CTkLabel(
            self.window,
            text=f"Save path: {DOWNLOADS_DIR}",
            font=ctk.CTkFont(size=10),
            text_color="gray",
        ).pack(pady=(5, 0))

    def set_status(self, text):
        self.window.after(0, lambda: self.status_label.configure(text=text))

    def set_progress(self, value):
        self.window.after(0, lambda: self.progress.set(value))

    def enable_ui(self, enabled):
        state = "normal" if enabled else "disabled"
        self.window.after(0, lambda: self.download_btn.configure(state=state))

    def start_download(self):
        if not self.api_key:
            messagebox.showerror("Error", "API key not set. Restart the app to enter it.")
            return

        names = parse_input_lines(self.names_text.get("1.0", "end-1c"))
        filenames = parse_input_lines(self.filenames_text.get("1.0", "end-1c"))
        count = int(self.count_var.get())

        if not names:
            messagebox.showerror("Error", "Please enter at least one search name.")
            return

        if len(names) != len(filenames):
            messagebox.showerror(
                "Error",
                f"Name count ({len(names)}) does not match filename count ({len(filenames)}).",
            )
            return

        os.makedirs(DOWNLOADS_DIR, exist_ok=True)
        if not os.access(DOWNLOADS_DIR, os.W_OK):
            messagebox.showerror("Error", f"Cannot write to {DOWNLOADS_DIR}")
            return

        self.enable_ui(False)
        self.set_progress(0)
        self.set_status("Starting...")

        thread = threading.Thread(
            target=self.download_worker, args=(names, filenames, count), daemon=True
        )
        thread.start()

    def download_worker(self, names, filenames, count):
        total = len(names)
        success = 0
        skipped = 0

        for i, (name, filename_base) in enumerate(zip(names, filenames)):
            self.set_status(f"Searching: {name}")
            self.set_progress(i / total)

            try:
                urls = search_photos(name, count, self.api_key)
            except requests.HTTPError as e:
                if e.response is not None and e.response.status_code == 403:
                    self.set_status("Error: API rate limit reached. Wait and try again.")
                    self.enable_ui(True)
                    return
                self.set_status(f"Skipped '{name}': API error")
                skipped += 1
                continue
            except requests.RequestException:
                self.set_status(f"Retrying '{name}'...")
                try:
                    urls = search_photos(name, count, self.api_key)
                except requests.RequestException:
                    self.set_status(f"Skipped '{name}': network error")
                    skipped += 1
                    continue

            if not urls:
                self.set_status(f"Skipped '{name}': no results found")
                skipped += 1
                continue

            output_names = generate_filenames(filename_base, len(urls))
            for url, fname in zip(urls, output_names):
                filepath = os.path.join(DOWNLOADS_DIR, fname)
                if os.path.exists(filepath):
                    continue
                try:
                    download_image(url, filepath)
                except requests.RequestException:
                    self.set_status(f"Skipped '{fname}': download failed")
                    continue

            success += 1

        self.set_progress(1)
        self.set_status(f"Complete — {success} downloaded, {skipped} skipped")
        self.enable_ui(True)

    def run(self):
        self.window.mainloop()


# ── entry point ─────────────────────────────────────────

if __name__ == "__main__":
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")
    app = ImageDownloaderApp()
    app.run()
