"""
File Preview Widget - Tabbed read-only file viewer for Frogbit IDE
Shows input/output files in tabs as they are used during code execution
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QTabWidget, QPlainTextEdit, QLabel
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import os


class FilePreviewWidget(QWidget):
    """Widget that displays multiple files in tabs (read-only)"""
    
    def __init__(self, title="Files", parent=None):
        super().__init__(parent)

        self.title = title
        self.file_tabs = {}  # Maps file path to tab index

        # Default settings (will be overridden by apply_settings)
        self.font_family = "Courier New"
        self.font_size = 9
        self.background_color = "#2B2B2B"
        self.text_color = "#E0E0E0"
        
        # Create layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Add title label
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("""
            QLabel {
                background-color: #2b2b2b;
                color: #ffffff;
                padding: 4px 8px;
                font-weight: bold;
                border-bottom: 1px solid #555;
            }
        """)
        layout.addWidget(self.title_label)
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.tabCloseRequested.connect(self.close_tab)
        layout.addWidget(self.tab_widget)
        
        # Show placeholder when no tabs
        self.show_placeholder()
    
    def show_placeholder(self):
        """Show a placeholder message when no files are loaded"""
        if self.tab_widget.count() == 0:
            placeholder = QPlainTextEdit()
            placeholder.setReadOnly(True)
            placeholder.setPlainText(f"No {self.title.lower()} loaded yet.\n\nFiles will appear here when code runs.")

            # Apply current settings to placeholder
            font = QFont(self.font_family, self.font_size)
            placeholder.setFont(font)
            placeholder.setStyleSheet(
                f"background-color: {self.background_color}; "
                f"color: {self.text_color}; "
                f"font-style: italic;"
            )
            self.tab_widget.addTab(placeholder, "(empty)")
    
    def add_file(self, file_path, content=None):
        """
        Add or update a file tab
        
        Args:
            file_path: Path to the file (used as identifier)
            content: File content (if None, will read from file_path)
        """
        # Remove placeholder if present
        if self.tab_widget.count() == 1:
            first_tab = self.tab_widget.widget(0)
            if isinstance(first_tab, QPlainTextEdit) and first_tab.toPlainText().startswith("No "):
                self.tab_widget.removeTab(0)
        
        # Get filename for tab label
        filename = os.path.basename(file_path)
        
        # Check if file is already open
        if file_path in self.file_tabs:
            # Update existing tab
            tab_index = self.file_tabs[file_path]
            text_edit = self.tab_widget.widget(tab_index)
        else:
            # Create new tab
            text_edit = QPlainTextEdit()
            text_edit.setReadOnly(True)

            # Apply current settings
            font = QFont(self.font_family, self.font_size)
            text_edit.setFont(font)
            text_edit.setStyleSheet(
                f"background-color: {self.background_color}; "
                f"color: {self.text_color};"
            )

            # Add tab
            tab_index = self.tab_widget.addTab(text_edit, filename)
            self.file_tabs[file_path] = tab_index

            # Set tooltip to show full path
            self.tab_widget.setTabToolTip(tab_index, file_path)
        
        # Load content
        if content is None:
            if os.path.exists(file_path):
                try:
                    # Try multiple encodings (for legacy Windows files)
                    encodings = ['utf-8', 'cp1252', 'latin-1', 'iso-8859-1']
                    content = None
                    last_error = None

                    for encoding in encodings:
                        try:
                            with open(file_path, 'r', encoding=encoding) as f:
                                content = f.read()
                            break  # Success!
                        except (UnicodeDecodeError, LookupError) as e:
                            last_error = e
                            continue

                    if content is None:
                        content = f"Error loading file: Could not decode with any supported encoding\n{last_error}"
                except Exception as e:
                    content = f"Error loading file: {str(e)}"
            else:
                content = f"File not found: {file_path}"
        
        text_edit.setPlainText(content)
        
        # Switch to this tab
        self.tab_widget.setCurrentIndex(tab_index)
    
    def close_tab(self, index):
        """Close a tab"""
        # Don't close if it's the placeholder
        if self.tab_widget.count() == 1:
            widget = self.tab_widget.widget(0)
            if isinstance(widget, QPlainTextEdit) and widget.toPlainText().startswith("No "):
                return
        
        # Find and remove from file_tabs dict
        file_path_to_remove = None
        for file_path, tab_index in self.file_tabs.items():
            if tab_index == index:
                file_path_to_remove = file_path
                break
        
        if file_path_to_remove:
            del self.file_tabs[file_path_to_remove]
        
        # Remove the tab
        self.tab_widget.removeTab(index)
        
        # Update indices in file_tabs
        updated_tabs = {}
        for file_path, tab_index in self.file_tabs.items():
            if tab_index > index:
                updated_tabs[file_path] = tab_index - 1
            else:
                updated_tabs[file_path] = tab_index
        self.file_tabs = updated_tabs
        
        # Show placeholder if no tabs left
        if self.tab_widget.count() == 0:
            self.show_placeholder()
    
    def clear_all(self):
        """Clear all tabs"""
        self.tab_widget.clear()
        self.file_tabs.clear()
        self.show_placeholder()

    def apply_settings(self, font_family, font_size, background_color, text_color):
        """
        Apply font and color settings to all tabs

        Args:
            font_family: Font family name
            font_size: Font size in points
            background_color: Background color (hex string)
            text_color: Text color (hex string)
        """
        # Store settings for future tabs
        self.font_family = font_family
        self.font_size = font_size
        self.background_color = background_color
        self.text_color = text_color

        font = QFont(font_family, font_size)
        stylesheet = f"background-color: {background_color}; color: {text_color};"

        # Apply to all existing tabs
        for i in range(self.tab_widget.count()):
            widget = self.tab_widget.widget(i)
            if isinstance(widget, QPlainTextEdit):
                widget.setFont(font)
                widget.setStyleSheet(stylesheet)

