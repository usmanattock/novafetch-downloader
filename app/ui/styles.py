# UI Theme and Styles for the Video Downloader

MAIN_STYLE = """
QMainWindow {
    background-color: #0f111a;
    color: #e6e6e6;
}

QWidget {
    background-color: #0f111a;
    color: #e6e6e6;
    font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    font-size: 14px;
}

/* Tab Widget Styling */
QTabWidget::pane {
    border: 1px solid #1f2233;
    background: #0f111a;
    border-radius: 8px;
    margin-top: -1px;
}

QTabBar::tab {
    background: #1a1d2e;
    color: #888;
    padding: 10px 20px;
    margin-right: 2px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
}

QTabBar::tab:selected {
    background: #00d2ff;
    color: #0f111a;
    font-weight: bold;
}

QTabBar::tab:hover:!selected {
    background: #252a41;
    color: #eee;
}

/* Input Fields */
QLineEdit {
    background-color: #1a1d2e;
    border: 1px solid #2d324d;
    border-radius: 6px;
    padding: 10px;
    color: #fff;
    selection-background-color: #00d2ff;
}

QLineEdit:focus {
    border: 1px solid #00d2ff;
}

/* Buttons */
QPushButton {
    background-color: #1a1d2e;
    border: 1px solid #2d324d;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #252a41;
    border: 1px solid #00d2ff;
}

QPushButton#downloadButton {
    background-color: #00d2ff;
    color: #0f111a;
    border: none;
    font-size: 16px;
}

QPushButton#downloadButton:hover {
    background-color: #33dbff;
}

QPushButton#downloadButton:disabled {
    background-color: #2d324d;
    color: #555;
}

/* Combo Box */
QComboBox {
    background-color: #1a1d2e;
    border: 1px solid #2d324d;
    border-radius: 6px;
    padding: 8px;
    min-width: 100px;
}

QComboBox::drop-down {
    border: none;
}

QComboBox QAbstractItemView {
    background-color: #1a1d2e;
    border: 1px solid #2d324d;
    selection-background-color: #00d2ff;
}

/* Progress Bar */
QProgressBar {
    border: 1px solid #2d324d;
    border-radius: 4px;
    background-color: #1a1d2e;
    text-align: center;
    color: #fff;
}

QProgressBar::chunk {
    background-color: #00d2ff;
    border-radius: 3px;
}

/* Labels */
QLabel {
    color: #b0b0b0;
}

QLabel#headerLabel {
    font-size: 24px;
    font-weight: bold;
    color: #fff;
}

/* Table / History */
QTableWidget {
    background-color: #1a1d2e;
    border: 1px solid #2d324d;
    border-radius: 8px;
    gridline-color: #2d324d;
}

QHeaderView::section {
    background-color: #1a1d2e;
    padding: 4px;
    border: 1px solid #2d324d;
    font-weight: bold;
}

/* Status Bar */
QStatusBar {
    background-color: #0a0c14;
    color: #666;
    border-top: 1px solid #1f2233;
}

/* Results Frame */
QFrame#resultsFrame {
    background-color: #161925;
    border: 1px solid #2d324d;
    border-radius: 8px;
    padding: 10px;
}

QTableWidget#videoListTable {
    background-color: #0f111a;
    border-radius: 4px;
}

/* Checkbox Styling */
QCheckBox {
    spacing: 8px;
    color: #e0e0e0;
}

QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border: 2px solid #2d324d;
    border-radius: 4px;
    background: #1a1d2e;
}

QCheckBox::indicator:unchecked:hover {
    border-color: #00d2ff;
}

QCheckBox::indicator:checked {
    background: #00d2ff;
    border-color: #00d2ff;
    image: url(data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxNiIgaGVpZ2h0PSIxNiIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9IiMwZjExMWEiIHN0cm9rZS13aWR0aD0iMyIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cG9seWxpbmUgcG9pbnRzPSIyMCA2IDkgMTcgNCAxMiI+PC9wb2x5bGluZT48L3N2Zy4=);
}

QCheckBox::indicator:checked:hover {
    background: #33dbff;
    border-color: #33dbff;
}
"""
