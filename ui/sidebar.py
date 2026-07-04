from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QButtonGroup, QLabel
from PySide6.QtCore import Signal, Qt


class Sidebar(QWidget):
    page_changed = Signal(int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(240)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(5)
        
        # Logo/Title
        title_label = QLabel("MASTER PRO")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        layout.addSpacing(20)
        
        # Button group
        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)
        
        # Page names
        self.page_names = [
            "Dashboard",
            "Excel Automation",
            "Word Automation",
            "PDF Automation",
            "OCR Automation",
            "AI Automation",
            "Reports",
            "Workflow",
            "File Manager",
            "Logs",
            "Settings",
            "About"
        ]
        
        # Create buttons
        for idx, name in enumerate(self.page_names):
            btn = QPushButton(name)
            btn.setCheckable(True)
            btn.setChecked(idx == 0)
            self.button_group.addButton(btn, idx)
            layout.addWidget(btn)
        
        layout.addStretch()
        
        # Connect signals
        self.button_group.idClicked.connect(self.page_changed.emit)
    
    def set_current_page(self, index: int):
        if 0 <= index < len(self.page_names):
            self.button_group.button(index).setChecked(True)
