# Image Downloader

A simple GUI tool that downloads images from Unsplash in batch. Paste a list of search names and filenames, click Download, done.

<img width="506" height="487" alt="image" src="https://github.com/user-attachments/assets/5f05a311-9659-4753-8f96-32550775d56d" />
<br>
<img width="323" height="133" alt="image" src="https://github.com/user-attachments/assets/8b33bdb4-b282-418a-9604-4502cc5e21ef" />

## Features

- **Batch download** — paste multiple search names (one per line, or comma-separated)
- **Unsplash API** — high-quality, royalty-free images
- **Configurable count** — 1 to 10 images per search term
- **Custom filenames** — each search term maps to a filename you specify
- **Auto-numbering** — `cat.jpg` becomes `cat_1.jpg`, `cat_2.jpg` when count > 1
- **No dependencies** — download the `.exe`, double-click, and go

## Quick Start

### Option 1: Portable Executable (Windows)

1. Download `ImageDownloader.exe` from [Releases](https://github.com/qingzhizhu517-rgb/image-downloader/releases)
2. Get a free Unsplash Access Key at [unsplash.com/developers](https://unsplash.com/developers)
3. Double-click `ImageDownloader.exe`
4. Enter your Access Key on first launch (saved automatically)
5. Paste search names and filenames, click Download

### Option 2: Run from Source

```bash
git clone https://github.com/qingzhizhu517-rgb/image-downloader.git
cd tools
pip install -r requirements.txt
python image_downloader.py
```

## Usage

| Field | Description | Example |
|---|---|---|
| Search Names | One per line, or comma-separated | `cat, dog, rabbit` |
| Filenames | One per line, matching names | `cat.jpg, dog.jpg, rabbit.jpg` |
| Images per name | How many images per search term | `3` |

Images are saved to the `downloads/` folder next to the application.

## Build from Source

```bash
pip install pyinstaller
pyinstaller --onefile --noconsole --name ImageDownloader image_downloader.py
# Output: dist/ImageDownloader.exe
```

## Tech Stack

- Python 3.10+
- [customtkinter](https://github.com/TomSchimansky/CustomTkinter) — modern GUI
- [Unsplash API](https://unsplash.com/developers) — image search
- [requests](https://github.com/psf/requests) — HTTP client
- [PyInstaller](https://pyinstaller.org) — packaging

## License

MIT
