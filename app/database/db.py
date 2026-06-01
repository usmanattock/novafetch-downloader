import sqlite3
import os
from datetime import datetime

class Database:
    def __init__(self, db_name="downloads.db"):
        self.db_path = os.path.join(os.path.dirname(__file__), db_name)
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        with self.get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS downloads (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL,
                    file_path TEXT,
                    quality TEXT,
                    status TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def add_download(self, title, url, file_path, quality, status="Completed"):
        with self.get_connection() as conn:
            conn.execute(
                "INSERT INTO downloads (title, url, file_path, quality, status) VALUES (?, ?, ?, ?, ?)",
                (title, url, file_path, quality, status)
            )
            conn.commit()

    def get_all_downloads(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, title, url, file_path, quality, timestamp FROM downloads ORDER BY timestamp DESC")
            return cursor.fetchall()

    def clear_history(self):
        with self.get_connection() as conn:
            conn.execute("DELETE FROM downloads")
            conn.commit()
