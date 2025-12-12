"""
Enhanced code editor with line numbers and search functionality for PsIDE.
"""

import sys
from PyQt6.QtWidgets import (QWidget, QTextEdit, QPlainTextEdit, QVBoxLayout, QHBoxLayout,
                           QLineEdit, QPushButton, QLabel, QCheckBox, QFrame,
                           QApplication, QMessageBox)
from PyQt6.QtCore import Qt, QRect, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QTextFormat, QTextCursor, QTextDocument, QFont, QPalette, QAction


class LineNumberArea(QWidget):
    """Widget to display line numbers for the code editor."""

    def __init__(self, editor):
        super().__init__(editor)
        self.code_editor = editor

    def sizeHint(self):
        return self.code_editor.line_number_area_width()

    def paintEvent(self, event):
        self.code_editor.line_number_area_paint_event(event)


class CodeEditor(QPlainTextEdit):
    """Enhanced text editor with line numbers."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.line_number_area = LineNumberArea(self)

        # Connect signals
        self.blockCountChanged.connect(self.update_line_number_area_width)
        self.updateRequest.connect(self.update_line_number_area)
        self.cursorPositionChanged.connect(self.highlight_current_line)

        self.update_line_number_area_width(0)
        self.highlight_current_line()

    def line_number_area_width(self):
        """Calculate the width needed for line numbers."""
        digits = 1
        max_num = max(1, self.blockCount())
        while max_num >= 10:
            max_num //= 10
            digits += 1

        space = 3 + self.fontMetrics().horizontalAdvance('9') * digits
        return space

    def update_line_number_area_width(self, new_block_count):
        """Update the width of the line number area."""
        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def update_line_number_area(self, rect, dy):
        """Update the line number area when scrolling."""
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update(0, rect.y(), self.line_number_area.width(), rect.height())

        if rect.contains(self.viewport().rect()):
            self.update_line_number_area_width(0)

    def resizeEvent(self, event):
        """Handle resize events."""
        super().resizeEvent(event)

        cr = self.contentsRect()
        self.line_number_area.setGeometry(QRect(cr.left(), cr.top(),
                                               self.line_number_area_width(), cr.height()))

    def line_number_area_paint_event(self, event):
        """Paint the line numbers."""
        painter = QPainter(self.line_number_area)

        # Get colors from the current palette
        palette = self.palette()
        bg_color = palette.color(QPalette.ColorRole.AlternateBase)
        text_color = palette.color(QPalette.ColorRole.Text)

        painter.fillRect(event.rect(), bg_color)

        block = self.firstVisibleBlock()
        block_number = block.blockNumber()
        top = self.blockBoundingGeometry(block).translated(self.contentOffset()).top()
        bottom = top + self.blockBoundingRect(block).height()

        # Set font and color for line numbers
        font = self.font()
        font.setPointSize(max(8, font.pointSize() - 1))  # Slightly smaller font
        painter.setFont(font)
        painter.setPen(text_color)

        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                number = str(block_number + 1)
                painter.drawText(0, int(top), self.line_number_area.width() - 3,
                               self.fontMetrics().height(), Qt.AlignmentFlag.AlignRight, number)

            block = block.next()
            top = bottom
            bottom = top + self.blockBoundingRect(block).height()
            block_number += 1

    def highlight_current_line(self):
        """Highlight the current line."""
        extra_selections = []

        if not self.isReadOnly():
            selection = QTextEdit.ExtraSelection()

            # Get color from palette and make it semi-transparent
            palette = self.palette()
            line_color = palette.color(QPalette.ColorRole.Highlight)
            line_color.setAlpha(30)  # Make it subtle

            selection.format.setBackground(line_color)
            selection.format.setProperty(QTextFormat.Property.FullWidthSelection, True)
            selection.cursor = self.textCursor()
            selection.cursor.clearSelection()
            extra_selections.append(selection)

        self.setExtraSelections(extra_selections)

    def keyPressEvent(self, event):
        """Handle key press events, specifically Tab and Shift+Tab for indentation."""
        # Handle Tab key for indentation
        if event.key() == Qt.Key.Key_Tab:
            # Check if Shift modifier is pressed
            if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                # Shift+Tab for dedent
                self.dedent_text()
            else:
                # Tab for indent
                self.indent_text()
            return  # Don't call super() to prevent default Tab behavior

        # Handle Shift+Tab as Backtab (some systems send this instead)
        elif event.key() == Qt.Key.Key_Backtab:
            self.dedent_text()
            return

        # For all other keys, use default behavior
        super().keyPressEvent(event)

    def indent_text(self):
        """Indent selected text or current line by 4 spaces."""
        cursor = self.textCursor()

        if cursor.hasSelection():
            # Indent selected lines
            self.indent_selected_lines(cursor)
        else:
            # Insert 4 spaces at cursor position
            cursor.insertText("    ")

    def dedent_text(self):
        """Dedent selected text or current line by 4 spaces."""
        cursor = self.textCursor()

        if cursor.hasSelection():
            # Dedent selected lines
            self.dedent_selected_lines(cursor)
        else:
            # Remove up to 4 spaces before cursor
            self.dedent_current_line(cursor)

    def indent_selected_lines(self, cursor):
        """Indent all selected lines by 4 spaces."""
        # Get selection boundaries
        start = cursor.selectionStart()
        end = cursor.selectionEnd()

        # Move to start of selection
        cursor.setPosition(start)
        cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
        start_line = cursor.blockNumber()

        # Move to end of selection
        cursor.setPosition(end)
        end_line = cursor.blockNumber()

        # Begin editing block to group all changes
        cursor.beginEditBlock()

        # Indent each line
        for line_num in range(start_line, end_line + 1):
            cursor.movePosition(QTextCursor.MoveOperation.Start)
            for _ in range(line_num):
                cursor.movePosition(QTextCursor.MoveOperation.NextBlock)
            cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
            cursor.insertText("    ")

        cursor.endEditBlock()

    def dedent_selected_lines(self, cursor):
        """Dedent all selected lines by up to 4 spaces."""
        # Get selection boundaries
        start = cursor.selectionStart()
        end = cursor.selectionEnd()

        # Move to start of selection
        cursor.setPosition(start)
        cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
        start_line = cursor.blockNumber()

        # Move to end of selection
        cursor.setPosition(end)
        end_line = cursor.blockNumber()

        # Begin editing block to group all changes
        cursor.beginEditBlock()

        # Dedent each line
        for line_num in range(start_line, end_line + 1):
            cursor.movePosition(QTextCursor.MoveOperation.Start)
            for _ in range(line_num):
                cursor.movePosition(QTextCursor.MoveOperation.NextBlock)
            cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)

            # Get the current line text
            cursor.select(QTextCursor.SelectionType.LineUnderCursor)
            line_text = cursor.selectedText()

            # Remove up to 4 leading spaces
            spaces_to_remove = 0
            for char in line_text:
                if char == ' ' and spaces_to_remove < 4:
                    spaces_to_remove += 1
                else:
                    break

            if spaces_to_remove > 0:
                # Move to start of line and delete the spaces
                cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
                for _ in range(spaces_to_remove):
                    cursor.deleteChar()

        cursor.endEditBlock()

    def dedent_current_line(self, cursor):
        """Dedent the current line by removing up to 4 spaces."""
        # Move to start of line
        cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)

        # Get line text and check for leading spaces
        line_text = cursor.block().text()
        spaces_to_remove = min(4, len(line_text) - len(line_text.lstrip(' ')))

        if spaces_to_remove > 0:
            # Select the spaces to remove
            cursor.movePosition(QTextCursor.MoveOperation.Right,
                              QTextCursor.MoveMode.KeepAnchor,
                              spaces_to_remove)
            # Remove them
            cursor.removeSelectedText()

    def contextMenuEvent(self, event):
        """Create and show context menu with indent/dedent options."""
        menu = self.createStandardContextMenu()

        # Add separator before our custom actions
        menu.addSeparator()

        # Add indent action
        indent_action = QAction("Indent (4 spaces)", self)
        indent_action.triggered.connect(self.indent_text)
        indent_action.setShortcut("Tab")
        menu.addAction(indent_action)

        # Add dedent action
        dedent_action = QAction("Dedent (4 spaces)", self)
        dedent_action.triggered.connect(self.dedent_text)
        dedent_action.setShortcut("Shift+Tab")
        menu.addAction(dedent_action)

        # Show the menu
        menu.exec(event.globalPos())


class SearchWidget(QFrame):
    """Search widget for finding and replacing text."""

    # Signals
    find_next = pyqtSignal(str, bool, bool)  # text, case_sensitive, whole_words
    find_previous = pyqtSignal(str, bool, bool)
    replace_current = pyqtSignal(str, str)  # find_text, replace_text
    replace_all = pyqtSignal(str, str)  # find_text, replace_text
    close_search = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.setFrameStyle(QFrame.Shape.StyledPanel)
        self.setLineWidth(1)

    def setup_ui(self):
        """Setup the search widget UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)

        # First row - Find
        find_layout = QHBoxLayout()

        find_layout.addWidget(QLabel("Find:"))

        self.find_edit = QLineEdit()
        self.find_edit.setPlaceholderText("Enter search text...")
        self.find_edit.returnPressed.connect(self.find_next_clicked)
        find_layout.addWidget(self.find_edit)

        self.find_next_btn = QPushButton("Next")
        self.find_next_btn.clicked.connect(self.find_next_clicked)
        find_layout.addWidget(self.find_next_btn)

        self.find_prev_btn = QPushButton("Previous")
        self.find_prev_btn.clicked.connect(self.find_previous_clicked)
        find_layout.addWidget(self.find_prev_btn)

        self.close_btn = QPushButton("×")
        self.close_btn.setMaximumWidth(30)
        self.close_btn.clicked.connect(self.close_search.emit)
        find_layout.addWidget(self.close_btn)

        layout.addLayout(find_layout)

        # Second row - Replace
        replace_layout = QHBoxLayout()

        replace_layout.addWidget(QLabel("Replace:"))

        self.replace_edit = QLineEdit()
        self.replace_edit.setPlaceholderText("Enter replacement text...")
        replace_layout.addWidget(self.replace_edit)

        self.replace_btn = QPushButton("Replace")
        self.replace_btn.clicked.connect(self.replace_current_clicked)
        replace_layout.addWidget(self.replace_btn)

        self.replace_all_btn = QPushButton("Replace All")
        self.replace_all_btn.clicked.connect(self.replace_all_clicked)
        replace_layout.addWidget(self.replace_all_btn)

        # Add spacer to align with close button
        replace_layout.addWidget(QLabel(""))  # Spacer

        layout.addLayout(replace_layout)

        # Third row - Options
        options_layout = QHBoxLayout()

        self.case_sensitive_cb = QCheckBox("Case sensitive")
        options_layout.addWidget(self.case_sensitive_cb)

        self.whole_words_cb = QCheckBox("Whole words")
        options_layout.addWidget(self.whole_words_cb)

        options_layout.addStretch()  # Push options to the left

        layout.addLayout(options_layout)

    def find_next_clicked(self):
        """Handle find next button click."""
        text = self.find_edit.text()
        if text:
            self.find_next.emit(text, self.case_sensitive_cb.isChecked(),
                              self.whole_words_cb.isChecked())

    def find_previous_clicked(self):
        """Handle find previous button click."""
        text = self.find_edit.text()
        if text:
            self.find_previous.emit(text, self.case_sensitive_cb.isChecked(),
                                  self.whole_words_cb.isChecked())

    def replace_current_clicked(self):
        """Handle replace current button click."""
        find_text = self.find_edit.text()
        replace_text = self.replace_edit.text()
        if find_text:
            self.replace_current.emit(find_text, replace_text)

    def replace_all_clicked(self):
        """Handle replace all button click."""
        find_text = self.find_edit.text()
        replace_text = self.replace_edit.text()
        if find_text:
            self.replace_all.emit(find_text, replace_text)

    def set_find_text(self, text):
        """Set the find text."""
        self.find_edit.setText(text)
        self.find_edit.selectAll()

    def focus_find_edit(self):
        """Focus the find edit box."""
        self.find_edit.setFocus()
        self.find_edit.selectAll()


