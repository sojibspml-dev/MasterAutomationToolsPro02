import sys
import os
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Master Automation Tools PRO")
    app.setApplicationVersion("1.0.0")
    
    window = MainWindow()
    
    # Load stylesheet
    stylesheet_path = os.path.join(os.path.dirname(__file__), "assets", "styles", "dark_theme.qss")
    window.load_stylesheet(stylesheet_path)
    
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
