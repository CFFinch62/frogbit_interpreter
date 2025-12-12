"""
Dialog utilities for Frogbit using PyQt6
Provides cross-platform dialog boxes for user interaction
Consistent with the PsIDE/Frogbit IDE which uses PyQt6
"""
from PyQt6.QtWidgets import (
    QApplication, QFileDialog, QInputDialog, 
    QMessageBox, QDialog, QVBoxLayout, QListWidget, 
    QPushButton, QLabel
)
from PyQt6.QtCore import Qt
import sys

def _get_qapp():
    """Get or create QApplication instance"""
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    return app

def choose_input_file(pattern="*.*", title="Select File"):
    """
    Show file open dialog using PyQt6
    
    Args:
        pattern: File pattern like "*.txt" or "*.*"
        title: Dialog title
        
    Returns:
        Selected filename or empty string if cancelled
    """
    app = _get_qapp()
    
    # Convert Frogbit pattern to Qt filter format
    # "*.txt" -> "Text files (*.txt);;All files (*.*)"
    ext_name = pattern.replace("*", "").replace(".", "")
    if ext_name:
        filter_str = f"{ext_name.upper()} files ({pattern});;All files (*.*)"
    else:
        filter_str = "All files (*.*)"
    
    filename, _ = QFileDialog.getOpenFileName(
        None,
        title,
        "",
        filter_str
    )
    
    return filename if filename else ""

def choose_output_file(default_ext="", title="Save File"):
    """
    Show file save dialog using PyQt6
    
    Args:
        default_ext: Default extension like ".csv"
        title: Dialog title
        
    Returns:
        Selected filename or empty string if cancelled
    """
    app = _get_qapp()
    
    # Build filter string
    if default_ext:
        ext_name = default_ext.replace(".", "").upper()
        filter_str = f"{ext_name} files (*{default_ext});;All files (*.*)"
    else:
        filter_str = "All files (*.*)"
    
    filename, _ = QFileDialog.getSaveFileName(
        None,
        title,
        "",
        filter_str
    )
    
    return filename if filename else ""

def choose_button(buttons, title="Choose"):
    """
    Show message box with custom buttons using PyQt6
    
    Args:
        buttons: List of button labels
        title: Dialog title
        
    Returns:
        Selected button label or empty string if cancelled
    """
    app = _get_qapp()
    
    msg = QMessageBox()
    msg.setWindowTitle(title)
    msg.setText(f"Choose one of the following options:")
    
    # Add custom buttons
    button_objects = []
    for button_text in buttons:
        btn = msg.addButton(button_text, QMessageBox.ButtonRole.ActionRole)
        button_objects.append((btn, button_text))
    
    msg.exec()
    
    # Find which button was clicked
    clicked = msg.clickedButton()
    for btn, text in button_objects:
        if btn == clicked:
            return text
    
    return ""  # Cancelled or closed

def choose_list_item(items, title="Select Item"):
    """
    Show list selection dialog using PyQt6
    
    Args:
        items: List of items to choose from
        title: Dialog title
        
    Returns:
        Selected item or empty string if cancelled
    """
    app = _get_qapp()
    
    # Create a simple list dialog
    dialog = QDialog()
    dialog.setWindowTitle(title)
    dialog.setMinimumWidth(300)
    
    layout = QVBoxLayout()
    
    # Add label
    label = QLabel("Select an item:")
    layout.addWidget(label)
    
    # Add list widget
    list_widget = QListWidget()
    for item in items:
        list_widget.addItem(str(item))
    layout.addWidget(list_widget)
    
    # Add OK and Cancel buttons
    ok_button = QPushButton("OK")
    cancel_button = QPushButton("Cancel")
    
    button_layout = QVBoxLayout()
    button_layout.addWidget(ok_button)
    button_layout.addWidget(cancel_button)
    layout.addLayout(button_layout)
    
    dialog.setLayout(layout)
    
    result = [None]  # Use list to capture result in closure
    
    def on_ok():
        current = list_widget.currentItem()
        if current:
            result[0] = current.text()
        dialog.accept()
    
    def on_cancel():
        dialog.reject()
    
    # Double-click also accepts
    def on_double_click(item):
        result[0] = item.text()
        dialog.accept()
    
    ok_button.clicked.connect(on_ok)
    cancel_button.clicked.connect(on_cancel)
    list_widget.itemDoubleClicked.connect(on_double_click)
    
    # Select first item by default
    if list_widget.count() > 0:
        list_widget.setCurrentRow(0)
    
    dialog.exec()
    
    return result[0] if result[0] else ""

def get_input_line(prompt="Enter value:"):
    """
    Show text input dialog using PyQt6
    
    Args:
        prompt: Prompt message
        
    Returns:
        Entered text or empty string if cancelled
    """
    app = _get_qapp()
    
    text, ok = QInputDialog.getText(
        None,
        "Input",
        prompt
    )
    
    return text if ok else ""
