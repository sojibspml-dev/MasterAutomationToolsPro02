from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QListWidget, QTextEdit, QProgressBar, QScrollArea, QGridLayout
)
from PySide6.QtCore import Qt
from ui.widgets import CardWidget


class DashboardPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Dashboard")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        scroll_content = QWidget()
        scroll_content.setObjectName("ScrollAreaWidgetContents")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 0, 0)
        scroll_layout.setSpacing(20)
        
        # Welcome Card
        welcome_card = CardWidget("Welcome to Master Automation Tools PRO", "Your all-in-one automation suite")
        scroll_layout.addWidget(welcome_card)
        
        # Feature Cards Grid
        feature_grid = QGridLayout()
        feature_grid.setSpacing(15)
        
        features = [
            ("Excel", "Automate Excel tasks", "📊"),
            ("Word", "Automate Word documents", "📝"),
            ("PDF", "PDF processing tools", "📄"),
            ("OCR", "Text recognition", "🔍"),
            ("AI", "AI-powered features", "🤖"),
            ("Reports", "Generate reports", "📈"),
            ("Workflow", "Workflow management", "⚡")
        ]
        
        for idx, (title, subtitle, icon) in enumerate(features):
            card = CardWidget(f"{icon} {title}", subtitle)
            feature_grid.addWidget(card, idx // 4, idx % 4)
        
        scroll_layout.addLayout(feature_grid)
        
        # Bottom section
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(20)
        
        # Quick Actions
        quick_card = CardWidget("Quick Actions")
        quick_layout = QVBoxLayout()
        
        actions = ["New Excel Workbook", "Create Document", "Merge PDFs", "Run Workflow"]
        for action in actions:
            btn = QPushButton(action)
            quick_layout.addWidget(btn)
        
        quick_card.add_layout(quick_layout)
        bottom_layout.addWidget(quick_card, 1)
        
        # Recent Files
        recent_card = CardWidget("Recent Files")
        recent_list = QListWidget()
        recent_list.addItems([
            "report_july.xlsx",
            "invoice_template.docx",
            "contract_2024.pdf",
            "scan_001.jpg",
            "presentation.pptx"
        ])
        recent_card.add_widget(recent_list)
        bottom_layout.addWidget(recent_card, 1)
        
        # Activity Log
        activity_card = CardWidget("Activity Log")
        activity_text = QTextEdit()
        activity_text.setReadOnly(True)
        activity_text.setText(
            "07:30:15 - Application started\n"
            "07:30:20 - Dashboard loaded\n"
            "07:31:05 - Excel module initialized\n"
            "07:32:18 - PDF file processed\n"
            "07:33:45 - Report generated successfully"
        )
        activity_card.add_widget(activity_text)
        bottom_layout.addWidget(activity_card, 1)
        
        scroll_layout.addLayout(bottom_layout)
        
        # System Status
        status_card = CardWidget("System Status")
        status_layout = QVBoxLayout()
        
        cpu_label = QLabel("CPU Usage: 45%")
        status_layout.addWidget(cpu_label)
        cpu_bar = QProgressBar()
        cpu_bar.setValue(45)
        status_layout.addWidget(cpu_bar)
        
        memory_label = QLabel("Memory Usage: 62%")
        status_layout.addWidget(memory_label)
        memory_bar = QProgressBar()
        memory_bar.setValue(62)
        status_layout.addWidget(memory_bar)
        
        disk_label = QLabel("Disk Space: 38%")
        status_layout.addWidget(disk_label)
        disk_bar = QProgressBar()
        disk_bar.setValue(38)
        status_layout.addWidget(disk_bar)
        
        status_card.add_layout(status_layout)
        scroll_layout.addWidget(status_card)
        
        scroll_layout.addStretch()
        
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
