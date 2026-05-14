# Image Downloader Tool — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a GUI desktop tool that downloads images from Unsplash based on user-provided search names and filenames in batch.

**Architecture:** Single-file Python app (`image_downloader.py`) using customtkinter for the GUI. Utility functions for filename handling, config management for API key persistence, and a threaded download worker to keep the UI responsive. Tests live in `tests/test_image_downloader.py`.

**Tech Stack:** Python 3.10+, customtkinter, requests, Pillow

---

### Task 1: Project Setup

**Files:**
- Create: `requirements.txt`
- Create: `tests/__init__.py` (empty)
- Create: `tests/test_image_downloader.py` (test skeleton)

- [ ] **Step 1: Create requirements.txt**

```text
customtkinter>=5.2.0
requests>=2.31.0
Pillow>=10.0.0
```

- [ ] **Step 2: Install dependencies**

Run: `pip install -r requirements.txt`
Expected: All three packages install without errors.

- [ ] **Step 3: Create test file skeleton**

Create `tests/__init__.py` (empty file).

Create `tests/test_image_downloader.py`:

```python
"""Tests for image downloader utility functions."""

import pytest
```

Run: `pytest tests/ -v`
Expected: "no tests ran" (pytest discovers the file but finds no tests).

- [ ] **Step 4: Commit**

```bash
git add requirements.txt tests/
git commit -m "chore: add project dependencies and test skeleton"
```

---

### Task 2: Config Management (TDD)

**Files:**
- Modify: `tests/test_image_downloader.py`
- Create: `image_downloader.py`

- [ ] **Step 1: Write the failing test**

Add to `tests/test_image_downloader.py`:

```python
import json
import os
import pytest
from image_downloader import load_api_key, save_api_key, CONFIG_PATH


@pytest.fixture
def clean_config():
    """Remove config.json before and after test."""
    if os.path.exists(CONFIG_PATH):
        os.remove(CONFIG_PATH)
    yield
    if os.path.exists(CONFIG_PATH):
        os.remove(CONFIG_PATH)


def test_save_and_load_api_key(clean_config):
    save_api_key("test-key-123")
    assert load_api_key() == "test-key-123"


def test_load_api_key_no_file(clean_config):
    assert load_api_key() == ""


def test_save_overwrites_existing(clean_config):
    save_api_key("first-key")
    save_api_key("second-key")
    assert load_api_key() == "second-key"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_image_downloader.py -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'image_downloader'"

- [ ] **Step 3: Write minimal implementation**

Create `image_downloader.py`:

```python
import json
import os

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")


def load_api_key():
    if not os.path.exists(CONFIG_PATH):
        return ""
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("api_key", "")


def save_api_key(key):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump({"api_key": key}, f)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_image_downloader.py -v`
Expected: 3 PASS

- [ ] **Step 5: Commit**

```bash
git add image_downloader.py tests/test_image_downloader.py
git commit -m "feat: add config management for API key storage"
```

---

### Task 3: Filename Utilities (TDD)

**Files:**
- Modify: `tests/test_image_downloader.py`
- Modify: `image_downloader.py`

- [ ] **Step 1: Write the failing tests**

Append to `tests/test_image_downloader.py`:

```python
from image_downloader import sanitize_filename, generate_filenames, parse_input_lines


def test_sanitize_removes_illegal_chars():
    assert sanitize_filename('file:name.jpg') == 'filename.jpg'
    assert sanitize_filename('a/b\\c*d?e"f<g>h|i') == 'abcdefghi'


def test_sanitize_no_illegal_chars():
    assert sanitize_filename('cat.jpg') == 'cat.jpg'


def test_generate_single_filename_no_extension():
    result = generate_filenames('cat', 1)
    assert result == ['cat.jpg']


def test_generate_single_filename_with_extension():
    result = generate_filenames('cat.png', 1)
    assert result == ['cat.png']


