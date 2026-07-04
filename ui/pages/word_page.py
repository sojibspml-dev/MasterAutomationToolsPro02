from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt
from ui.widgets import CardWidget


class WordPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        card = CardWidget("Word Automation", "Word automation tools and features")
        
        info_label = QLabel("Word automation module - coming soon")
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setStyleSheet("font-size: 18px; color: #6c7086;")
        
        card.add_widget(info_label)
        layout.addWidget(card)
        layout.addStretch()
