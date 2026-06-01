# NovaFetch Video Downloader

A modern, feature-rich desktop application for downloading videos from YouTube and 1000+ other websites. Built with Python and PySide6 (Qt), it provides a sleek dark-themed GUI with advanced download management.

## Features

- **High-Speed Downloads** — Uses yt-dlp with concurrent fragment downloading (8 threads) for maximum speed
- **Batch Queue Management** — Add multiple videos/channels to queue; downloads process sequentially with real-time progress
- **YouTube Channel & Playlist Support** — Paste a channel link and select specific videos to download; auto-detects both long videos and Shorts
- **Quality Selection** — Choose from 144p, 360p, 480p, 720p, 1080p, 4K, or Best Available
- **Audio Extraction** — Download as MP3 (audio-only mode)
- **Format Options** — MP4, MKV, or MP3 output
- **Size Estimation** — Shows total space required before downloading a batch
- **Download History** — SQLite-based history with title, URL, quality, date, and file path
- **Clipboard Integration** — One-click paste from clipboard
- **Dark Modern UI** — Custom-styled dark theme with cyan accents
- **FFmpeg Detection** — Auto-detects FFmpeg for best-quality video+audio merging
- **Real-Time Progress** — Speed (MB/s), ETA, percentage, and batch progress indicators
- **Cancel Support** — Cancel current download and clear the queue

## Screenshots

*(Screenshots coming soon)*

## Requirements

- **Python** 3.8+
- **FFmpeg** (optional but recommended for best quality — install and add to PATH)

## Installation

1. **Clone or download** this repository:
   ```bash
   git clone https://github.com/yourusername/novafetch-video-downloader.git
   cd novafetch-video-downloader
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **(Optional) Install FFmpeg**:
   - Download from [ffmpeg.org](https://ffmpeg.org/download.html)
   - Add the `bin` folder to your system PATH
   - The app will detect it automatically for best-quality downloads

4. **Run the application**:
   ```bash
   python main.py
   ```

## Usage

1. **Paste a link** — Copy a video, channel, or playlist URL and click "Paste" (or paste manually)
2. **Analyze** — Click "Analyze Link" to fetch metadata (for channels/playlists, a selection dialog appears)
3. **Configure** — Select quality (144p–4K) and format (MP4, MKV, MP3)
4. **Download** — Click "Download Now" or for multi-video batches, confirm in the size estimation dialog
5. **Monitor** — Watch real-time progress, speed, and ETA in the progress panel
6. **History** — Switch to the History tab to view past downloads

### YouTube Channel Downloads

When you paste a YouTube channel URL (e.g., `https://youtube.com/@ChannelName`), the app automatically:
- Fetches both Videos and Shorts tabs
- Opens a selection dialog with thumbnails, titles, and video type
- Lets you filter by "Select All", "Videos Only", or "Shorts Only"
- Shows total size estimate before downloading

## Project Structure

```
novafetch-video-downloader/
├── main.py                      # Entry point (run this)
├── app/
│   ├── main.py                  # Application bootstrap & QApplication setup
│   ├── core/
│   │   ├── downloader.py        # Download engine: InfoWorker, SizeWorker, DownloadWorker
│   │   ├── queue_manager.py     # Sequential download queue management
│   │   └── ffmpeg.py            # FFmpeg detection utilities
│   ├── ui/
│   │   ├── main_window.py       # Main GUI: tabs, dialogs, progress, history
│   │   └── styles.py            # Dark theme Qt stylesheet
│   ├── database/
│   │   └── db.py                # SQLite database for download history
│   └── utils/
│       └── helpers.py           # Logging setup & byte formatting
└── bin/
    └── aria2c.exe               # aria2 downloader binary (bundled)
```

## Technology Stack

| Component | Technology |
|-----------|-----------|
| GUI Framework | PySide6 (Qt for Python) |
| Video Downloading | yt-dlp |
| Database | SQLite (via sqlite3) |
| Download Accelerator | aria2c (bundled) |
| Media Processing | FFmpeg (optional) |
| Clipboard | pyperclip |
| HTTP | requests |

## Configuration

- **Save Path** — Configurable in the Settings tab (defaults to `~/Downloads`)
- **Logging** — Logs stored at `~/.novafetch_downloader/app.log`
- **Database** — History database at `app/database/downloads.db`

## Troubleshooting

- **"FFmpeg not found"** — Install FFmpeg and ensure it's in your PATH, or the app will fall back to single-format downloads
- **Downloads failing** — Check your internet connection; some sites may have region restrictions
- **No videos found** — Verify the URL is correct and the video/channel is publicly accessible

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) — The backbone download engine
- [PySide6](https://www.qt.io/qt-for-python) — Qt bindings for Python
- [aria2](https://aria2.github.io/) — Download acceleration utility
