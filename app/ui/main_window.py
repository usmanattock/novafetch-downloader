import os
import pyperclip
import requests
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, 
    QPushButton, QComboBox, QLabel, QProgressBar, QTabWidget, 
    QTableWidget, QTableWidgetItem, QHeaderView, QFileDialog, 
    QMessageBox, QStatusBar, QFrame, QCheckBox, QDialog, QScrollArea
)
from PySide6.QtCore import Qt, Signal, Slot, QTimer, QThread, QUrl
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
from app.ui.styles import MAIN_STYLE
from app.core.downloader import DownloaderEngine, InfoWorker, SizeWorker
from app.core.queue_manager import QueueManager
from app.database.db import Database
from app.core.ffmpeg import is_ffmpeg_installed, get_ffmpeg_version

class VideoSelectionDialog(QDialog):
    def __init__(self, entries, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Channel/Playlist Analysis")
        self.setMinimumSize(900, 650)
        self.entries = entries
        self.selected_entries = []
        self.nam = QNetworkAccessManager(self)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        # Header Info
        long_count = sum(1 for e in self.entries if '/shorts/' not in (e.get('url') or e.get('webpage_url') or '').lower())
        short_count = len(self.entries) - long_count
        
        info_frame = QFrame()
        info_frame.setStyleSheet("background-color: #1a1d2e; border-radius: 10px; padding: 10px;")
        info_layout = QHBoxLayout(info_frame)
        
        stats_label = QLabel(f"Total: {len(self.entries)} | Videos: {long_count} | Shorts: {short_count}")
        stats_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #00d2ff;")
        info_layout.addWidget(stats_label)
        info_layout.addStretch()
        
        layout.addWidget(info_frame)

        # Selection Buttons
        btn_layout = QHBoxLayout()
        self.btn_all = QPushButton("Select All")
        self.btn_none = QPushButton("Select None")
        self.btn_shorts = QPushButton("Shorts Only")
        self.btn_long = QPushButton("Videos Only")
        
        for btn in [self.btn_all, self.btn_none, self.btn_shorts, self.btn_long]:
            btn_layout.addWidget(btn)
        layout.addLayout(btn_layout)

        # Table
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["", "Preview", "Video Title", "Type"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed)
        self.table.setColumnWidth(1, 150)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.verticalHeader().setDefaultSectionSize(90)
        self.table.setStyleSheet("QTableWidget { background-color: #0f111a; border: none; }")
        self.table.cellClicked.connect(self.toggle_row_checkbox)
        layout.addWidget(self.table)

        # Bottom Actions
        bottom_layout = QHBoxLayout()
        self.cancel_btn = QPushButton("Cancel")
        self.download_btn = QPushButton("Add to Download Queue")
        self.download_btn.setObjectName("downloadButton")
        self.download_btn.setMinimumHeight(45)
        self.download_btn.setMinimumWidth(200)
        
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.cancel_btn)
        bottom_layout.addWidget(self.download_btn)
        layout.addLayout(bottom_layout)

        # Load Data
        self.populate_table()

        # Connections
        self.btn_all.clicked.connect(lambda: self.set_selection(True))
        self.btn_none.clicked.connect(lambda: self.set_selection(False))
        self.btn_shorts.clicked.connect(lambda: self.set_selection_by_type("Short"))
        self.btn_long.clicked.connect(lambda: self.set_selection_by_type("Long"))
        self.cancel_btn.clicked.connect(self.reject)
        self.download_btn.clicked.connect(self.accept_selection)

    def populate_table(self):
        for entry in self.entries:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # Checkbox
            chk_widget = QWidget()
            chk_layout = QHBoxLayout(chk_widget)
            chk = QCheckBox()
            chk.setChecked(True)
            chk_layout.addWidget(chk)
            chk_layout.setAlignment(Qt.AlignCenter)
            chk_layout.setContentsMargins(0,0,0,0)
            self.table.setCellWidget(row, 0, chk_widget)

            # Thumbnail
            thumb_label = QLabel("Loading...")
            thumb_label.setAlignment(Qt.AlignCenter)
            self.table.setCellWidget(row, 1, thumb_label)
            
            thumb_url = entry.get('thumbnails', [{}])[-1].get('url') or entry.get('thumbnail')
            if thumb_url:
                self.load_thumbnail(thumb_url, thumb_label)

            # Title
            title_item = QTableWidgetItem(entry.get('title', 'Unknown'))
            title_item.setToolTip(entry.get('title', ''))
            self.table.setItem(row, 2, title_item)
            
            # Type
            v_url = (entry.get('url') or entry.get('webpage_url') or '').lower()
            is_short = '/shorts/' in v_url
            type_item = QTableWidgetItem("Short" if is_short else "Long")
            type_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 3, type_item)

    def load_thumbnail(self, url, label):
        reply = self.nam.get(QNetworkRequest(QUrl(url)))
        reply.finished.connect(lambda: self.on_thumb_ready(reply, label))

    def on_thumb_ready(self, reply, label):
        if reply.error() == QNetworkReply.NetworkError.NoError:
            data = reply.readAll()
            img = QImage.fromData(data)
            pixmap = QPixmap.fromImage(img)
            label.setPixmap(pixmap.scaled(140, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            label.setText("No Preview")
        reply.deleteLater()

    def set_selection(self, state):
        for r in range(self.table.rowCount()):
            chk = self.table.cellWidget(r, 0).findChild(QCheckBox)
            chk.setChecked(state)

    def set_selection_by_type(self, v_type):
        for r in range(self.table.rowCount()):
            row_type = self.table.item(r, 3).text()
            chk = self.table.cellWidget(r, 0).findChild(QCheckBox)
            chk.setChecked(row_type == v_type)

    def toggle_row_checkbox(self, row, col):
        # Don't toggle if we already clicked the checkbox directly (to avoid double toggle)
        if col == 0: return 
        chk = self.table.cellWidget(row, 0).findChild(QCheckBox)
        chk.setChecked(not chk.isChecked())

    def accept_selection(self):
        self.selected_entries = []
        for r in range(self.table.rowCount()):
            chk = self.table.cellWidget(r, 0).findChild(QCheckBox)
            if chk.isChecked():
                self.selected_entries.append(self.entries[r])
        if not self.selected_entries:
            QMessageBox.warning(self, "Warning", "Please select at least one video.")
            return
        self.accept()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NovaFetch Video Downloader")
        self.setMinimumSize(1000, 700)
        
        self.db = Database()
        self.engine = DownloaderEngine(self.db)
        self.queue_manager = QueueManager(self.engine)
        
        self.queue_manager.progress.connect(self.update_progress)
        self.queue_manager.current_download_finished.connect(self.on_download_finished)
        
        self.setup_ui()
        self.apply_styles()
        self.refresh_history()

    def setup_ui(self):
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(15)

        self.header_label = QLabel("NovaFetch Downloader")
        self.header_label.setObjectName("headerLabel")
        self.main_layout.addWidget(self.header_label)

        self.tabs = QTabWidget()
        self.main_layout.addWidget(self.tabs)

        self.setup_downloader_tab()
        self.setup_history_tab()
        self.setup_settings_tab()

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")

    def apply_styles(self):
        self.setStyleSheet(MAIN_STYLE)

    def setup_downloader_tab(self):
        self.downloader_tab = QWidget()
        layout = QVBoxLayout(self.downloader_tab)
        layout.setSpacing(25)
        layout.setContentsMargins(30, 30, 30, 30)

        # URL Input
        url_layout = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Paste video or channel link here...")
        self.paste_btn = QPushButton("Paste")
        self.paste_btn.clicked.connect(self.paste_from_clipboard)
        self.analyze_btn = QPushButton("Analyze Link")
        self.analyze_btn.clicked.connect(self.analyze_link)
        
        url_layout.addWidget(self.url_input)
        url_layout.addWidget(self.paste_btn)
        url_layout.addWidget(self.analyze_btn)
        layout.addLayout(url_layout)

        # Options
        options_layout = QHBoxLayout()
        self.quality_combo = QComboBox()
        self.quality_combo.addItems(["Best Available", "4K (2160p)", "1080p", "720p", "480p", "360p", "144p"])
        self.format_combo = QComboBox()
        self.format_combo.addItems(["MP4", "MKV", "MP3 (Audio Only)"])
        
        options_layout.addWidget(QLabel("Quality:"))
        options_layout.addWidget(self.quality_combo)
        options_layout.addSpacing(20)
        options_layout.addWidget(QLabel("Format:"))
        options_layout.addWidget(self.format_combo)
        options_layout.addStretch()
        layout.addLayout(options_layout)

        # Download Button
        self.download_btn = QPushButton("Download Now")
        self.download_btn.setObjectName("downloadButton")
        self.download_btn.setMinimumHeight(55)
        self.download_btn.clicked.connect(self.start_download)
        layout.addWidget(self.download_btn)

        # Progress Area
        self.progress_container = QFrame()
        self.progress_container.setStyleSheet("background-color: #1a1d2e; border-radius: 10px; padding: 15px;")
        progress_layout = QVBoxLayout(self.progress_container)
        
        self.progress_title = QLabel("Waiting for download...")
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimumHeight(15)
        
        stats_layout = QHBoxLayout()
        self.speed_label = QLabel("Speed: 0 MB/s")
        self.eta_label = QLabel("ETA: --:--")
        stats_layout.addWidget(self.speed_label)
        stats_layout.addStretch()
        stats_layout.addWidget(self.eta_label)
        
        progress_layout.addWidget(self.progress_title)
        progress_layout.addWidget(self.progress_bar)
        progress_layout.addLayout(stats_layout)
        
        self.cancel_btn = QPushButton("Cancel Current")
        self.cancel_btn.clicked.connect(self.cancel_download)
        self.cancel_btn.setFixedWidth(150)
        progress_layout.addWidget(self.cancel_btn, alignment=Qt.AlignCenter)
        
        layout.addWidget(self.progress_container)
        layout.addStretch()

        self.tabs.addTab(self.downloader_tab, "Downloader")

    def setup_history_tab(self):
        self.history_tab = QWidget()
        layout = QVBoxLayout(self.history_tab)
        self.history_table = QTableWidget(0, 5)
        self.history_table.setHorizontalHeaderLabels(["Title", "URL", "Quality", "Date", "Path"])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.history_table)
        
        btn_layout = QHBoxLayout()
        btn_layout.addWidget(QPushButton("Refresh", clicked=self.refresh_history))
        btn_layout.addStretch()
        btn_layout.addWidget(QPushButton("Clear History", clicked=self.clear_history))
        layout.addLayout(btn_layout)
        self.tabs.addTab(self.history_tab, "History")

    def setup_settings_tab(self):
        self.settings_tab = QWidget()
        layout = QVBoxLayout(self.settings_tab)
        layout.setContentsMargins(30, 30, 30, 30)
        
        path_layout = QHBoxLayout()
        self.path_input = QLineEdit(os.path.join(os.path.expanduser("~"), "Downloads"))
        path_layout.addWidget(QLabel("Save Path:"))
        path_layout.addWidget(self.path_input)
        path_layout.addWidget(QPushButton("Browse", clicked=self.browse_path))
        layout.addLayout(path_layout)
        
        ffmpeg_status = "Installed" if is_ffmpeg_installed() else "Not Found"
        layout.addWidget(QLabel(f"FFmpeg Status: {ffmpeg_status}"))
        layout.addStretch()
        self.tabs.addTab(self.settings_tab, "Settings")

    def analyze_link(self):
        url = self.url_input.text().strip()
        if not url: return
        
        self.analyze_btn.setEnabled(False)
        self.analyze_btn.setText("Analyzing...")
        self.status_bar.showMessage("Fetching metadata...")
        
        self.info_worker = InfoWorker(url)
        self.info_thread = QThread()
        self.info_worker.moveToThread(self.info_thread)
        self.info_thread.started.connect(self.info_worker.run)
        self.info_worker.finished.connect(self.on_info_finished)
        self.info_worker.error.connect(self.on_info_error)
        self.info_thread.start()

    def on_info_finished(self, info):
        self.analyze_btn.setEnabled(True)
        self.analyze_btn.setText("Analyze Link")
        self.info_thread.quit()
        
        entries = info.get('entries', [info])
        if not entries:
            QMessageBox.warning(self, "Warning", "No videos found.")
            return

        dialog = VideoSelectionDialog(entries, self)
        if dialog.exec():
            selected = dialog.selected_entries
            self.pending_selected = selected # Save for later
            
            urls = []
            for entry in selected:
                url = entry.get('url') or entry.get('webpage_url')
                if url:
                    if not url.startswith('http'):
                        url = f"https://www.youtube.com/watch?v={url}"
                    urls.append(url)
            
            # Start size estimation
            self.status_bar.showMessage("Estimating total size...")
            self.size_worker = SizeWorker(urls, self.get_quality_format())
            self.size_thread = QThread()
            self.size_worker.moveToThread(self.size_thread)
            self.size_thread.started.connect(self.size_worker.run)
            self.size_worker.finished.connect(self.on_size_finished)
            self.size_worker.error.connect(self.on_size_error)
            self.size_thread.start()

    def on_size_finished(self, total_bytes):
        self.size_thread.quit()
        size_mb = total_bytes / (1024 * 1024)
        size_gb = size_mb / 1024
        
        size_str = f"{size_gb:.2f} GB" if size_gb >= 1 else f"{size_mb:.2f} MB"
        
        msg = f"Total Videos: {len(self.pending_selected)}\nEstimated Space Needed: {size_str}\n\nDo you want to proceed with the download?"
        reply = QMessageBox.question(self, "Confirm Download", msg, QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            save_path = self.path_input.text()
            quality = self.get_quality_format()
            for entry in self.pending_selected:
                url = entry.get('url') or entry.get('webpage_url')
                if url:
                    if not url.startswith('http'):
                        url = f"https://www.youtube.com/watch?v={url}"
                    self.queue_manager.add_to_queue(url, save_path, quality)
            self.status_bar.showMessage(f"Added {len(self.pending_selected)} videos to queue.")
        else:
            self.status_bar.showMessage("Download cancelled.")

    def on_size_error(self, err):
        self.size_thread.quit()
        # Fallback to direct download if size estimation fails
        self.on_size_finished(0) 

    def on_info_error(self, err):
        self.analyze_btn.setEnabled(True)
        self.analyze_btn.setText("Analyze Link")
        QMessageBox.critical(self, "Error", f"Failed: {err}")

    def paste_from_clipboard(self):
        self.url_input.setText(pyperclip.paste())

    def browse_path(self):
        path = QFileDialog.getExistingDirectory(self, "Select Directory")
        if path: self.path_input.setText(path)

    def get_quality_format(self):
        quality = self.quality_combo.currentText()
        if self.format_combo.currentText() == "MP3 (Audio Only)": return "bestaudio/best"
        quality_map = {
            "4K (2160p)": "bestvideo[height<=2160]+bestaudio/best",
            "1080p": "bestvideo[height<=1080]+bestaudio/best",
            "720p": "bestvideo[height<=720]+bestaudio/best",
            "480p": "bestvideo[height<=480]+bestaudio/best",
            "360p": "bestvideo[height<=360]+bestaudio/best",
            "144p": "bestvideo[height<=144]+bestaudio/best",
            "Best Available": "bestvideo+bestaudio/best"
        }
        return quality_map.get(quality, "bestvideo+bestaudio/best")

    def start_download(self):
        url = self.url_input.text().strip()
        if not url: return
        self.download_btn.setEnabled(False)
        self.queue_manager.add_to_queue(url, self.path_input.text(), self.get_quality_format())

    def update_progress(self, p):
        if p['status'] == 'downloading':
            # Calculate Percentage
            downloaded = p.get('downloaded_bytes', 0)
            total = p.get('total_bytes', 0)
            
            if total > 0:
                percent = (downloaded / total) * 100
            else:
                # Fallback to string parsing if bytes are missing
                try:
                    percent_str = p.get('percent', '0%').replace('%', '').strip()
                    # Remove ANSI codes if any
                    import re
                    percent_str = re.sub(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])', '', percent_str)
                    percent = float(percent_str)
                except:
                    percent = 0

            self.progress_bar.setValue(int(percent))
            
            # Speed formatting
            speed_bytes = p.get('speed', 0) or 0
            speed_mb = speed_bytes / (1024 * 1024)
            self.speed_label.setText(f"Speed: {speed_mb:.2f} MB/s")
            
            # Title & Batch Info
            batch_current = p.get('batch_current', 1)
            batch_total = p.get('batch_total', 1)
            filename = os.path.basename(p.get('filename', 'Video'))
            
            self.progress_title.setText(f"Downloading ({batch_current}/{batch_total}): {filename}")
            
            # ETA
            eta = p.get('eta')
            if eta is not None:
                m, s = divmod(int(eta), 60)
                h, m = divmod(m, 60)
                if h > 0:
                    self.eta_label.setText(f"ETA: {h:d}:{m:02d}:{s:02d}")
                else:
                    self.eta_label.setText(f"ETA: {m:02d}:{s:02d}")
            else:
                self.eta_label.setText("ETA: --:--")
                
        elif p['status'] == 'finished':
            self.progress_bar.setValue(100)
            self.progress_title.setText("Download Finished! Processing...")

    def on_download_finished(self, success, message):
        self.download_btn.setEnabled(True)
        self.status_bar.showMessage(message)
        self.refresh_history()

    def cancel_download(self):
        self.queue_manager.cancel_current()
        self.download_btn.setEnabled(True)

    def refresh_history(self):
        downloads = self.db.get_all_downloads()
        self.history_table.setRowCount(0)
        for r, data in enumerate(downloads):
            self.history_table.insertRow(r)
            for c, val in enumerate(data[1:]): # skip id
                self.history_table.setItem(r, c, QTableWidgetItem(str(val)))

    def clear_history(self):
        if QMessageBox.question(self, 'Clear', 'Clear all history?', QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            self.db.clear_history()
            self.refresh_history()