def test_generate_multiple_filenames():
    result = generate_filenames('cat.jpg', 3)
    assert result == ['cat_1.jpg', 'cat_2.jpg', 'cat_3.jpg']


def test_generate_multiple_no_extension():
    result = generate_filenames('dog', 2)
    assert result == ['dog_1.jpg', 'dog_2.jpg']


def test_generate_filenames_sanitizes_input():
    result = generate_filenames('a:b*c.jpg', 1)
    assert result == ['abc.jpg']


def test_parse_input_lines_basic():
    assert parse_input_lines('cat\ndog\nrabbit') == ['cat', 'dog', 'rabbit']


def test_parse_input_lines_skips_empty():
    assert parse_input_lines('cat\n\n\ndog\n\n') == ['cat', 'dog']


def test_parse_input_lines_strips_whitespace():
    assert parse_input_lines('  cat  \n  dog  ') == ['cat', 'dog']


def test_parse_input_lines_comma_separated():
    assert parse_input_lines('cat,dog,rabbit') == ['cat', 'dog', 'rabbit']


def test_parse_input_lines_comma_with_spaces():
    assert parse_input_lines('cat, dog, rabbit') == ['cat', 'dog', 'rabbit']


def test_parse_input_lines_mixed_separators():
    text = 'cat, dog\nrabbit\nbird, fish'
    result = parse_input_lines(text)
    assert result == ['cat', 'dog', 'rabbit', 'bird', 'fish']
```

- [ ] **Step 2: Run test to verify they fail**

Run: `pytest tests/test_image_downloader.py -v`
Expected: FAIL with "ImportError" for the new functions.

- [ ] **Step 3: Write minimal implementation**

Append to `image_downloader.py`:

```python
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
```

- [ ] **Step 4: Run test to verify they pass**

Run: `pytest tests/test_image_downloader.py -v`
Expected: 16 PASS (3 config + 13 filename)

- [ ] **Step 5: Commit**

```bash
git add image_downloader.py tests/test_image_downloader.py
git commit -m "feat: add filename sanitization and input parsing utilities"
```

---

### Task 4: Unsplash API Client (TDD)

**Files:**
- Modify: `tests/test_image_downloader.py`
- Modify: `image_downloader.py`

- [ ] **Step 1: Write the failing tests**

Append to `tests/test_image_downloader.py`:

```python
from unittest.mock import patch, MagicMock
from image_downloader import search_photos, download_image


class TestSearchPhotos:
    def test_returns_urls(self):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "results": [
                {"urls": {"raw": "https://example.com/img1.jpg"}},
                {"urls": {"raw": "https://example.com/img2.jpg"}},
            ]
        }
        with patch("image_downloader.requests.get", return_value=mock_response) as mock_get:
            urls = search_photos("cat", 2, "fake-key")

        assert urls == [
            "https://example.com/img1.jpg",
            "https://example.com/img2.jpg",
        ]
        mock_get.assert_called_once_with(
            "https://api.unsplash.com/search/photos",
            params={"query": "cat", "per_page": 2},
            headers={"Authorization": "Client-ID fake-key"},
            timeout=10,
        )

    def test_returns_empty_list_for_no_results(self):
        mock_response = MagicMock()
        mock_response.json.return_value = {"results": []}
        with patch("image_downloader.requests.get", return_value=mock_response):
            urls = search_photos("xyznonexistent123", 1, "fake-key")

        assert urls == []

    def test_raises_on_http_error(self):
        import requests as rq

        with patch("image_downloader.requests.get", side_effect=rq.HTTPError("403")):
            with pytest.raises(rq.HTTPError):
                search_photos("cat", 1, "bad-key")