class EnhancedCodeEditor(QWidget):
    """Enhanced code editor with line numbers and search functionality."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.search_visible = False

    def setup_ui(self):
        """Setup the enhanced code editor UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Code editor
        self.editor = CodeEditor()
        layout.addWidget(self.editor)

        # Search widget (initially hidden)
        self.search_widget = SearchWidget()
        self.search_widget.hide()
        layout.addWidget(self.search_widget)

        # Connect search signals
        self.search_widget.find_next.connect(self.find_next)
        self.search_widget.find_previous.connect(self.find_previous)
        self.search_widget.replace_current.connect(self.replace_current)
        self.search_widget.replace_all.connect(self.replace_all)
        self.search_widget.close_search.connect(self.hide_search)

    def show_search(self):
        """Show the search widget."""
        if not self.search_visible:
            self.search_widget.show()
            self.search_visible = True

        # If there's selected text, use it as search term
        cursor = self.editor.textCursor()
        if cursor.hasSelection():
            selected_text = cursor.selectedText()
            self.search_widget.set_find_text(selected_text)

        self.search_widget.focus_find_edit()

    def hide_search(self):
        """Hide the search widget."""
        if self.search_visible:
            self.search_widget.hide()
            self.search_visible = False
            self.editor.setFocus()

    def find_next(self, text, case_sensitive, whole_words):
        """Find next occurrence of text."""
        flags = QTextDocument.FindFlag(0)
        if case_sensitive:
            flags |= QTextDocument.FindFlag.FindCaseSensitively
        if whole_words:
            flags |= QTextDocument.FindFlag.FindWholeWords

        cursor = self.editor.textCursor()
        found_cursor = self.editor.document().find(text, cursor, flags)

        if not found_cursor.isNull():
            self.editor.setTextCursor(found_cursor)
        else:
            # Search from beginning
            found_cursor = self.editor.document().find(text, 0, flags)
            if not found_cursor.isNull():
                self.editor.setTextCursor(found_cursor)
            else:
                QMessageBox.information(self, "Search", f"'{text}' not found.")

    def find_previous(self, text, case_sensitive, whole_words):
        """Find previous occurrence of text."""
        flags = QTextDocument.FindFlag.FindBackward
        if case_sensitive:
            flags |= QTextDocument.FindFlag.FindCaseSensitively
        if whole_words:
            flags |= QTextDocument.FindFlag.FindWholeWords

        cursor = self.editor.textCursor()
        found_cursor = self.editor.document().find(text, cursor, flags)

        if not found_cursor.isNull():
            self.editor.setTextCursor(found_cursor)
        else:
            # Search from end
            cursor = QTextCursor(self.editor.document())
            cursor.movePosition(QTextCursor.MoveOperation.End)
            found_cursor = self.editor.document().find(text, cursor, flags)
            if not found_cursor.isNull():
                self.editor.setTextCursor(found_cursor)
            else:
                QMessageBox.information(self, "Search", f"'{text}' not found.")

    def replace_current(self, find_text, replace_text):
        """Replace current selection if it matches find_text."""
        cursor = self.editor.textCursor()
        if cursor.hasSelection() and cursor.selectedText() == find_text:
            cursor.insertText(replace_text)

        # Find next occurrence
        self.find_next(find_text,
                      self.search_widget.case_sensitive_cb.isChecked(),
                      self.search_widget.whole_words_cb.isChecked())

    def replace_all(self, find_text, replace_text):
        """Replace all occurrences of find_text with replace_text."""
        cursor = QTextCursor(self.editor.document())
        cursor.beginEditBlock()

        flags = QTextDocument.FindFlag(0)
        if self.search_widget.case_sensitive_cb.isChecked():
            flags |= QTextDocument.FindFlag.FindCaseSensitively
        if self.search_widget.whole_words_cb.isChecked():
            flags |= QTextDocument.FindFlag.FindWholeWords

        count = 0
        cursor = self.editor.document().find(find_text, 0, flags)

        while not cursor.isNull():
            cursor.insertText(replace_text)
            count += 1
            cursor = self.editor.document().find(find_text, cursor, flags)

        cursor.endEditBlock()

        if count > 0:
            QMessageBox.information(self, "Replace All",
                                  f"Replaced {count} occurrence(s) of '{find_text}'.")
        else:
            QMessageBox.information(self, "Replace All", f"'{find_text}' not found.")

    # Delegate methods to the internal editor
    def setPlainText(self, text):
        """Set the plain text content."""
        self.editor.setPlainText(text)

    def toPlainText(self):
        """Get the plain text content."""
        return self.editor.toPlainText()

    def setLineWrapMode(self, mode):
        """Set the line wrap mode."""
        # Convert QTextEdit.LineWrapMode to QPlainTextEdit.LineWrapMode if needed
        if hasattr(mode, 'value'):
            # Handle enum values
            if mode.value == 0:  # NoWrap
                self.editor.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
            elif mode.value == 1:  # WidgetWidth
                self.editor.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        else:
            self.editor.setLineWrapMode(mode)

    def setPlaceholderText(self, text):
        """Set the placeholder text."""
        self.editor.setPlaceholderText(text)

    def setFont(self, font):
        """Set the font."""
        self.editor.setFont(font)

    def setStyleSheet(self, style):
        """Set the style sheet."""
        self.editor.setStyleSheet(style)

    def document(self):
        """Get the document."""
        return self.editor.document()

    def undo(self):
        """Undo the last operation."""
        self.editor.undo()

    def redo(self):
        """Redo the last operation."""
        self.editor.redo()

    def cut(self):
        """Cut selected text."""
        self.editor.cut()

    def copy(self):
        """Copy selected text."""
        self.editor.copy()

    def paste(self):
        """Paste text from clipboard."""
        self.editor.paste()

    def clear(self):
        """Clear all text."""
        self.editor.clear()

    def textCursor(self):
        """Get the text cursor."""
        return self.editor.textCursor()

    def setTextCursor(self, cursor):
        """Set the text cursor."""
        self.editor.setTextCursor(cursor)

    def indent_text(self):
        """Indent selected text or current line by 4 spaces."""
        self.editor.indent_text()

    def dedent_text(self):
        """Dedent selected text or current line by 4 spaces."""
        self.editor.dedent_text()


# Test the enhanced code editor
if __name__ == "__main__":
    app = QApplication(sys.argv)

    editor = EnhancedCodeEditor()
    editor.setPlainText("""BEGIN
    DECLARE x AS INTEGER
    DECLARE y AS INTEGER

    OUTPUT "Enter first number: "
    INPUT x
    OUTPUT "Enter second number: "
    INPUT y

    IF x > y THEN
        OUTPUT x, " is greater than ", y
    ELSE
        OUTPUT y, " is greater than or equal to ", x
    ENDIF
END""")

    editor.show()
    editor.resize(800, 600)

    sys.exit(app.exec())