from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QTextEdit, QProgressBar, QGroupBox,
    QFileDialog, QScrollArea, QCheckBox, QFormLayout,
    QGridLayout, QFrame
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont
import os


class ExcelWorker(QThread):
    log_signal = Signal(str)
    progress_signal = Signal(int)
    status_signal = Signal(str)
    finished_signal = Signal(bool, str)
    stats_signal = Signal(int, int, int, int)  # total, processed, success, failed
    
    def __init__(self, tool_name, input_folder, output_folder, params):
        super().__init__()
        self.tool_name = tool_name
        self.input_folder = input_folder
        self.output_folder = output_folder
        self.params = params
    
    def run(self):
        try:
            self.status_signal.emit(f"Starting {self.tool_name}...")
            self.log_signal.emit(f"Input folder: {self.input_folder}")
            self.log_signal.emit(f"Output folder: {self.output_folder}")
            
            # Import tool module
            from modules.excel import delete_columns
            from modules.excel import rename_sheet
            from modules.excel import copy_sheet
            from modules.excel import remove_duplicates
            from modules.excel import auto_column_width
            from modules.excel import merge_files
            from modules.excel import merge_worksheets
            
            tools = {
                "Delete Columns": delete_columns,
                "Rename Sheet": rename_sheet,
                "Copy Sheet": copy_sheet,
                "Remove Duplicate Rows": remove_duplicates,
                "Auto Column Width": auto_column_width,
                "Merge Multiple Files": merge_files,
                "Merge Worksheets": merge_worksheets
            }
            
            # Get all Excel files from input folder
            if not os.path.exists(self.input_folder):
                self.log_signal.emit(f"Error: Input folder does not exist: {self.input_folder}")
                self.finished_signal.emit(False, "Input folder not found")
                return
            
            if not os.path.isdir(self.input_folder):
                self.log_signal.emit(f"Error: Path is not a folder: {self.input_folder}")
                self.finished_signal.emit(False, "Invalid input folder")
                return
            
            excel_files = []
            for ext in ['.xlsx', '.xlsm', '.xls']:
                excel_files.extend([os.path.join(self.input_folder, f) for f in os.listdir(self.input_folder) if f.endswith(ext)])
            
            total_files = len(excel_files)
            processed = 0
            success = 0
            failed = 0
            
            self.stats_signal.emit(total_files, processed, success, failed)
            
            if self.tool_name in tools:
                for file_path in excel_files:
                    processed += 1
                    self.log_signal.emit(f"\nProcessing: {os.path.basename(file_path)}")
                    
                    result = tools[self.tool_name].process(
                        file_path,
                        self.output_folder,
                        self.params,
                        self.log_signal,
                        self.progress_signal
                    )
                    
                    if result:
                        success += 1
                        self.log_signal.emit(f"✓ Success: {os.path.basename(file_path)}")
                    else:
                        failed += 1
                        self.log_signal.emit(f"✗ Failed: {os.path.basename(file_path)}")
                    
                    self.stats_signal.emit(total_files, processed, success, failed)
                
                if success == total_files:
                    self.finished_signal.emit(True, f"{self.tool_name} completed successfully! ({success}/{total_files} files)")
                else:
                    self.finished_signal.emit(False, f"{self.tool_name} completed with errors. Success: {success}, Failed: {failed}")
            else:
                self.finished_signal.emit(False, "Unknown tool selected!")
                
        except Exception as e:
            self.log_signal.emit(f"Error: {str(e)}")
            self.finished_signal.emit(False, f"Error: {str(e)}")


class ExcelPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ExcelPage")
        self.selected_tool = None
        self.worker = None
        
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(25)
        
        # Header
        header_label = QLabel("Excel Automation")
        header_label.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: #ffffff;
            padding: 10px 0;
        """)
        main_layout.addWidget(header_label)
        
        # Content layout (split into left and right)
        content_layout = QHBoxLayout()
        content_layout.setSpacing(30)
        
        # Left panel - Tools and Parameters
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setSpacing(20)
        
        # Tool Search
        search_group = QGroupBox()
        search_group.setStyleSheet("""
            QGroupBox {
                border: none;
                background: transparent;
            }
        """)
        search_layout = QVBoxLayout(search_group)
        search_layout.setContentsMargins(0, 0, 0, 0)
        
        search_label = QLabel("Search Tools")
        search_label.setStyleSheet("""
            font-size: 14px;
            font-weight: 600;
            color: #a6adc8;
        """)
        search_layout.addWidget(search_label)
        
        self.tool_search = QLineEdit()
        self.tool_search.setPlaceholderText("Search for a tool...")
        self.tool_search.setStyleSheet("""
            QLineEdit {
                padding: 12px;
                border: 2px solid #313244;
                border-radius: 8px;
                background: #1e1e2e;
                color: #cdd6f4;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 2px solid #89b4fa;
            }
        """)
        self.tool_search.textChanged.connect(self.filter_tools)
        search_layout.addWidget(self.tool_search)
        
        left_layout.addWidget(search_group)
        
        # Tool Categories
        tools_group = QGroupBox("Tools")
        tools_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: 600;
                color: #cdd6f4;
                border: 2px solid #313244;
                border-radius: 12px;
                margin-top: 15px;
                padding-top: 15px;
                background: #1e1e2e;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 5px;
            }
        """)
        tools_layout = QVBoxLayout(tools_group)
        tools_layout.setSpacing(8)
        
        # Tool buttons organized by category
        self.tool_buttons = {}
        
        # Sheet Operations Category
        cat_label = QLabel("Sheet Operations")
        cat_label.setStyleSheet("""
            font-size: 13px;
            font-weight: 600;
            color: #89b4fa;
            padding: 8px 0 4px 0;
        """)
        tools_layout.addWidget(cat_label)
        
        sheet_tools = ["Rename Sheet", "Copy Sheet"]
        for tool in sheet_tools:
            btn = self.create_tool_button(tool)
            self.tool_buttons[tool] = btn
            tools_layout.addWidget(btn)
        
        # File Operations Category
        cat_label_file = QLabel("File Operations")
        cat_label_file.setStyleSheet("""
            font-size: 13px;
            font-weight: 600;
            color: #89b4fa;
            padding: 12px 0 4px 0;
        """)
        tools_layout.addWidget(cat_label_file)
        
        file_tools = ["Merge Multiple Files", "Merge Worksheets"]
        for tool in file_tools:
            btn = self.create_tool_button(tool)
            self.tool_buttons[tool] = btn
            tools_layout.addWidget(btn)
        
        # Data Operations Category
        cat_label2 = QLabel("Data Operations")
        cat_label2.setStyleSheet("""
            font-size: 13px;
            font-weight: 600;
            color: #89b4fa;
            padding: 12px 0 4px 0;
        """)
        tools_layout.addWidget(cat_label2)
        
        data_tools = ["Delete Columns", "Remove Duplicate Rows"]
        for tool in data_tools:
            btn = self.create_tool_button(tool)
            self.tool_buttons[tool] = btn
            tools_layout.addWidget(btn)
        
        # Formatting Category
        cat_label3 = QLabel("Formatting")
        cat_label3.setStyleSheet("""
            font-size: 13px;
            font-weight: 600;
            color: #89b4fa;
            padding: 12px 0 4px 0;
        """)
        tools_layout.addWidget(cat_label3)
        
        format_tools = ["Auto Column Width"]
        for tool in format_tools:
            btn = self.create_tool_button(tool)
            self.tool_buttons[tool] = btn
            tools_layout.addWidget(btn)
        
        left_layout.addWidget(tools_group)
        
        # Tool Parameters (only shown when tool selected)
        self.params_group = QGroupBox("Tool Parameters")
        self.params_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: 600;
                color: #cdd6f4;
                border: 2px solid #313244;
                border-radius: 12px;
                margin-top: 15px;
                padding-top: 15px;
                background: #1e1e2e;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 5px;
            }
        """)
        self.params_layout = QVBoxLayout(self.params_group)
        self.params_layout.setSpacing(15)
        self.params_layout.addWidget(QLabel("Select a tool to see parameters"))
        self.params_group.hide()
        
        left_layout.addWidget(self.params_group)
        left_layout.addStretch()
        
        # Right panel - Folders and Progress
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setSpacing(20)
        
        # Folder Selection
        folder_group = QGroupBox("Folders")
        folder_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: 600;
                color: #cdd6f4;
                border: 2px solid #313244;
                border-radius: 12px;
                margin-top: 15px;
                padding-top: 15px;
                background: #1e1e2e;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 5px;
            }
        """)
        folder_layout = QVBoxLayout(folder_group)
        folder_layout.setSpacing(15)
        
        # Input Folder
        input_label = QLabel("Input Folder")
        input_label.setStyleSheet("""
            font-size: 13px;
            font-weight: 600;
            color: #a6adc8;
        """)
        folder_layout.addWidget(input_label)
        
        input_folder_layout = QHBoxLayout()
        input_folder_layout.setSpacing(10)
        
        self.input_folder_edit = QLineEdit()
        self.input_folder_edit.setPlaceholderText("Select folder containing Excel files...")
        self.input_folder_edit.setReadOnly(True)
        self.input_folder_edit.setStyleSheet("""
            QLineEdit {
                padding: 12px;
                border: 2px solid #313244;
                border-radius: 8px;
                background: #181825;
                color: #cdd6f4;
                font-size: 14px;
            }
        """)
        input_folder_layout.addWidget(self.input_folder_edit)
        
        browse_input_btn = QPushButton("Browse")
        browse_input_btn.setStyleSheet("""
            QPushButton {
                padding: 12px 20px;
                background: #45475a;
                color: #cdd6f4;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #585b70;
            }
        """)
        browse_input_btn.clicked.connect(self.browse_input_folder)
        input_folder_layout.addWidget(browse_input_btn)
        
        folder_layout.addLayout(input_folder_layout)
        
        # Output Folder
        output_label = QLabel("Output Folder")
        output_label.setStyleSheet("""
            font-size: 13px;
            font-weight: 600;
            color: #a6adc8;
        """)
        folder_layout.addWidget(output_label)
        
        output_folder_layout = QHBoxLayout()
        output_folder_layout.setSpacing(10)
        
        self.output_folder_edit = QLineEdit()
        self.output_folder_edit.setPlaceholderText("Select output folder...")
        self.output_folder_edit.setReadOnly(True)
        self.output_folder_edit.setStyleSheet("""
            QLineEdit {
                padding: 12px;
                border: 2px solid #313244;
                border-radius: 8px;
                background: #181825;
                color: #cdd6f4;
                font-size: 14px;
            }
        """)
        output_folder_layout.addWidget(self.output_folder_edit)
        
        browse_output_btn = QPushButton("Browse")
        browse_output_btn.setStyleSheet("""
            QPushButton {
                padding: 12px 20px;
                background: #45475a;
                color: #cdd6f4;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #585b70;
            }
        """)
        browse_output_btn.clicked.connect(self.browse_output_folder)
        output_folder_layout.addWidget(browse_output_btn)
        
        folder_layout.addLayout(output_folder_layout)
        
        right_layout.addWidget(folder_group)
        
        # Execute Button
        self.execute_btn = QPushButton("Execute Tool")
        self.execute_btn.setEnabled(False)
        self.execute_btn.setStyleSheet("""
            QPushButton {
                padding: 18px;
                background: #89b4fa;
                color: #1e1e2e;
                border: none;
                border-radius: 12px;
                font-size: 16px;
                font-weight: 700;
            }
            QPushButton:hover {
                background: #b4befe;
            }
            QPushButton:disabled {
                background: #45475a;
                color: #6c7086;
            }
        """)
        self.execute_btn.clicked.connect(self.execute_tool)
        right_layout.addWidget(self.execute_btn)
        
        # Progress Stats
        progress_group = QGroupBox("Progress")
        progress_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: 600;
                color: #cdd6f4;
                border: 2px solid #313244;
                border-radius: 12px;
                margin-top: 15px;
                padding-top: 15px;
                background: #1e1e2e;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 5px;
            }
        """)
        progress_layout = QGridLayout(progress_group)
        progress_layout.setSpacing(15)
        
        # Stats cards
        self.total_label = self.create_stat_card("Total Files", "0")
        self.processed_label = self.create_stat_card("Processed", "0")
        self.success_label = self.create_stat_card("Success", "0")
        self.failed_label = self.create_stat_card("Failed", "0")
        
        progress_layout.addWidget(self.total_label, 0, 0)
        progress_layout.addWidget(self.processed_label, 0, 1)
        progress_layout.addWidget(self.success_label, 1, 0)
        progress_layout.addWidget(self.failed_label, 1, 1)
        
        right_layout.addWidget(progress_group)
        
        # Progress Bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #313244;
                border-radius: 8px;
                background: #181825;
                text-align: center;
                color: #cdd6f4;
                font-size: 13px;
                font-weight: 600;
                height: 25px;
            }
            QProgressBar::chunk {
                background: #89b4fa;
                border-radius: 6px;
            }
        """)
        right_layout.addWidget(self.progress_bar)
        
        # Status
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("""
            font-size: 14px;
            color: #a6adc8;
            padding: 5px 0;
        """)
        self.status_label.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(self.status_label)
        
        # Log Panel
        log_group = QGroupBox("Live Log")
        log_group.setStyleSheet("""
            QGroupBox {
                font-size: 16px;
                font-weight: 600;
                color: #cdd6f4;
                border: 2px solid #313244;
                border-radius: 12px;
                margin-top: 15px;
                padding-top: 15px;
                background: #1e1e2e;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 5px;
            }
        """)
        log_layout = QVBoxLayout(log_group)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMinimumHeight(200)
        self.log_text.setStyleSheet("""
            QTextEdit {
                background: #181825;
                border: 2px solid #313244;
                border-radius: 8px;
                color: #cdd6f4;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 12px;
                padding: 10px;
            }
        """)
        log_layout.addWidget(self.log_text)
        
        right_layout.addWidget(log_group)
        
        # Add panels to content layout
        content_layout.addWidget(left_panel, 1)
        content_layout.addWidget(right_panel, 1)
        
        main_layout.addLayout(content_layout)
    
    def create_tool_button(self, tool_name):
        btn = QPushButton(tool_name)
        btn.setStyleSheet("""
            QPushButton {
                padding: 12px 16px;
                background: #313244;
                color: #cdd6f4;
                border: 2px solid #313244;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 500;
                text-align: left;
            }
            QPushButton:hover {
                background: #45475a;
                border: 2px solid #585b70;
            }
            QPushButton:checked {
                background: #89b4fa;
                color: #1e1e2e;
                border: 2px solid #89b4fa;
                font-weight: 600;
            }
        """)
        btn.setCheckable(True)
        btn.clicked.connect(lambda: self.on_tool_clicked(tool_name, btn))
        return btn
    
    def create_stat_card(self, label, value):
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: #181825;
                border: 2px solid #313244;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        layout = QVBoxLayout(card)
        layout.setSpacing(5)
        
        label_widget = QLabel(label)
        label_widget.setStyleSheet("""
            font-size: 12px;
            font-weight: 600;
            color: #a6adc8;
        """)
        label_widget.setAlignment(Qt.AlignCenter)
        layout.addWidget(label_widget)
        
        value_widget = QLabel(value)
        value_widget.setStyleSheet("""
            font-size: 24px;
            font-weight: 700;
            color: #89b4fa;
        """)
        value_widget.setAlignment(Qt.AlignCenter)
        layout.addWidget(value_widget)
        
        return card
    
    def filter_tools(self, search_text):
        search_text = search_text.lower()
        for tool_name, btn in self.tool_buttons.items():
            if search_text in tool_name.lower():
                btn.show()
            else:
                btn.hide()
    
    def on_tool_clicked(self, tool_name, btn):
        # Uncheck all other buttons
        for other_btn in self.tool_buttons.values():
            if other_btn != btn:
                other_btn.setChecked(False)
        
        # Check if this button was just unchecked
        if not btn.isChecked():
            self.selected_tool = None
            self.params_group.hide()
            self.execute_btn.setEnabled(False)
            return
        
        # Select this tool
        self.selected_tool = tool_name
        self.show_tool_parameters(tool_name)
        self.params_group.show()
        
        # Enable execute if folders are selected
        if self.input_folder_edit.text() and self.output_folder_edit.text():
            self.execute_btn.setEnabled(True)
    
    def show_tool_parameters(self, tool_name):
        # Clear previous parameters
        for i in reversed(range(self.params_layout.count())):
            widget = self.params_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
        
        if tool_name == "Delete Columns":
            self.create_delete_columns_params()
        elif tool_name == "Rename Sheet":
            self.create_rename_sheet_params()
        elif tool_name == "Copy Sheet":
            self.create_copy_sheet_params()
        elif tool_name == "Remove Duplicate Rows":
            self.create_remove_duplicates_params()
        elif tool_name == "Auto Column Width":
            self.create_auto_column_width_params()
        elif tool_name == "Merge Multiple Files":
            self.create_merge_files_params()
        elif tool_name == "Merge Worksheets":
            self.create_merge_worksheets_params()
    
    def create_delete_columns_params(self):
        form = QFormLayout()
        form.setSpacing(12)
        
        self.cols_input = QLineEdit()
        self.cols_input.setPlaceholderText("e.g., A,C,E or 1,3,5")
        self.cols_input.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #313244;
                border-radius: 6px;
                background: #181825;
                color: #cdd6f4;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 2px solid #89b4fa;
            }
        """)
        form.addRow("Columns to Delete:", self.cols_input)
        
        self.params_layout.addLayout(form)
    
    def create_rename_sheet_params(self):
        form = QFormLayout()
        form.setSpacing(12)
        
        self.old_sheet_name = QLineEdit()
        self.old_sheet_name.setPlaceholderText("Current sheet name")
        self.old_sheet_name.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #313244;
                border-radius: 6px;
                background: #181825;
                color: #cdd6f4;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 2px solid #89b4fa;
            }
        """)
        form.addRow("Old Sheet Name:", self.old_sheet_name)
        
        self.new_sheet_name = QLineEdit()
        self.new_sheet_name.setPlaceholderText("New sheet name")
        self.new_sheet_name.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #313244;
                border-radius: 6px;
                background: #181825;
                color: #cdd6f4;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 2px solid #89b4fa;
            }
        """)
        form.addRow("New Sheet Name:", self.new_sheet_name)
        
        self.params_layout.addLayout(form)
    
    def create_copy_sheet_params(self):
        form = QFormLayout()
        form.setSpacing(12)
        
        self.source_sheet = QLineEdit()
        self.source_sheet.setPlaceholderText("Source sheet name")
        self.source_sheet.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #313244;
                border-radius: 6px;
                background: #181825;
                color: #cdd6f4;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 2px solid #89b4fa;
            }
        """)
        form.addRow("Source Sheet:", self.source_sheet)
        
        self.new_sheet_copy = QLineEdit()
        self.new_sheet_copy.setPlaceholderText("New sheet name")
        self.new_sheet_copy.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #313244;
                border-radius: 6px;
                background: #181825;
                color: #cdd6f4;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 2px solid #89b4fa;
            }
        """)
        form.addRow("New Sheet Name:", self.new_sheet_copy)
        
        self.params_layout.addLayout(form)
    
    def create_remove_duplicates_params(self):
        form = QFormLayout()
        form.setSpacing(12)
        
        self.check_header = QCheckBox("First row is header")
        self.check_header.setChecked(True)
        self.check_header.setStyleSheet("""
            QCheckBox {
                color: #cdd6f4;
                font-size: 13px;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #313244;
                border-radius: 4px;
                background: #181825;
            }
            QCheckBox::indicator:checked {
                background: #89b4fa;
                border: 2px solid #89b4fa;
            }
        """)
        form.addRow(self.check_header)
        
        self.cols_to_check = QLineEdit()
        self.cols_to_check.setPlaceholderText("Columns to check (leave blank for all)")
        self.cols_to_check.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #313244;
                border-radius: 6px;
                background: #181825;
                color: #cdd6f4;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 2px solid #89b4fa;
            }
        """)
        form.addRow("Columns to Check:", self.cols_to_check)
        
        self.params_layout.addLayout(form)
    
    def create_auto_column_width_params(self):
        form = QFormLayout()
        form.setSpacing(12)
        
        self.sheet_name_width = QLineEdit()
        self.sheet_name_width.setPlaceholderText("Sheet name (leave blank for all)")
        self.sheet_name_width.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #313244;
                border-radius: 6px;
                background: #181825;
                color: #cdd6f4;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 2px solid #89b4fa;
            }
        """)
        form.addRow("Sheet Name:", self.sheet_name_width)
        
        self.params_layout.addLayout(form)
    
    def create_merge_files_params(self):
        form = QFormLayout()
        form.setSpacing(12)
        
        self.merge_sheet_name = QLineEdit()
        self.merge_sheet_name.setPlaceholderText("Specific sheet name (leave blank for all)")
        self.merge_sheet_name.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #313244;
                border-radius: 6px;
                background: #181825;
                color: #cdd6f4;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 2px solid #89b4fa;
            }
        """)
        form.addRow("Sheet Name (optional):", self.merge_sheet_name)
        
        info_label = QLabel("Merges all Excel files in the input folder into one workbook.")
        info_label.setStyleSheet("""
            font-size: 11px;
            color: #a6adc8;
            padding: 5px 0;
        """)
        form.addRow(info_label)
        
        self.params_layout.addLayout(form)
    
    def create_merge_worksheets_params(self):
        form = QFormLayout()
        form.setSpacing(12)
        
        self.merge_sheet_names = QLineEdit()
        self.merge_sheet_names.setPlaceholderText("e.g., Sheet1,Sheet2,Sheet3 (leave blank for all)")
        self.merge_sheet_names.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #313244;
                border-radius: 6px;
                background: #181825;
                color: #cdd6f4;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 2px solid #89b4fa;
            }
        """)
        form.addRow("Sheet Names (comma-separated):", self.merge_sheet_names)
        
        self.merge_target_sheet = QLineEdit()
        self.merge_target_sheet.setPlaceholderText("Merged")
        self.merge_target_sheet.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #313244;
                border-radius: 6px;
                background: #181825;
                color: #cdd6f4;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 2px solid #89b4fa;
            }
        """)
        form.addRow("Target Sheet Name:", self.merge_target_sheet)
        
        self.merge_has_header = QCheckBox("First row is header")
        self.merge_has_header.setChecked(True)
        self.merge_has_header.setStyleSheet("""
            QCheckBox {
                color: #cdd6f4;
                font-size: 13px;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #313244;
                border-radius: 4px;
                background: #181825;
            }
            QCheckBox::indicator:checked {
                background: #89b4fa;
                border: 2px solid #89b4fa;
            }
        """)
        form.addRow(self.merge_has_header)
        
        info_label = QLabel("Merges multiple worksheets into a single worksheet.")
        info_label.setStyleSheet("""
            font-size: 11px;
            color: #a6adc8;
            padding: 5px 0;
        """)
        form.addRow(info_label)
        
        self.params_layout.addLayout(form)
    
    def browse_input_folder(self):
        folder_path = QFileDialog.getExistingDirectory(
            self, "Select Input Folder"
        )
        if folder_path:
            self.input_folder_edit.setText(folder_path)
            if self.selected_tool and self.output_folder_edit.text():
                self.execute_btn.setEnabled(True)
    
    def browse_output_folder(self):
        folder_path = QFileDialog.getExistingDirectory(
            self, "Select Output Folder"
        )
        if folder_path:
            self.output_folder_edit.setText(folder_path)
            if self.selected_tool and self.input_folder_edit.text():
                self.execute_btn.setEnabled(True)
    
    def get_tool_params(self):
        params = {}
        
        if self.selected_tool == "Delete Columns":
            params["columns"] = self.cols_input.text()
        elif self.selected_tool == "Rename Sheet":
            params["old_name"] = self.old_sheet_name.text()
            params["new_name"] = self.new_sheet_name.text()
        elif self.selected_tool == "Copy Sheet":
            params["source_sheet"] = self.source_sheet.text()
            params["new_sheet"] = self.new_sheet_copy.text()
        elif self.selected_tool == "Remove Duplicate Rows":
            params["has_header"] = self.check_header.isChecked()
            params["columns"] = self.cols_to_check.text()
        elif self.selected_tool == "Auto Column Width":
            params["sheet_name"] = self.sheet_name_width.text()
        elif self.selected_tool == "Merge Multiple Files":
            params["sheet_name"] = self.merge_sheet_name.text()
        
        return params
    
    def execute_tool(self):
        input_folder = self.input_folder_edit.text()
        output_folder = self.output_folder_edit.text()
        
        if not input_folder:
            self.log_text.append("Error: Please select an input folder!")
            return
        
        if not output_folder:
            self.log_text.append("Error: Please select an output folder!")
            return
        
        if not self.selected_tool:
            self.log_text.append("Error: Please select a tool!")
            return
        
        # Check if worker is already running
        if self.worker is not None and self.worker.isRunning():
            self.log_text.append("Error: A task is already running. Please wait for it to complete.")
            return
        
        params = self.get_tool_params()
        
        self.log_text.clear()
        self.progress_bar.setValue(0)
        
        # Reset stats
        self.update_stat_card(self.total_label, "0")
        self.update_stat_card(self.processed_label, "0")
        self.update_stat_card(self.success_label, "0")
        self.update_stat_card(self.failed_label, "0")
        
        self.worker = ExcelWorker(self.selected_tool, input_folder, output_folder, params)
        self.worker.log_signal.connect(self.log_text.append)
        self.worker.progress_signal.connect(self.progress_bar.setValue)
        self.worker.status_signal.connect(self.status_label.setText)
        self.worker.finished_signal.connect(self.on_finished)
        self.worker.stats_signal.connect(self.update_stats)
        
        self.worker.start()
        self.execute_btn.setEnabled(False)
    
    def update_stat_card(self, card, value):
        layout = card.layout()
        value_widget = layout.itemAt(1).widget()
        value_widget.setText(value)
    
    def update_stats(self, total, processed, success, failed):
        self.update_stat_card(self.total_label, str(total))
        self.update_stat_card(self.processed_label, str(processed))
        self.update_stat_card(self.success_label, str(success))
        self.update_stat_card(self.failed_label, str(failed))
    
    def on_finished(self, success, message):
        self.status_label.setText(message)
        if success:
            self.progress_bar.setValue(100)
            self.log_text.append(f"\n✅ {message}")
        else:
            self.log_text.append(f"\n❌ {message}")
        
        # Clean up worker
        if self.worker is not None:
            self.worker.deleteLater()
            self.worker = None
        
        self.execute_btn.setEnabled(True)