class TestDownloadImage:
    @patch("image_downloader.requests.get")
    def test_saves_image_file(self, mock_get, tmp_path):
        mock_response = MagicMock()
        mock_response.content = b"fake-image-bytes"
        mock_get.return_value = mock_response

        filepath = tmp_path / "test.jpg"
        download_image("https://example.com/img.jpg", str(filepath))

        assert filepath.exists()
        assert filepath.read_bytes() == b"fake-image-bytes"

    @patch("image_downloader.requests.get")
    def test_raises_on_http_error(self, mock_get, tmp_path):
        import requests as rq

        mock_get.side_effect = rq.HTTPError("404")

        with pytest.raises(rq.HTTPError):
            download_image("https://example.com/missing.jpg", str(tmp_path / "out.jpg"))
```

- [ ] **Step 2: Run test to verify they fail**

Run: `pytest tests/test_image_downloader.py -v`
Expected: FAIL with "ImportError" for `search_photos` and `download_image`.

- [ ] **Step 3: Write minimal implementation**

Append to `image_downloader.py`:

```python
import requests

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
```

- [ ] **Step 4: Run test to verify they pass**

Run: `pytest tests/test_image_downloader.py -v`
Expected: 21 PASS (16 prior + 5 new)

- [ ] **Step 5: Commit**

```bash
git add image_downloader.py tests/test_image_downloader.py
git commit -m "feat: add Unsplash API search and image download functions"
```

---

### Task 5: GUI Application

**Files:**
- Modify: `image_downloader.py`

- [ ] **Step 1: Add GUI code to image_downloader.py**

Replace the entire content of `image_downloader.py` with the full application (all utility functions are preserved and the GUI class is added at the bottom):

```python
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
        # Title
        ctk.CTkLabel(
            self.window,
            text="Image Downloader",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).pack(pady=(15, 10))

        # Search names
        ctk.CTkLabel(self.window, text="Search Names (one per line):").pack(anchor="w", padx=30)
        self.names_text = ctk.CTkTextbox(self.window, height=80, width=440)
        self.names_text.pack(padx=30, pady=(2, 10))

        # Filenames
        ctk.CTkLabel(self.window, text="Filenames (one per line):").pack(anchor="w", padx=30)
        self.filenames_text = ctk.CTkTextbox(self.window, height=80, width=440)
        self.filenames_text.pack(padx=30, pady=(2, 10))

        # Count selector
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

        # Download button
        self.download_btn = ctk.CTkButton(
            self.window,
            text="Download",
            width=200,
            height=36,
            command=self.start_download,
        )
        self.download_btn.pack(pady=(5, 10))

        # Progress bar
        self.progress = ctk.CTkProgressBar(self.window, width=440)
        self.progress.set(0)
        self.progress.pack(pady=(5, 5))

        # Status label
        self.status_label = ctk.CTkLabel(
            self.window,
            text="Ready",
            font=ctk.CTkFont(size=11),
            text_color="gray",
        )
        self.status_label.pack()

        # Save path label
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
```

- [ ] **Step 2: Run existing tests to verify no regressions**

Run: `pytest tests/test_image_downloader.py -v`
Expected: 21 PASS (all utility tests still pass).

- [ ] **Step 3: Launch the app for manual smoke test**

Run: `python image_downloader.py`
Expected: Window appears with all widgets. If no `config.json`, API key dialog appears first.

Manual checks:
- Type names and filenames, click Download → progress bar updates
- Mismatched counts → error dialog
- Close and reopen → API key remembered from config.json

- [ ] **Step 4: Commit**

```bash
git add image_downloader.py
git commit -m "feat: add GUI with customtkinter and threaded download"
```

---

### Task 6: Final Verification

- [ ] **Step 1: Run full test suite**

Run: `pytest tests/ -v`
Expected: 21 PASS

- [ ] **Step 2: Verify git status is clean**

Run: `git status`
Expected: "nothing to commit, working tree clean"

- [ ] **Step 3: Final commit if any cleanups were needed**

```bash
git add -A && git commit -m "chore: final cleanup" || echo "No changes to commit"
```
