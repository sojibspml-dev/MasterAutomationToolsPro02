from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt
from ui.widgets import CardWidget


class AboutPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        card = CardWidget("About", "Master Automation Tools PRO")
        
        info_text = QLabel(
            "Master Automation Tools PRO\n"
            "Version: 1.0.0\n\n"
            "Professional automation suite for Excel, Word, PDF, OCR, and AI-powered workflows.\n\n"
            "© 2024 MASTER PRO Team. All rights reserved."
        )
        info_text.setAlignment(Qt.AlignCenter)
        info_text.setStyleSheet("font-size: 14px; color: #cdd6f4;")
        info_text.setWordWrap(True)
        
        card.add_widget(info_text)
        layout.addWidget(card)
        layout.addStretch()
