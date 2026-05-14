# Image Downloader Tool — Design Spec

**Date:** 2026-05-14
**Status:** Approved

## Overview

A GUI desktop tool that downloads images from Unsplash based on user-provided search names and filenames. Users paste a list of names and corresponding filenames, configure the number of images per name, and download them all to a local folder in batch.

## Tech Stack

- **Language:** Python 3.10+
- **GUI:** customtkinter
- **HTTP:** requests
- **Image source:** Unsplash API (free tier, 50 req/hr)
- **Packaging:** PyInstaller (for standalone .exe distribution)

## File Structure

```
tools/
├── image_downloader.py    # Main application
├── config.json             # API key storage (generated at first run)
└── downloads/              # Output folder (generated)
```

## Window Layout

```
┌─────────────────────────────────────┐
│  Image Downloader                   │
├─────────────────────────────────────┤
│  Search Names (one per line):       │
│  ┌─────────────────────────────────┐│
│  │                                 ││
│  └─────────────────────────────────┘│
│                                     │
│  Filenames (one per line):          │
│  ┌─────────────────────────────────┐│
│  │                                 ││
│  └─────────────────────────────────┘│
│                                     │
│  Images per name: [ 1  ▼]           │
│                                     │
│  ┌─────────────────────────────────┐│
│  │          Download               ││
│  └─────────────────────────────────┘│
│                                     │
│  Progress: ████████░░░░░░ 60%      │
│  Status: Downloading...            │
│  Save path: ./downloads/           │
└─────────────────────────────────────┘
```

Window size: ~500×450, fixed, non-resizable.

## Data Flow

1. User pastes search names and filenames into the two text areas
2. User selects image count (1–10) from dropdown
3. Click "Download":
   - Parse names and filenames, strip whitespace, skip empty lines
   - Validate name/filename counts match — if not, show error dialog and stop
   - Ensure `./downloads/` exists — create if missing
   - For each name:
     - Call `GET https://api.unsplash.com/search/photos?query={name}&per_page={count}`
     - For each result, download the image `raw` URL
     - Save to `./downloads/{filename}` (with `_N` suffix if count > 1)
     - Update progress bar and status label
   - Show "Complete" when done

## Unsplash API

- **Auth:** Access Key in `Authorization: Client-ID {key}` header
- **Rate limit:** 50 requests/hour (free tier)
- **Search endpoint:** `https://api.unsplash.com/search/photos`
- User registers at https://unsplash.com/developers to get an Access Key
- On first launch, a dialog prompts for the key and saves it to `config.json`

## Filename Rules

- If no extension provided, append `.jpg`
- If count > 1, insert `_N` before extension: `cat.jpg` → `cat_1.jpg`, `cat_2.jpg`
- Illegal characters (`/\:*?"<>|`) are stripped automatically
- If file already exists, skip with a status message

## Error Handling

| Scenario | Behavior |
|----------|----------|
| Name/filename count mismatch | Error dialog, stop |
| Empty name line | Skip |
| No results from Unsplash | Skip, status message |
| API rate limit hit | Stop, show message to wait |
| Network timeout (10s) | Retry once, then skip |
| Invalid filename characters | Auto-clean |
| File already exists | Skip, status message |
| `./downloads/` not writable | Error dialog |

## Testing

- Unit tests for name/filename parsing and filename sanitization
- Manual testing for GUI and API integration
