from PySide6.QtCore import QObject, Signal, QThread, QTimer
from app.core.downloader import DownloadWorker

class QueueManager(QObject):
    queue_updated = Signal()
    progress = Signal(dict)
    current_download_finished = Signal(bool, str)

    def __init__(self, downloader_engine):
        super().__init__()
        self.engine = downloader_engine
        self.queue = []
        self.current_worker = None
        self.current_thread = None
        self.is_running = False
        self.total_count = 0
        self.processed_count = 0

    def add_to_queue(self, url, save_path, quality):
        self.queue.append({'url': url, 'save_path': save_path, 'quality': quality})
        self.total_count += 1
        self.queue_updated.emit()
        if not self.is_running:
            self.process_next()

    def process_next(self):
        if not self.queue:
            self.is_running = False
            self.total_count = 0 # Reset when done
            self.processed_count = 0
            return

        self.is_running = True
        self.processed_count += 1
        item = self.queue.pop(0)
        self.queue_updated.emit()

        self.current_worker = self.engine.create_worker(item['url'], item['save_path'], item['quality'])
        # Wrap progress to add batch info
        self.current_worker.progress.connect(self.handle_progress)
        
        self.current_thread = QThread()
        self.current_worker.moveToThread(self.current_thread)

        self.current_thread.started.connect(self.current_worker.run)
        self.current_worker.finished.connect(self.on_worker_finished)
        self.current_worker.finished.connect(self.current_thread.quit)
        self.current_worker.finished.connect(self.current_worker.deleteLater)
        self.current_thread.finished.connect(self.current_thread.deleteLater)

        self.current_thread.start()

    def handle_progress(self, p):
        p['batch_current'] = self.processed_count
        p['batch_total'] = self.total_count
        self.progress.emit(p)

    def on_worker_finished(self, success, message):
        self.current_download_finished.emit(success, message)
        QTimer.singleShot(100, self.process_next)

    def cancel_current(self):
        if self.current_worker:
            self.current_worker.cancel()
        self.queue = [] # Clear the rest of the queue
        self.is_running = False
        self.total_count = 0
        self.processed_count = 0
        self.queue_updated.emit()
