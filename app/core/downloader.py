import os
import yt_dlp
from PySide6.QtCore import QObject, Signal, QThread
from app.core.ffmpeg import is_ffmpeg_installed

class SizeWorker(QObject):
    finished = Signal(float)  # Total size in bytes
    error = Signal(str)

    def __init__(self, urls, quality):
        super().__init__()
        self.urls = urls
        self.quality = quality

    def run(self):
        total_size = 0
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'format': self.quality,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                for url in self.urls:
                    try:
                        info = ydl.extract_info(url, download=False)
                        # Check top level
                        size = info.get('filesize') or info.get('filesize_approx') or 0
                        
                        # If merge, check requested_formats
                        if size == 0 and 'requested_formats' in info:
                            for f in info['requested_formats']:
                                size += f.get('filesize') or f.get('filesize_approx') or 0
                        
                        # Fallback to the specific format in info if still 0
                        if size == 0:
                            size = info.get('filesize') or info.get('filesize_approx') or 0
                            
                        total_size += size
                    except:
                        continue
            self.finished.emit(total_size)
        except Exception as e:
            self.error.emit(str(e))

class InfoWorker(QObject):
    finished = Signal(dict)
    error = Signal(str)

    def __init__(self, url):
        super().__init__()
        self.url = url

    def run(self):
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': 'in_playlist',
            }
            
            target_urls = [self.url]
            
            # Smart detection for YouTube channels
            is_yt_channel = "youtube.com" in self.url and ("/@" in self.url or "/channel/" in self.url or "/c/" in self.url)
            has_tab = any(tab in self.url for tab in ["/videos", "/shorts", "/playlists", "/streams"])
            
            if is_yt_channel and not has_tab:
                # If it's a root channel URL, we want both videos and shorts
                base_url = self.url.split('?')[0].rstrip('/')
                target_urls = [f"{base_url}/videos", f"{base_url}/shorts"]

            all_entries = []
            final_info = {}

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                for url in target_urls:
                    try:
                        info = ydl.extract_info(url, download=False)
                        if 'entries' in info:
                            all_entries.extend(list(info['entries']))
                        else:
                            all_entries.append(info)
                        if not final_info:
                            final_info = info
                    except:
                        continue # Skip if one tab fails
            
            if final_info:
                final_info['entries'] = all_entries
                self.finished.emit(final_info)
            else:
                self.error.emit("Could not fetch any information.")
                
        except Exception as e:
            self.error.emit(str(e))

class DownloadWorker(QObject):
    progress = Signal(dict)
    finished = Signal(bool, str)  # success, message
    
    def __init__(self, url, options, database=None):
        super().__init__()
        self.url = url
        self.options = options
        self.database = database
        self.is_cancelled = False

    def progress_hook(self, d):
        if self.is_cancelled:
            raise Exception("Download cancelled by user")
        
        if d['status'] == 'downloading':
            p = {
                'status': 'downloading',
                'downloaded_bytes': d.get('downloaded_bytes', 0),
                'total_bytes': d.get('total_bytes') or d.get('total_bytes_estimate', 0),
                'speed': d.get('speed', 0),
                'eta': d.get('eta', 0),
                'percent': d.get('_percent_str', '0%'),
                'filename': d.get('filename', 'Unknown')
            }
            self.progress.emit(p)
        elif d['status'] == 'finished':
            self.progress.emit({'status': 'finished', 'percent': '100%'})

    def run(self):
        try:
            ydl_opts = self.options.copy()
            ydl_opts['progress_hooks'] = [self.progress_hook]
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(self.url, download=True)
                title = info.get('title', 'Unknown')
                file_path = ydl.prepare_filename(info)
                
                if self.database:
                    self.database.add_download(
                        title=title,
                        url=self.url,
                        file_path=file_path,
                        quality=ydl_opts.get('format', 'best'),
                        status='Completed'
                    )
                
                self.finished.emit(True, f"Successfully downloaded: {title}")
        except Exception as e:
            if "cancelled" in str(e):
                self.finished.emit(False, "Download cancelled")
            else:
                self.finished.emit(False, f"Error: {str(e)}")

    def cancel(self):
        self.is_cancelled = True

class DownloaderEngine:
    def __init__(self, database=None):
        self.database = database

    def get_video_info(self, url):
        """Fetch video information without downloading."""
        try:
            with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                return ydl.extract_info(url, download=False)
        except Exception as e:
            return {"error": str(e)}

    def create_worker(self, url, save_path, quality_format="bestvideo+bestaudio/best"):
        options = {
            'outtmpl': os.path.join(save_path, '%(title)s.%(ext)s'),
            'quiet': True,
            'no_warnings': True,
        }
        
        # Advanced Downloading: Use built-in concurrent fragments (8 threads)
        # This provides aria2c-like speeds while keeping real-time progress bar working.
        options['concurrent_fragment_downloads'] = 8
        
        if is_ffmpeg_installed():
            options['format'] = quality_format
            options['merge_output_format'] = 'mp4'
        else:
            options['format'] = 'best'
            
        return DownloadWorker(url, options, self.database)
