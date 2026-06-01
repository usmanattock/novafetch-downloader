import sys
import os

# Add the parent directory to sys.path to allow imports from 'app'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from app.ui.main_window import MainWindow
from app.utils.helpers import setup_logging

def main():
    logger = setup_logging()
    logger.info("Application starting...")
    
    app = QApplication(sys.argv)
    app.setApplicationName("NovaFetch Video Downloader")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
