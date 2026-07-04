from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QLineEdit, QPushButton, QSizePolicy
from PySide6.QtCore import Qt, QFile
from PySide6.QtGui import QFont, QPixmap, QPainter, QPainterPath, QPen, QColor


def load_profile_photo():
    """Reusable helper function to load profile photo with circular crop"""
    image_path = "assets/images/profile.png"
    size = 64
    
    if QFile.exists(image_path):
        # Load and scale the image
        pixmap = QPixmap(image_path)
        scaled_pixmap = pixmap.scaled(
            size, size,
            Qt.KeepAspectRatioByExpanding,
            Qt.SmoothTransformation
        )
        
        # Crop to square
        square_pixmap = scaled_pixmap.copy(0, 0, size, size)
        
        # Create circular mask
        circular_pixmap = QPixmap(size, size)
        circular_pixmap.fill(Qt.transparent)
        
        painter = QPainter(circular_pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        path = QPainterPath()
        path.addEllipse(0, 0, size, size)
        painter.setClipPath(path)
        painter.drawPixmap(0, 0, square_pixmap)
        
        # Add 2px blue border
        pen = QPen(QColor("#74c7ec"), 2)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(1, 1, size-2, size-2)
        
        painter.end()
        return circular_pixmap
    else:
        # Return None if file doesn't exist (will use default icon)
        return None


def load_application_logo():
    """Reusable helper function to load application logo"""
    image_path = "assets/logo/logo.png"
    size = 64
    
    if QFile.exists(image_path):
        # Load and scale the logo
        pixmap = QPixmap(image_path)
        scaled_pixmap = pixmap.scaled(
            size, size,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )
        return scaled_pixmap
    else:
        # Return None if file doesn't exist
        return None


class Header(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Header")
        self.setFixedHeight(96)
        
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(24, 12, 24, 12)
        main_layout.setSpacing(20)
        main_layout.setAlignment(Qt.AlignVCenter)
        
        # ========================
        # LEFT: Logo + App Name
        # ========================
        left_layout = QHBoxLayout()
        left_layout.setSpacing(16)
        left_layout.setAlignment(Qt.AlignVCenter)
        
        # Logo
        logo_label = QLabel()
        logo_label.setFixedSize(64, 64)
        logo_label.setAlignment(Qt.AlignCenter)
        logo_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        
        logo_pixmap = load_application_logo()
        if logo_pixmap:
            logo_label.setPixmap(logo_pixmap)
        else:
            logo_label.setText("LOGO")
            logo_label.setObjectName("HeaderLogoPlaceholder")
        
        left_layout.addWidget(logo_label)
        
        # App Name + Subtitle
        title_layout = QVBoxLayout()
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(2)
        title_layout.setAlignment(Qt.AlignVCenter)
        
        title_label = QLabel("Master Automation Tools PRO")
        title_font = QFont("Segoe UI", 24, QFont.Bold)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #cdd6f4;")
        title_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        
        subtitle_label = QLabel("All Office Work in One Place")
        subtitle_font = QFont("Segoe UI", 11)
        subtitle_label.setFont(subtitle_font)
        subtitle_label.setStyleSheet("color: #a6adc8;")
        subtitle_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        
        title_layout.addWidget(title_label)
        title_layout.addWidget(subtitle_label)
        left_layout.addLayout(title_layout)
        
        main_layout.addLayout(left_layout)
        
        main_layout.addStretch()
        
        # ========================
        # CENTER: Search Box
        # ========================
        search_box = QLineEdit()
        search_box.setObjectName("HeaderSearch")
        search_box.setPlaceholderText("Search...")
        search_box.setFixedWidth(320)
        main_layout.addWidget(search_box)
        
        main_layout.addStretch()
        
        # ========================
        # RIGHT: Buttons + Profile
        # ========================
        right_layout = QHBoxLayout()
        right_layout.setSpacing(12)
        right_layout.setAlignment(Qt.AlignVCenter)
        
        # Notification Button
        notification_btn = QPushButton("🔔")
        notification_btn.setObjectName("HeaderButton")
        notification_btn.setFixedSize(44, 44)
        right_layout.addWidget(notification_btn)
        
        # Theme Button
        theme_btn = QPushButton("🌙")
        theme_btn.setObjectName("HeaderButton")
        theme_btn.setFixedSize(44, 44)
        right_layout.addWidget(theme_btn)
        
        # Profile Card
        profile_card = QWidget()
        profile_card.setObjectName("ProfileCard")
        profile_card.setFixedSize(420, 80)
        profile_card.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        
        profile_layout = QHBoxLayout(profile_card)
        profile_layout.setContentsMargins(16, 10, 16, 10)
        profile_layout.setSpacing(16)
        profile_layout.setAlignment(Qt.AlignVCenter)
        
        # Profile Photo
        profile_photo = QLabel()
        profile_photo.setObjectName("ProfilePhoto")
        profile_photo.setFixedSize(64, 64)
        profile_photo.setAlignment(Qt.AlignCenter)
        profile_photo.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        
        photo_pixmap = load_profile_photo()
        if photo_pixmap:
            profile_photo.setPixmap(photo_pixmap)
        else:
            profile_photo.setText("👤")
            profile_photo.setStyleSheet("font-size: 28px;")
        
        profile_layout.addWidget(profile_photo)
        
        # Profile Info
        info_layout = QVBoxLayout()
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(2)
        info_layout.setAlignment(Qt.AlignVCenter)
        
        name_label = QLabel("ALAMGIR AHMED")
        name_font = QFont("Segoe UI", 15, QFont.Bold)
        name_label.setFont(name_font)
        name_label.setStyleSheet("color: #cdd6f4;")
        name_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        
        designation_label = QLabel("Asst. Document Controller")
        designation_font = QFont("Segoe UI", 11)
        designation_label.setFont(designation_font)
        designation_label.setStyleSheet("color: #a6adc8;")
        designation_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        
        status_label = QLabel("🟢 Online")
        status_font = QFont("Segoe UI", 10)
        status_label.setFont(status_font)
        status_label.setStyleSheet("color: #a6e3a1;")
        status_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        
        info_layout.addWidget(name_label)
        info_layout.addWidget(designation_label)
        info_layout.addWidget(status_label)
        
        profile_layout.addLayout(info_layout, 1)
        right_layout.addWidget(profile_card)
        
        main_layout.addLayout(right_layout)
