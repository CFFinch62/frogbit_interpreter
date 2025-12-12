#!/usr/bin/env python3
"""
Frogbit - Modern Text Processing Language and IDE
Based on Frogbit V1.01 (August 8, 1997) by Axiomatic Software

Main entry point for the Frogbit IDE.
"""

import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from pseudocode_interpreter.gui import PseudocodeIDE

def main():
    """Main function to start the Frogbit IDE."""
    app = QApplication(sys.argv)
    app.setApplicationName("Frogbit")
    app.setOrganizationName("Frogbit")

    # Set application icon (when created)
    icon_path = os.path.join(os.path.dirname(__file__), "frogbit_icon.png")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    window = PseudocodeIDE()
    window.setWindowTitle("Frogbit IDE - Text Processing Language")
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()