from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget
from PySide6.QtCore import Qt
from ui.sidebar import Sidebar
from ui.header import Header
from ui.footer import Footer
from ui.pages import (
    DashboardPage, ExcelPage, WordPage, PDFPage, OCRPage, AIPage,
    ReportsPage, WorkflowPage, FileManagerPage, LogsPage, SettingsPage, AboutPage
)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Master Automation Tools PRO")
        self.setMinimumSize(1280, 720)
        self.resize(1600, 900)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header
        self.header = Header()
        main_layout.addWidget(self.header)
        
        # Content area (sidebar + pages)
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # Sidebar
        self.sidebar = Sidebar()
        content_layout.addWidget(self.sidebar)
        
        # Stacked widget for pages
        self.page_stack = QStackedWidget()
        content_layout.addWidget(self.page_stack, 1)
        
        main_layout.addLayout(content_layout, 1)
        
        # Footer
        self.footer = Footer()
        main_layout.addWidget(self.footer)
        
        # Create and add pages
        self.pages = [
            DashboardPage(),
            ExcelPage(),
            WordPage(),
            PDFPage(),
            OCRPage(),
            AIPage(),
            ReportsPage(),
            WorkflowPage(),
            FileManagerPage(),
            LogsPage(),
            SettingsPage(),
            AboutPage()
        ]
        
        for page in self.pages:
            self.page_stack.addWidget(page)
        
        # Connect sidebar to page stack
        self.sidebar.page_changed.connect(self.page_stack.setCurrentIndex)
        
    def load_stylesheet(self, filepath: str):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
        except Exception as e:
            print(f"Failed to load stylesheet: {e}")
