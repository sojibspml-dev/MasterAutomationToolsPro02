from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel
from PySide6.QtCore import QTimer, Qt, QTime


class Footer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Footer")
        self.setFixedHeight(50)
        
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(24, 12, 24, 12)
        main_layout.setSpacing(20)
        
        # Left side
        left_label = QLabel("Master Automation Tools PRO v1.0.0")
        left_label.setObjectName("FooterText")
        main_layout.addWidget(left_label)
        
        main_layout.addStretch()
        
        # Center
        center_layout = QHBoxLayout()
        center_layout.setSpacing(4)
        
        developed_label = QLabel("Developed by")
        developed_label.setObjectName("FooterText")
        
        name_label = QLabel("ALAMGIR AHMED")
        name_label.setObjectName("FooterHighlight")
        
        center_layout.addWidget(developed_label)
        center_layout.addWidget(name_label)
        main_layout.addLayout(center_layout)
        
        main_layout.addStretch()
        
        # Right side
        right_layout = QHBoxLayout()
        right_layout.setSpacing(12)
        
        self.time_label = QLabel()
        self.time_label.setObjectName("FooterText")
        
        status_label = QLabel("🟢 Ready")
        status_label.setObjectName("FooterStatus")
        
        right_layout.addWidget(self.time_label)
        right_layout.addWidget(status_label)
        main_layout.addLayout(right_layout)
        
        # Update time every second
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)
        self.update_time()
    
    def update_time(self):
        current_time = QTime.currentTime().toString("hh:mm:ss AP")
        self.time_label.setText(current_time)
