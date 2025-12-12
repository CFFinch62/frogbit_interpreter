import os
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                           QTextEdit, QPushButton, QFileDialog, QSplitter,
                           QMenuBar, QMenu, QStatusBar, QDialog, QMessageBox,
                           QInputDialog, QLineEdit, QListWidget, QListWidgetItem,
                           QLabel, QApplication, QDockWidget)
from PyQt6.QtCore import Qt, QProcess, QTimer
from PyQt6.QtGui import QFont, QAction, QKeySequence, QIcon

from ..core import Lexer, Parser, Interpreter, Variable
from .highlighter import PseudocodeHighlighter
from .dialogs import InputDialog
from .settings_dialog import SettingsManager, SettingsDialog
from .code_editor import EnhancedCodeEditor
from .project_manager import ProjectManager
from .file_browser import FileBrowserWidget
from .stream_viewer import StreamViewerWidget
from .file_preview_widget import FilePreviewWidget

# SCAT integration removed - not needed for Frogbit

# Main Application Window
class PseudocodeIDE(QMainWindow):
    def __init__(self):
        super().__init__()

        # Initialize settings manager
        self.settings_manager = SettingsManager()

        # Window properties
        self.setWindowTitle("Frogbit IDE - Text Processing Language")
        self.setGeometry(100, 100, 1200, 800)

        # Center the window on screen
        self._center_window()

        # Set window icon (when created)
        icon_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "frogbit_icon.png")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # Current file path and project
        self.current_file = None
        self.current_project = None
        self.cwd = os.getcwd()

        # Create interpreter
        self.interpreter = Interpreter()
        self.interpreter.cwd = self.cwd

        # Interactive execution attributes
        self.process = None
        self.current_output = ""
        self.waiting_for_input = False
        self.last_output_time = 0

        # Execution state tracking
        self.is_running = False
        self.execution_mode = None  # 'normal' or 'interactive'

        # Timer for input detection
        self.input_detection_timer = QTimer()
        self.input_detection_timer.setSingleShot(True)
        self.input_detection_timer.timeout.connect(self.check_for_input_wait)

        # ANSI escape sequence pattern for cleaning output
        import re
        self.ansi_escape_pattern = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')

        # Initialize project manager
        self.project_manager = ProjectManager()

        # Connect project manager signals
        self.project_manager.project_created.connect(self.on_project_created)
        self.project_manager.project_loaded.connect(self.on_project_loaded)
        self.project_manager.project_deleted.connect(self.on_project_deleted)

        # Initialize UI
        self.init_ui()
        
        # Create Stream Viewer dock widget
        self.create_stream_viewer_dock()

        # Load projects and apply initial settings
        self.refresh_projects()
        self.apply_settings()

    def init_ui(self):
        """Initialize the user interface"""
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QHBoxLayout(central_widget)

        # Create main horizontal splitter
        main_splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left panel for project management
        left_panel = QWidget()
        left_panel.setStyleSheet("""
            QWidget {
                background-color: #000000;
                color: #FFFFFF;
            }
        """)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(5, 5, 5, 5)

        # Project browser section
        project_label = QLabel("Projects")
        project_label.setStyleSheet("""
            font-weight: bold;
            font-size: 12px;
            margin: 5px 0px;
            color: #FFFFFF;
            background-color: #000000;
        """)
        left_layout.addWidget(project_label)

        # Project list widget
        self.project_browser = QListWidget()
        self.project_browser.setMaximumHeight(150)
        self.project_browser.setStyleSheet("""
            QListWidget {
                background-color: #000000;
                color: #FFFFFF;
                border: 1px solid #333333;
                selection-background-color: #444444;
            }
            QListWidget::item {
                padding: 4px;
                border-bottom: 1px solid #222222;
            }
            QListWidget::item:selected {
                background-color: #444444;
                color: #FFFFFF;
            }
            QListWidget::item:hover {
                background-color: #333333;
            }
        """)
        self.project_browser.currentItemChanged.connect(self.on_project_selected)
        left_layout.addWidget(self.project_browser)

        # Project buttons
        project_buttons = QHBoxLayout()
        self.new_project_btn = QPushButton("New")
        self.delete_project_btn = QPushButton("Delete")

        # Style project buttons
        button_style = """
            QPushButton {
                background-color: #333333;
                color: #FFFFFF;
                border: 1px solid #555555;
                padding: 5px 10px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #444444;
            }
            QPushButton:pressed {
                background-color: #222222;
            }
        """
        self.new_project_btn.setStyleSheet(button_style)
        self.delete_project_btn.setStyleSheet(button_style)

        self.new_project_btn.clicked.connect(self.create_new_project)
        self.delete_project_btn.clicked.connect(self.delete_project)

        project_buttons.addWidget(self.new_project_btn)
        project_buttons.addWidget(self.delete_project_btn)
        left_layout.addLayout(project_buttons)

        # File browser section
        file_label = QLabel("Files")
        file_label.setStyleSheet("""
            font-weight: bold;
            font-size: 12px;
            margin: 5px 0px;
            color: #FFFFFF;
            background-color: #000000;
        """)
        left_layout.addWidget(file_label)

        # File browser widget
        self.file_browser = FileBrowserWidget()
        # Apply black background styling to file browser
        self.file_browser.setStyleSheet("""
            QWidget {
                background-color: #000000;
                color: #FFFFFF;
            }
            QTreeView {
                background-color: #000000;
                color: #FFFFFF;
                border: 1px solid #333333;
                selection-background-color: #444444;
            }
            QTreeView::item {
                padding: 2px;
                border-bottom: 1px solid #111111;
            }
            QTreeView::item:selected {
                background-color: #444444;
                color: #FFFFFF;
            }
            QTreeView::item:hover {
                background-color: #333333;
            }
            QPushButton {
                background-color: #333333;
                color: #FFFFFF;
                border: 1px solid #555555;
                padding: 3px 8px;
                border-radius: 3px;
            }
            QPushButton:hover {
                background-color: #444444;
            }
            QPushButton:pressed {
                background-color: #222222;
            }
        """)
        self.file_browser.file_opened.connect(self.open_file_from_browser)
        self.file_browser.file_selected.connect(self.on_file_selected)
        left_layout.addWidget(self.file_browser)

        left_panel.setMinimumWidth(300)
        left_panel.setMaximumWidth(400)

        # Right panel for code editing
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        # Create code editor
        self.code_editor = EnhancedCodeEditor()
        self.code_editor.setFont(QFont("Courier New", 10))
        self.code_editor.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        self.code_editor.setPlaceholderText("Enter your Frogbit code here...")

        # Apply syntax highlighting
        self.highlighter = PseudocodeHighlighter(self.code_editor.document())

        # Create output panel container
        output_panel = QWidget()
        output_layout = QVBoxLayout(output_panel)
        output_layout.setContentsMargins(0, 0, 0, 0)

        # Create horizontal splitter for input/output file previews
        self.file_preview_splitter = QSplitter(Qt.Orientation.Horizontal)

        # Create input file preview widget (left side)
        self.input_preview = FilePreviewWidget("Input Files")
        self.file_preview_splitter.addWidget(self.input_preview)

        # Create output file preview widget (right side)
        self.output_preview = FilePreviewWidget("Output Files")
        self.file_preview_splitter.addWidget(self.output_preview)

        # Set equal sizes for both panes
        self.file_preview_splitter.setSizes([400, 400])

        output_layout.addWidget(self.file_preview_splitter)

        # Create error/message console (small area at bottom)
        self.error_console = QTextEdit()
        self.error_console.setFont(QFont("Courier New", 9))
        self.error_console.setReadOnly(True)
        self.error_console.setMaximumHeight(100)
        self.error_console.setPlaceholderText("Errors and messages will appear here...")
        output_layout.addWidget(self.error_console)

        # Input section for interactive programs (hidden by default)
        self.input_widget = QWidget()
        self.input_widget.setStyleSheet("background-color: #2A2A2A; border: 1px solid #555555; padding: 5px;")
        self.input_widget.setVisible(False)  # Hidden by default

        input_layout = QHBoxLayout(self.input_widget)
        input_layout.setContentsMargins(5, 5, 5, 5)

        # Input prompt label
        input_prompt_label = QLabel("Input:")
        input_prompt_label.setStyleSheet("color: #FFFFFF; background-color: #333333; padding: 5px; border: none;")
        input_layout.addWidget(input_prompt_label)

        # Input field
        self.input_field = QLineEdit()
        self.input_field.setStyleSheet("""
            QLineEdit {
                background-color: #2D2D2D;
                color: #FFFFFF;
                border: 1px solid #555555;
                padding: 5px;
                font-family: 'Courier New', monospace;
                font-size: 12px;
            }
        """)
        self.input_field.returnPressed.connect(self.send_input)
        input_layout.addWidget(self.input_field)

        # Send input button
        self.send_input_button = QPushButton("Send")
        self.send_input_button.setStyleSheet("""
            QPushButton {
                background-color: #333333;
                color: #FFFFFF;
                border: 1px solid #555555;
                padding: 5px 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #444444;
            }
            QPushButton:pressed {
                background-color: #222222;
            }
        """)
        self.send_input_button.clicked.connect(self.send_input)
        input_layout.addWidget(self.send_input_button)

        output_layout.addWidget(self.input_widget)

        # Create splitter (orientation will be set based on settings)
        self.splitter = QSplitter()
        self.splitter.addWidget(self.code_editor)
        self.splitter.addWidget(output_panel)

        right_layout.addWidget(self.splitter)

        # Button layout
        button_layout = QHBoxLayout()

        # Run button
        self.run_button = QPushButton("Run")
        self.run_button.clicked.connect(self.run_code)
        button_layout.addWidget(self.run_button)

        # Stop button
        self.stop_button = QPushButton("Stop")
        self.stop_button.clicked.connect(self.stop_code)
        self.stop_button.setEnabled(False)  # Disabled by default
        button_layout.addWidget(self.stop_button)

        # Clear output button
        self.clear_button = QPushButton("Clear Output")
        self.clear_button.clicked.connect(self.clear_output)
        button_layout.addWidget(self.clear_button)

        right_layout.addLayout(button_layout)

        # Add panels to main splitter
        main_splitter.addWidget(left_panel)
        main_splitter.addWidget(right_panel)

        # Set initial splitter sizes (25% left panel, 75% right panel)
        main_splitter.setSizes([300, 900])

        # Add main splitter to layout
        main_layout.addWidget(main_splitter)

        # Create menu bar
        self.create_menu_bar()

        # Create status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")

    def create_menu_bar(self):
        """Create the menu bar with all actions"""
        menu_bar = self.menuBar()

        # File menu
        file_menu = menu_bar.addMenu("&File")

        # New action
        new_action = QAction("&New", self)
        new_action.setShortcut(QKeySequence.StandardKey.New)
        new_action.triggered.connect(self.new_file)
        file_menu.addAction(new_action)

        # Open action
        open_action = QAction("&Open", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self.open_file)
        file_menu.addAction(open_action)

        # Save action
        save_action = QAction("&Save", self)
        save_action.setShortcut(QKeySequence.StandardKey.Save)
        save_action.triggered.connect(self.save_file)
        file_menu.addAction(save_action)

        # Save As action
        save_as_action = QAction("Save &As", self)
        save_as_action.setShortcut(QKeySequence.StandardKey.SaveAs)
        save_as_action.triggered.connect(self.save_file_as)
        file_menu.addAction(save_as_action)

        file_menu.addSeparator()

        # Project submenu
        project_menu = file_menu.addMenu("&Project")

        # New project action
        new_project_action = QAction("&New Project", self)
        new_project_action.setShortcut("Ctrl+Shift+N")
        new_project_action.triggered.connect(self.create_new_project)
        project_menu.addAction(new_project_action)

        project_menu.addSeparator()

        # Delete project action
        delete_project_action = QAction("&Delete Project", self)
        delete_project_action.triggered.connect(self.delete_project)
        project_menu.addAction(delete_project_action)

        file_menu.addSeparator()

        # Exit action
        exit_action = QAction("E&xit", self)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Edit menu
        edit_menu = menu_bar.addMenu("&Edit")

        # Undo action
        undo_action = QAction("&Undo", self)
        undo_action.setShortcut(QKeySequence.StandardKey.Undo)
        undo_action.triggered.connect(self.code_editor.undo)
        edit_menu.addAction(undo_action)

        # Redo action
        redo_action = QAction("&Redo", self)
        redo_action.setShortcut(QKeySequence.StandardKey.Redo)
        redo_action.triggered.connect(self.code_editor.redo)
        edit_menu.addAction(redo_action)

        edit_menu.addSeparator()

        # Cut action
        cut_action = QAction("Cu&t", self)
        cut_action.setShortcut(QKeySequence.StandardKey.Cut)
        cut_action.triggered.connect(self.code_editor.cut)
        edit_menu.addAction(cut_action)

        # Copy action
        copy_action = QAction("&Copy", self)
        copy_action.setShortcut(QKeySequence.StandardKey.Copy)
        copy_action.triggered.connect(self.code_editor.copy)
        edit_menu.addAction(copy_action)

        # Paste action
        paste_action = QAction("&Paste", self)
        paste_action.setShortcut(QKeySequence.StandardKey.Paste)
        paste_action.triggered.connect(self.code_editor.paste)
        edit_menu.addAction(paste_action)

        edit_menu.addSeparator()

        # Indent action
        indent_action = QAction("&Indent", self)
        indent_action.setShortcut("Tab")
        indent_action.triggered.connect(self.code_editor.indent_text)
        edit_menu.addAction(indent_action)

        # Dedent action
        dedent_action = QAction("&Dedent", self)
        dedent_action.setShortcut("Shift+Tab")
        dedent_action.triggered.connect(self.code_editor.dedent_text)
        edit_menu.addAction(dedent_action)

        edit_menu.addSeparator()

        # Find action
        find_action = QAction("&Find", self)
        find_action.setShortcut(QKeySequence.StandardKey.Find)
        find_action.triggered.connect(self.show_find)
        edit_menu.addAction(find_action)

        # Find and Replace action
        find_replace_action = QAction("Find && &Replace", self)
        find_replace_action.setShortcut(QKeySequence.StandardKey.Replace)
        find_replace_action.triggered.connect(self.show_find_replace)
        edit_menu.addAction(find_replace_action)

        # Run menu
        run_menu = menu_bar.addMenu("&Run")

        # Run action
        run_action = QAction("&Run", self)
        run_action.setShortcut("F5")
        run_action.triggered.connect(self.run_code)
        run_menu.addAction(run_action)

        # Stop action
        self.stop_action = QAction("&Stop", self)
        self.stop_action.setShortcut("Ctrl+C")
        self.stop_action.triggered.connect(self.stop_code)
        self.stop_action.setEnabled(False)  # Disabled by default
        run_menu.addAction(self.stop_action)

        run_menu.addSeparator()

        # Clear output action
        clear_action = QAction("&Clear Output", self)
        clear_action.triggered.connect(self.clear_output)
        run_menu.addAction(clear_action)

        # Tools menu
        tools_menu = menu_bar.addMenu("&Tools")

        # Pattern tester action
        pattern_tester_action = QAction("&Pattern Tester", self)
        pattern_tester_action.setShortcut("Ctrl+Shift+P")
        pattern_tester_action.triggered.connect(self.open_pattern_tester)
        tools_menu.addAction(pattern_tester_action)
        
        # Stream Viewer action
        self.stream_viewer_action = QAction("&Stream Viewer", self)
        self.stream_viewer_action.setCheckable(True)
        self.stream_viewer_action.setChecked(False)  # Hidden by default
        self.stream_viewer_action.triggered.connect(self.toggle_stream_viewer)
        tools_menu.addAction(self.stream_viewer_action)

        # View menu
        view_menu = menu_bar.addMenu("&View")

        # Console layout submenu
        layout_menu = view_menu.addMenu("Console &Layout")

        # Console below action
        console_below_action = QAction("Console &Below", self)
        console_below_action.setShortcut("Ctrl+Shift+B")
        console_below_action.triggered.connect(lambda: self.set_console_layout("bottom"))
        layout_menu.addAction(console_below_action)

        # Console right action
        console_right_action = QAction("Console &Right", self)
        console_right_action.setShortcut("Ctrl+Shift+R")
        console_right_action.triggered.connect(lambda: self.set_console_layout("right"))
        layout_menu.addAction(console_right_action)

        view_menu.addSeparator()
        


        # Settings action
        settings_action = QAction("&Settings", self)
        settings_action.triggered.connect(self.open_settings)
        view_menu.addAction(settings_action)

        # Help menu
        help_menu = menu_bar.addMenu("&Help")

        # About action
        about_action = QAction("&About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def new_file(self):
        """Create a new, empty file"""
        # Check if current file has unsaved changes
        if self.code_editor.document().isModified():
            reply = QMessageBox.question(
                self, "Unsaved Changes",
                "Do you want to save changes to the current file?",
                QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel
            )

            if reply == QMessageBox.StandardButton.Save:
                self.save_file()
            elif reply == QMessageBox.StandardButton.Cancel:
                return

        # Clear the editor
        self.code_editor.clear()
        self.code_editor.document().setModified(False)
        self.current_file = None
        self.setWindowTitle("Pseudocode Interpreter")
        self.status_bar.showMessage("New file created")

    def open_file(self):
        """Open a file and load its contents into the editor"""
        # Check if current file has unsaved changes
        if self.code_editor.document().isModified():
            reply = QMessageBox.question(
                self, "Unsaved Changes",
                "Do you want to save changes to the current file?",
                QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel
            )

            if reply == QMessageBox.StandardButton.Save:
                self.save_file()
            elif reply == QMessageBox.StandardButton.Cancel:
                return

        # Show file dialog to select a file
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open File", "", "All Files (*);;Text Files (*.txt);;Pseudocode Files (*.pseudo)"
        )

        if file_path:
            try:
                with open(file_path, 'r') as file:
                    content = file.read()

                self.code_editor.setPlainText(content)
                self.code_editor.document().setModified(False)
                self.current_file = file_path
                self.cwd = os.path.dirname(os.path.abspath(file_path))
                self.interpreter.cwd = self.cwd
                self.setWindowTitle(f"Pseudocode Interpreter - {os.path.basename(file_path)}")
                self.status_bar.showMessage(f"Opened {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to open file: {str(e)}")

    def save_file(self):
        """Save the current file"""
        if self.current_file:
            try:
                with open(self.current_file, 'w') as file:
                    file.write(self.code_editor.toPlainText())

                self.code_editor.document().setModified(False)
                self.status_bar.showMessage(f"Saved {self.current_file}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save file: {str(e)}")
        else:
            self.save_file_as()

    def save_file_as(self):
        """Save the current file with a new name"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save File As", "", "All Files (*);;Text Files (*.txt);;Pseudocode Files (*.pseudo)"
        )

        if file_path:
            try:
                with open(file_path, 'w') as file:
                    file.write(self.code_editor.toPlainText())

                self.code_editor.document().setModified(False)
                self.current_file = file_path
                self.cwd = os.path.dirname(os.path.abspath(file_path))
                self.interpreter.cwd = self.cwd
                self.setWindowTitle(f"Pseudocode Interpreter - {os.path.basename(file_path)}")
                self.status_bar.showMessage(f"Saved as {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save file: {str(e)}")

    def run_code(self):
        """Execute the code in the editor"""
        code = self.code_editor.toPlainText()

        if not code.strip():
            self.status_bar.showMessage("No code to run")
            return

        # Don't start new execution if already running
        if self.is_running:
            self.status_bar.showMessage("Code is already running")
            return

        # Frogbit doesn't have user input dialogs - INPUT is only for file I/O
        # Always use normal (non-interactive) execution mode
        self.execution_mode = 'normal'
        self.set_execution_state(True)
        self.run_normal_code(code)

    def _code_needs_input(self, code_content):
        """Check if the pseudocode contains INPUT statements that would require user interaction."""
        import re

        # Remove comments and strings to avoid false positives
        # Remove single-line comments (// style)
        code_without_comments = re.sub(r'//.*$', '', code_content, flags=re.MULTILINE)

        # Remove string literals (both single and double quotes)
        code_without_strings = re.sub(r'["\'].*?["\']', '', code_without_comments, flags=re.DOTALL)

        # Look for INPUT statements
        # This regex looks for INPUT keyword
        input_pattern = r'\bINPUT\b'

        # Check for INPUT statements in the cleaned code
        if re.search(input_pattern, code_without_strings, re.IGNORECASE):
            return True

        return False

    def run_normal_code(self, code):
        """Run code that doesn't require user input using the normal interpreter."""
        import io
        import sys

        self.status_bar.showMessage("Running code...")
        self.error_console.clear()

        # Clear previous file previews
        self.input_preview.clear_all()
        self.output_preview.clear_all()

        # Initialize file lists for tracking files to load after execution
        self._input_files_to_load = []
        self._output_files_to_load = []

        # Capture stdout and stderr to display in error console
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()
        sys.stdout = stdout_capture
        sys.stderr = stderr_capture

        try:
            # Set project directory if we have a current project
            if self.current_project:
                project_path = str(self.project_manager.projects_dir / self.current_project)
                self.interpreter.set_project_directory(project_path)
            elif self.cwd:
                # If no project but we have a cwd (file was opened), use that
                self.interpreter.set_project_directory(self.cwd)

            # Set up file I/O callbacks to auto-load files in preview panes
            self.interpreter.stream_manager.on_input_opened = self.on_input_file_opened
            self.interpreter.stream_manager.on_output_opened = self.on_output_file_opened

            # Set step callback for live updates
            self.interpreter.step_callback = self.on_interpreter_step
            
            # Create a custom version of input function for GUI dialogs
            original_input = self.interpreter.visit_input

            def gui_input(node):
                # Get variable name from node
                var_name = node.name

                # Create input dialog
                dialog = InputDialog("", self)
                result = ""

                if dialog.exec() == QDialog.DialogCode.Accepted:
                    result = dialog.get_input()
                else:
                    # User canceled, return empty string
                    result = ""

                # Try to convert to number if possible
                try:
                    value = Variable(float(result))
                except ValueError:
                    value = Variable(result)

                # Check if this is array access
                if hasattr(node, 'nodes') and node.nodes:
                    # This is array access: INPUT arr[index]
                    # Handle array assignment
                    if not self.interpreter.current_symbol_table.has(var_name):
                        raise Exception(f"Array '{var_name}' not defined")

                    array_var = self.interpreter.current_symbol_table.get(var_name)

                    if array_var.type != "list":
                        raise Exception(f"'{var_name}' is not an array")

                    # Get the array data
                    array_data = array_var.value.values

                    # Calculate the index
                    if len(node.nodes) == 1:
                        # One-dimensional array
                        index_val = self.interpreter.visit(node.nodes[0])
                        if index_val.type != "number":
                            raise Exception("Array index must be a number")

                        user_index = int(index_val.value.value)

                        # Handle array bounds if available
                        if hasattr(array_var, 'array_start') and hasattr(array_var, 'array_end'):
                            array_start = array_var.array_start
                            array_end = array_var.array_end

                            if user_index < array_start or user_index > array_end:
                                raise Exception(f"Array index {user_index} out of bounds (valid range: {array_start}:{array_end})")

                            # Convert to 0-based indexing
                            index = user_index - array_start
                        else:
                            # Fallback to old behavior (1-based indexing)
                            index = user_index - 1

                            if index < 0 or index >= len(array_data):
                                raise Exception(f"Array index {user_index} out of bounds")

                        # Assign the input value to the array element
                        array_data[index] = value

                    elif len(node.nodes) == 2:
                        # Two-dimensional array
                        row_val = self.interpreter.visit(node.nodes[0])
                        col_val = self.interpreter.visit(node.nodes[1])

                        if row_val.type != "number" or col_val.type != "number":
                            raise Exception("Array indices must be numbers")

                        row = int(row_val.value.value) - 1  # Convert to 0-based indexing
                        col = int(col_val.value.value) - 1

                        if row < 0 or row >= len(array_data):
                            raise Exception(f"Array row index {row + 1} out of bounds")

                        if not isinstance(array_data[row], Variable) or array_data[row].type != "list":
                            raise Exception("Invalid 2D array structure")

                        row_data = array_data[row].value.values

                        if col < 0 or col >= len(row_data):
                            raise Exception(f"Array column index {col + 1} out of bounds")

                        # Assign the input value to the array element
                        row_data[col] = value

                    else:
                        raise Exception("Arrays with more than 2 dimensions not supported")
                else:
                    # Simple variable INPUT
                    # Store the input value in the variable
                    self.interpreter.current_symbol_table.set(var_name, value)

                return value

            # Replace input function
            self.interpreter.visit_input = gui_input

            # Tokenize the code
            lexer = Lexer(code)
            tokens = lexer.generate_tokens()

            # Parse the tokens into an AST
            parser = Parser(tokens)
            ast = parser.parse()

            # Execute the AST
            result = self.interpreter.interpret(ast)

            self.status_bar.showMessage("Code executed successfully")

        except Exception as e:
            self.error_console.insertPlainText(f"Error: {str(e)}\n")
            self.status_bar.showMessage(f"Error executing code: {str(e)}")

        finally:
            # Restore stdout and stderr
            sys.stdout = old_stdout
            sys.stderr = old_stderr

            # Display captured stdout (shell command output, etc.)
            stdout_text = stdout_capture.getvalue()
            if stdout_text:
                self.error_console.insertPlainText(stdout_text)

            # Display captured stderr (errors, warnings)
            stderr_text = stderr_capture.getvalue()
            if stderr_text:
                # Use a different color for stderr if desired
                self.error_console.insertPlainText(stderr_text)

            # Restore original input function
            if 'original_input' in locals():
                self.interpreter.visit_input = original_input

            # Clear step callback
            self.interpreter.step_callback = None

            # Load input and output files into preview panes
            # (This happens after interpreter.interpret() which closes streams)
            self.load_input_files()
            self.load_output_files()

            # Reset execution state
            self.set_execution_state(False)

            # Final update of stream viewer
            self.update_stream_viewer()

            # Refresh file browser to show any newly created files
            self.file_browser.refresh()

    def run_interactive_code(self, code):
        """Run code that requires user input using QProcess for interactive execution."""
        import tempfile
        import time

        # Clear the error console and file previews
        self.error_console.clear()
        self.input_preview.clear_all()
        self.output_preview.clear_all()

        # Initialize file lists for tracking files to load after execution
        self._input_files_to_load = []
        self._output_files_to_load = []

        # Initialize process if not already created
        if self.process is None:
            self.process = QProcess()
            self.process.readyReadStandardOutput.connect(self.read_process_output)
            self.process.readyReadStandardError.connect(self.read_process_error)
            self.process.finished.connect(self.on_process_finished)

        # Clear previous output and reset state
        self.current_output = ""
        self.waiting_for_input = False

        # Show input controls immediately for interactive code
        self.show_input_controls()
        self.waiting_for_input = True

        # Start timing for input detection
        self.last_output_time = time.time()

        # Create temporary file for execution
        try:
            # Create a Python script that runs the pseudocode interpreter with proper input handling
            python_script = self._create_pseudocode_simulation_script(code)

            with tempfile.NamedTemporaryFile(suffix='.py', delete=False, mode='w', encoding='utf-8') as py_file:
                py_file.write(python_script)
                py_file_path = py_file.name

            # Start the Python process
            self.process.start("python3", [py_file_path])

            self.status_bar.showMessage("Running interactive code...")

        except Exception as e:
            self.error_console.insertPlainText(f"Error setting up interactive execution: {str(e)}\n")
            self.status_bar.showMessage(f"Error: {str(e)}")
            self.hide_input_controls()

    def _create_pseudocode_simulation_script(self, pseudocode):
        """Create a Python script that simulates pseudocode execution with proper input handling."""
        # Determine project directory
        project_dir = ""
        if self.current_project:
            project_dir = str(self.project_manager.projects_dir / self.current_project)
        elif self.cwd:
            project_dir = self.cwd

        return f'''
import sys
import os

# Add the PsIDE path to sys.path so we can import the interpreter
sys.path.append('{os.path.dirname(os.path.dirname(os.path.dirname(__file__)))}')

try:
    from pseudocode_interpreter.core import Lexer, Parser, Interpreter, Variable

    # The pseudocode to execute
    code = """{pseudocode}"""

    # Create interpreter with custom input/output functions
    interpreter = Interpreter()

    # Set project directory for file I/O
    project_dir = "{project_dir}"
    if project_dir:
        interpreter.set_project_directory(project_dir)

    def custom_input(node):
        var_name = node.name
        result = input()

        # Try to convert to number if possible
        try:
            value = Variable(float(result))
        except ValueError:
            value = Variable(result)

        # Check if this is array access
        if hasattr(node, 'nodes') and node.nodes:
            # This is array access: INPUT arr[index]
            # Handle array assignment
            if not interpreter.current_symbol_table.has(var_name):
                raise Exception(f"Array '{{var_name}}' not defined")

            array_var = interpreter.current_symbol_table.get(var_name)

            if array_var.type != "list":
                raise Exception(f"'{{var_name}}' is not an array")

            # Get the array data
            array_data = array_var.value.values

            # Calculate the index
            if len(node.nodes) == 1:
                # One-dimensional array
                index_val = interpreter.visit(node.nodes[0])
                if index_val.type != "number":
                    raise Exception("Array index must be a number")

                user_index = int(index_val.value.value)

                # Handle array bounds if available
                if hasattr(array_var, 'array_start') and hasattr(array_var, 'array_end'):
                    array_start = array_var.array_start
                    array_end = array_var.array_end

                    if user_index < array_start or user_index > array_end:
                        raise Exception(f"Array index {{user_index}} out of bounds (valid range: {{array_start}}:{{array_end}})")

                    # Convert to 0-based indexing
                    index = user_index - array_start
                else:
                    # Fallback to old behavior (1-based indexing)
                    index = user_index - 1

                    if index < 0 or index >= len(array_data):
                        raise Exception(f"Array index {{user_index}} out of bounds")

                # Assign the input value to the array element
                array_data[index] = value

            elif len(node.nodes) == 2:
                # Two-dimensional array
                row_val = interpreter.visit(node.nodes[0])
                col_val = interpreter.visit(node.nodes[1])

                if row_val.type != "number" or col_val.type != "number":
                    raise Exception("Array indices must be numbers")

                row = int(row_val.value.value) - 1  # Convert to 0-based indexing
                col = int(col_val.value.value) - 1

                if row < 0 or row >= len(array_data):
                    raise Exception(f"Array row index {{row + 1}} out of bounds")

                if not isinstance(array_data[row], Variable) or array_data[row].type != "list":
                    raise Exception("Invalid 2D array structure")

                row_data = array_data[row].value.values

                if col < 0 or col >= len(row_data):
                    raise Exception(f"Array column index {{col + 1}} out of bounds")

                # Assign the input value to the array element
                row_data[col] = value

            else:
                raise Exception("Arrays with more than 2 dimensions not supported")
        else:
            # Simple variable INPUT
            # Store the input value in the variable
            interpreter.current_symbol_table.set(var_name, value)

        return value

    # Override the interpreter's PRINT method to output immediately
    original_visit_print = interpreter.visit_print

    def custom_print(node):
        values = []

        for arg_node in node.nodes:
            value = interpreter.visit(arg_node)
            values.append(str(value))

        output = " ".join(values)
        print(output, flush=True)
        return Variable()

    # Replace the interpreter's input and print functions
    interpreter.visit_input = custom_input
    interpreter.visit_print = custom_print

    # Parse and execute the code
    lexer = Lexer(code)
    tokens = lexer.generate_tokens()

    parser = Parser(tokens)
    ast = parser.parse()

    interpreter.interpret(ast)

except Exception as e:
    print(f"Error: {{str(e)}}", flush=True)
    sys.exit(1)
'''

    def read_process_output(self):
        """Read and process standard output from the running process."""
        import time

        data = self.process.readAllStandardOutput()
        text = bytes(data).decode('utf-8', errors='replace')

        # Clean ANSI escape sequences
        clean_text = self.ansi_escape_pattern.sub('', text)

        # Add to current output
        self.current_output += clean_text

        # Update last output time
        self.last_output_time = time.time()

        # Display the output
        for line in clean_text.splitlines():
            if line.strip():
                self.error_console.append(line)

        # Check if this looks like an input prompt
        if self.is_input_prompt(clean_text):
            self.show_input_controls()
            self.waiting_for_input = True
        else:
            # Start timer to check for input wait after 1 second of no output
            self.input_detection_timer.start(1000)

    def read_process_error(self):
        """Read and process standard error from the running process."""
        data = self.process.readAllStandardError()
        text = bytes(data).decode('utf-8', errors='replace')

        # Clean ANSI escape sequences
        clean_text = self.ansi_escape_pattern.sub('', text)

        # Add to current output
        self.current_output += clean_text

        # Display error output
        for line in clean_text.splitlines():
            if line.strip():
                self.error_console.append(f"Error: {line}")

    def on_process_finished(self, exit_code, exit_status):
        """Handle process completion."""
        self.hide_input_controls()
        self.waiting_for_input = False

        # Reset execution state
        self.set_execution_state(False)

        # Load input and output files into preview panes
        self.load_input_files()
        self.load_output_files()

        # Refresh file browser to show any newly created files
        self.file_browser.refresh()

        if exit_code == 0:
            self.status_bar.showMessage("Code executed successfully")
        else:
            self.status_bar.showMessage(f"Process finished with exit code: {exit_code}")

    def is_input_prompt(self, text):
        """Check if the text looks like an input prompt."""
        # Look for common input prompt patterns
        prompt_patterns = [
            r'>\s*$',   # Greater than at end
            r':\s*$',   # Colon at end
            r'\?\s*$',  # Question mark at end
        ]

        import re
        for pattern in prompt_patterns:
            if re.search(pattern, text.strip()):
                return True
        return False

    def check_for_input_wait(self):
        """Check if the process might be waiting for input based on timing."""
        import time

        # Only check if process is still running and we're not already waiting for input
        if (self.process and
            self.process.state() == QProcess.ProcessState.Running and
            not self.waiting_for_input):

            # If it's been more than 1 second since last output, assume waiting for input
            current_time = time.time()
            if current_time - self.last_output_time >= 1.0:
                self.show_input_controls()
                self.waiting_for_input = True

    def show_input_controls(self):
        """Show the input controls for user interaction."""
        self.input_widget.setVisible(True)
        self.input_field.setFocus()

    def hide_input_controls(self):
        """Hide the input controls."""
        self.input_widget.setVisible(False)
        self.waiting_for_input = False

    def send_input(self):
        """Send user input to the running process."""
        if self.process and self.process.state() == QProcess.ProcessState.Running:
            user_input = self.input_field.text()

            # Display the input in the error console
            self.error_console.append(f"> {user_input}")

            # Send to process
            self.process.write((user_input + "\n").encode('utf-8'))

            # Clear input field
            self.input_field.clear()

            # Hide input controls temporarily
            self.waiting_for_input = False

    def stop_code(self):
        """Stop the currently running code"""
        if not self.is_running:
            return

        if self.execution_mode == 'interactive' and self.process:
            # Terminate the interactive process
            self.process.kill()
            self.process.waitForFinished(3000)  # Wait up to 3 seconds
            self.hide_input_controls()
            self.status_bar.showMessage("Code execution stopped")
        elif self.execution_mode == 'normal':
            # Normal execution runs synchronously and can't be stopped easily
            # But we can reset the interpreter state
            self.interpreter = Interpreter()
            self.interpreter.cwd = self.cwd
            self.status_bar.showMessage("Code execution stopped (interpreter reset)")

        # Reset execution state
        self.set_execution_state(False)

    def set_execution_state(self, running):
        """Set the execution state and update UI accordingly"""
        self.is_running = running

        # Update button states
        self.run_button.setEnabled(not running)
        self.stop_button.setEnabled(running)
        self.stop_action.setEnabled(running)

        # Update status
        if running:
            self.status_bar.showMessage("Running...")
        else:
            self.execution_mode = None

    def clear_output(self):
        """Clear the error console and file previews"""
        self.error_console.clear()
        self.input_preview.clear_all()
        self.output_preview.clear_all()
        self.status_bar.showMessage("Output cleared")

    def show_about(self):
        """Show the about dialog"""
        QMessageBox.about(
            self,
            "About Frogbit IDE",
            "Frogbit IDE - Text Processing Language\n\n"
            "A simple IDE for writing and executing Frogbit code."
            "This application allows you to write Frogbit code with syntax highlighting, "
            "execute it, and see the output in real-time.\n\n"
            "(c) 2025 Chuck Finch - Fragillidae Software\n\n"
            "Version 1.0.1"
        )

    def open_settings(self):
        """Open the settings dialog"""
        dialog = SettingsDialog(self.settings_manager, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            # Settings were saved, apply them
            self.apply_settings()
            self.status_bar.showMessage("Settings applied")

    def show_find(self):
        """Show the find functionality"""
        self.code_editor.show_search()
        self.status_bar.showMessage("Find mode activated")

    def show_find_replace(self):
        """Show the find and replace functionality"""
        self.code_editor.show_search()
        self.status_bar.showMessage("Find and replace mode activated")

    def apply_settings(self):
        """Apply current settings to the editor and output console"""
        editor_settings = self.settings_manager.get_editor_settings()
        output_settings = self.settings_manager.get_output_settings()
        input_preview_settings = self.settings_manager.get_input_preview_settings()
        output_preview_settings = self.settings_manager.get_output_preview_settings()
        layout_settings = self.settings_manager.get_layout_settings()

        # Apply editor settings
        editor_font = QFont(editor_settings["font_family"], editor_settings["font_size"])
        self.code_editor.setFont(editor_font)
        self.code_editor.setStyleSheet(
            f"background-color: {editor_settings['background_color']}; "
            f"color: {editor_settings['text_color']};"
        )

        # Apply output settings to error console
        output_font = QFont(output_settings["font_family"], output_settings["font_size"])
        self.error_console.setFont(output_font)
        self.error_console.setStyleSheet(
            f"background-color: {output_settings['background_color']}; "
            f"color: {output_settings['text_color']};"
        )

        # Apply input preview settings
        self.input_preview.apply_settings(
            input_preview_settings["font_family"],
            input_preview_settings["font_size"],
            input_preview_settings["background_color"],
            input_preview_settings["text_color"]
        )

        # Apply output preview settings
        self.output_preview.apply_settings(
            output_preview_settings["font_family"],
            output_preview_settings["font_size"],
            output_preview_settings["background_color"],
            output_preview_settings["text_color"]
        )

        # Apply layout settings
        self.set_console_layout(layout_settings["console_position"], save_to_settings=False)

    def set_console_layout(self, position, save_to_settings=True):
        """Set the console layout position"""
        if position == "bottom":
            self.splitter.setOrientation(Qt.Orientation.Vertical)
            # Set sizes for vertical layout (70% code editor, 30% output)
            self.splitter.setSizes([700, 300])
        else:  # position == "right"
            self.splitter.setOrientation(Qt.Orientation.Horizontal)
            # Set sizes for horizontal layout (70% code editor, 30% output)
            self.splitter.setSizes([700, 300])

        # Save to settings if requested
        if save_to_settings:
            self.settings_manager.update_layout_settings(console_position=position)
            self.settings_manager.save_settings()
            self.status_bar.showMessage(f"Console layout changed to {'below' if position == 'bottom' else 'right'}")

    # Project Management Methods
    def refresh_projects(self):
        """Refresh the project list"""
        self.project_browser.clear()
        projects = self.project_manager.get_projects()

        for project in projects:
            item = QListWidgetItem(project)
            self.project_browser.addItem(item)

        # Restore current project selection if possible
        if self.current_project:
            for i in range(self.project_browser.count()):
                if self.project_browser.item(i).text() == self.current_project:
                    self.project_browser.setCurrentRow(i)
                    break
        elif projects:
            # If no current project is set but projects exist, select the first one
            self.project_browser.setCurrentRow(0)

    def on_project_selected(self, current, previous):
        """Handle project selection in the project browser"""
        if current is None:
            return

        # Get the selected project name
        project_name = current.text()
        self.current_project = project_name

        # Update status bar
        self.status_bar.showMessage(f"Project: {project_name}")

        # Set the root path for the file browser to the selected project directory
        # Get the absolute project path from the project manager
        project_path = str(self.project_manager.projects_dir / project_name)
        self.file_browser.set_root_path(project_path)

        # Update interpreter working directory and data directory
        self.cwd = project_path
        self.interpreter.set_project_directory(project_path)

    def create_new_project(self):
        """Create a new project folder"""
        # Get project name from user
        name, ok = QInputDialog.getText(
            self,
            "New Project",
            "Enter project name:",
            QLineEdit.EchoMode.Normal
        )

        if not ok or not name:
            return

        try:
            # Create project using project manager
            project_path = self.project_manager.create_project(name)

            # Refresh project list
            self.refresh_projects()

            # Select the new project
            for i in range(self.project_browser.count()):
                if self.project_browser.item(i).text() == name:
                    self.project_browser.setCurrentRow(i)
                    break

            self.status_bar.showMessage(f"Created project: {name}")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to create project: {str(e)}")

    def delete_project(self):
        """Delete the selected project"""
        current_item = self.project_browser.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Warning", "Please select a project to delete")
            return

        project_name = current_item.text()

        # Validate project name
        if not project_name or not project_name.strip():
            QMessageBox.warning(self, "Warning", "Invalid project name")
            return

        project_name = project_name.strip()

        # Confirm deletion
        reply = QMessageBox.question(
            self, "Confirm Deletion",
            f"Are you sure you want to delete the project '{project_name}'?\n"
            "This action cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            # Delete project using project manager
            self.project_manager.delete_project(project_name)

            # Clear current project if it was deleted
            if self.current_project == project_name:
                self.current_project = None
                self.file_browser.set_root_path("")

            # Refresh project list
            self.refresh_projects()

            self.status_bar.showMessage(f"Deleted project: {project_name}")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to delete project: {str(e)}")

    def on_project_created(self, project_name):
        """Handle project created signal"""
        self.status_bar.showMessage(f"Project '{project_name}' created successfully")

    def on_project_loaded(self, project_name):
        """Handle project loaded signal"""
        self.status_bar.showMessage(f"Project '{project_name}' loaded")

    def on_project_deleted(self, project_name):
        """Handle project deleted signal"""
        self.status_bar.showMessage(f"Project '{project_name}' deleted")

    def open_file_from_browser(self, file_path):
        """Open a file selected from the file browser"""
        try:
            with open(file_path, 'r') as file:
                content = file.read()

            self.code_editor.setPlainText(content)
            self.current_file = file_path
            self.setWindowTitle(f"Frogbit IDE - {os.path.basename(file_path)}")
            self.code_editor.document().setModified(False)
            self.status_bar.showMessage(f"Opened {file_path}")

            # Update current working directory
            self.cwd = os.path.dirname(file_path)
            self.interpreter.cwd = self.cwd

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error opening file: {str(e)}")

    def on_file_selected(self, file_path):
        """Handle file selection in the file browser"""
        self.status_bar.showMessage(f"Selected: {os.path.basename(file_path)}")

    # SCAT analysis removed - not needed for Frogbit

    def _center_window(self):
        """Center the window on the screen"""
        # Get the screen geometry
        screen = QApplication.primaryScreen().geometry()

        # Get the window geometry
        window_geometry = self.frameGeometry()

        # Calculate center point
        center_point = screen.center()

        # Move window to center
        window_geometry.moveCenter(center_point)
        self.move(window_geometry.topLeft())
    def open_pattern_tester(self):
        """Open the pattern tester dialog"""
        from .pattern_tester import PatternTesterDialog
        
        dialog = PatternTesterDialog(self)
        dialog.exec()

    def create_stream_viewer_dock(self):
        """Create the Stream Viewer as a dockable widget"""
        # Create the stream viewer widget
        self.stream_viewer = StreamViewerWidget()
        
        # Create dock widget
        self.stream_viewer_dock = QDockWidget("Stream Viewer", self)
        self.stream_viewer_dock.setWidget(self.stream_viewer)
        self.stream_viewer_dock.setAllowedAreas(
            Qt.DockWidgetArea.LeftDockWidgetArea | 
            Qt.DockWidgetArea.RightDockWidgetArea |
            Qt.DockWidgetArea.BottomDockWidgetArea
        )
        
        # Add to main window (bottom area by default)
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self.stream_viewer_dock)
        
        # Hide by default
        self.stream_viewer_dock.hide()
        
        # Connect visibility changes to menu action
        self.stream_viewer_dock.visibilityChanged.connect(self.on_stream_viewer_visibility_changed)
    
    def toggle_stream_viewer(self):
        """Toggle Stream Viewer visibility"""
        if self.stream_viewer_dock.isVisible():
            self.stream_viewer_dock.hide()
        else:
            self.stream_viewer_dock.show()
            # Update with current interpreter state if available
            if hasattr(self.interpreter, 'stream_manager') and self.interpreter.stream_manager:
                self.stream_viewer.update_streams(self.interpreter.stream_manager)
    
    def on_stream_viewer_visibility_changed(self, visible):
        """Update menu action when dock visibility changes"""
        self.stream_viewer_action.setChecked(visible)
    
    def update_stream_viewer(self):
        """Update the stream viewer with current stream information"""
        if self.stream_viewer_dock.isVisible():
            if hasattr(self.interpreter, 'stream_manager') and self.interpreter.stream_manager:
                self.stream_viewer.update_streams(self.interpreter.stream_manager)
            else:
                self.stream_viewer.clear()

    def on_interpreter_step(self):
        """Called by interpreter during execution"""
        # Process UI events to keep interface responsive
        QApplication.processEvents()

        # Update stream viewer if visible
        if self.stream_viewer_dock.isVisible():
            self.update_stream_viewer()

    def on_input_file_opened(self, file_path):
        """Called when an input file is opened during code execution"""
        # Save the file path to load later (after streams are closed)
        if not hasattr(self, '_input_files_to_load'):
            self._input_files_to_load = []
        if file_path not in self._input_files_to_load:
            self._input_files_to_load.append(file_path)

    def on_output_file_opened(self, file_path):
        """Called when an output file is opened during code execution"""
        # Save the file path to load later (after streams are closed and file is written)
        if not hasattr(self, '_output_files_to_load'):
            self._output_files_to_load = []
        if file_path not in self._output_files_to_load:
            self._output_files_to_load.append(file_path)

    def load_input_files(self):
        """Load all input files into the input preview pane"""
        # Load from saved file paths (saved before streams were closed)
        if hasattr(self, '_input_files_to_load'):
            for file_path in self._input_files_to_load:
                if os.path.exists(file_path):
                    self.input_preview.add_file(file_path)
            # Clear the list after loading
            self._input_files_to_load = []

    def load_output_files(self):
        """Load all output files into the output preview pane"""
        # Load from saved file paths (saved before streams were closed)
        if hasattr(self, '_output_files_to_load'):
            for file_path in self._output_files_to_load:
                if os.path.exists(file_path):
                    self.output_preview.add_file(file_path)
            # Clear the list after loading
            self._output_files_to_load = []
