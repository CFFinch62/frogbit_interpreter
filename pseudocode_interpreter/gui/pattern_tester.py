"""
Pattern Tester Dialog for Frogbit IDE
Tool for testing Frogbit pattern matching with live preview
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTextEdit, QPushButton, QGroupBox, QFormLayout
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

class PatternTesterDialog(QDialog):
    """Dialog for testing Frogbit pattern matching"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the UI components"""
        self.setWindowTitle("Frogbit Pattern Tester")
        self.setMinimumSize(600, 500)
        
        layout = QVBoxLayout(self)
        
        # Pattern input
        pattern_group = QGroupBox("Pattern")
        pattern_layout = QFormLayout()
        
        self.pattern_input = QLineEdit()
        self.pattern_input.setPlaceholderText("Enter pattern (e.g., ~(name) is ~(age) years old)")
        self.pattern_input.textChanged.connect(self.test_pattern)
        pattern_layout.addRow("Pattern:", self.pattern_input)
        
        pattern_group.setLayout(pattern_layout)
        layout.addWidget(pattern_group)
        
        # Test text input
        text_group = QGroupBox("Test Text")
        text_layout = QVBoxLayout()
        
        self.test_text_input = QTextEdit()
        self.test_text_input.setPlaceholderText("Enter text to match against pattern...")
        self.test_text_input.setMaximumHeight(100)
        self.test_text_input.textChanged.connect(self.test_pattern)
        text_layout.addWidget(self.test_text_input)
        
        text_group.setLayout(text_layout)
        layout.addWidget(text_group)
        
        # Results area
        results_group = QGroupBox("Results")
        results_layout = QVBoxLayout()
        
        # Match status
        self.match_status = QLabel("Enter a pattern and text to test")
        self.match_status.setStyleSheet("font-weight: bold; padding: 5px;")
        results_layout.addWidget(self.match_status)
        
        # Captured variables
        captures_label = QLabel("Captured Variables:")
        captures_label.setStyleSheet("font-weight: bold; margin-top: 10px;")
        results_layout.addWidget(captures_label)
        
        self.captures_output = QTextEdit()
        self.captures_output.setReadOnly(True)
        self.captures_output.setMaximumHeight(150)
        self.captures_output.setFont(QFont("Courier", 9))
        results_layout.addWidget(self.captures_output)
        
        results_group.setLayout(results_layout)
        layout.addWidget(results_group)
        
        # Help text
        help_text = QLabel(
            "Frogbit Pattern Syntax:\n"
            "• Use ~(name) to capture text into a variable\n"
            "• Example: \"My name is ~(name)\" matches \"My name is John\" → name = \"John\"\n"
            "• Multiple captures: \"~(first) ~(last)\" → first = \"John\", last = \"Doe\""
        )
        help_text.setWordWrap(True)
        help_text.setStyleSheet("color: gray; padding: 10px; border-top: 1px solid #ccc;")
        layout.addWidget(help_text)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        clear_btn = QPushButton("Clear")
        clear_btn.clicked.connect(self.clear_inputs)
        button_layout.addWidget(clear_btn)
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        
    def test_pattern(self):
        """Test the pattern against the text"""
        pattern = self.pattern_input.text().strip()
        text = self.test_text_input.toPlainText().strip()
        
        if not pattern or not text:
            self.match_status.setText("Enter both pattern and text")
            self.match_status.setStyleSheet("color: gray; font-weight: bold; padding: 5px;")
            self.captures_output.clear()
            return
        
        try:
            # Import Frogbit pattern matching
            import sys
            import os
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))
            
            from pseudocode_interpreter.core.pattern_matcher import PatternMatcher
            
            # Test the pattern
            # Note: PatternMatcher.match() returns Dict[str, str] or None
            # Not a dict with 'matched' and 'captures' keys
            captures = PatternMatcher.match(text, pattern)
            
            if captures is not None:
                # Pattern matched!
                self.match_status.setText("✓ Pattern MATCHED")
                self.match_status.setStyleSheet("color: green; font-weight: bold; padding: 5px;")
                
                # Display captured variables
                if captures:
                    captures_text = ""
                    for var_name, value in captures.items():
                        captures_text += f"{var_name} = \"{value}\"\n"
                    self.captures_output.setPlainText(captures_text)
                else:
                    self.captures_output.setPlainText("(no variables captured)")
            else:
                # Pattern did not match
                self.match_status.setText("✗ Pattern did NOT match")
                self.match_status.setStyleSheet("color: red; font-weight: bold; padding: 5px;")
                self.captures_output.setPlainText("(no match)")
                
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            self.match_status.setText(f"Error: {str(e)}")
            self.match_status.setStyleSheet("color: orange; font-weight: bold; padding: 5px;")
            self.captures_output.setPlainText(f"Error testing pattern:\n{str(e)}\n\nDetails:\n{error_details}")
    
    def clear_inputs(self):
        """Clear all inputs and outputs"""
        self.pattern_input.clear()
        self.test_text_input.clear()
        self.captures_output.clear()
        self.match_status.setText("Enter a pattern and text to test")
        self.match_status.setStyleSheet("font-weight: bold; padding: 5px;")
