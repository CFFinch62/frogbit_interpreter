"""
Stream Viewer Widget for Frogbit IDE
Shows active input/output streams with their status
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QLabel
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

class StreamViewerWidget(QWidget):
    """Widget to display active streams during program execution"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the UI components"""
        layout = QVBoxLayout(self)
        
        # Title label
        title = QLabel("Active Streams")
        title.setStyleSheet("font-weight: bold; font-size: 12pt; padding: 5px;")
        layout.addWidget(title)
        
        # Stream table
        self.stream_table = QTableWidget()
        self.stream_table.setColumnCount(5)
        self.stream_table.setHorizontalHeaderLabels([
            "Type", "Name", "File", "Current Line", "Status"
        ])
        
        # Configure table
        header = self.stream_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        
        self.stream_table.setAlternatingRowColors(True)
        self.stream_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        
        layout.addWidget(self.stream_table)
        
        # Info label
        self.info_label = QLabel("No active streams")
        self.info_label.setStyleSheet("color: gray; padding: 5px;")
        layout.addWidget(self.info_label)
        
    def update_streams(self, stream_manager):
        """Update the stream display from a StreamManager instance"""
        self.stream_table.setRowCount(0)
        
        if not stream_manager:
            self.info_label.setText("No active streams")
            return
        
        row = 0
        
        # Add input streams
        for stream_name, stream_info in stream_manager.input_streams.items():
            self.stream_table.insertRow(row)
            
            # Type
            type_item = QTableWidgetItem("INPUT")
            type_item.setForeground(QColor("#4CAF50"))  # Green
            self.stream_table.setItem(row, 0, type_item)
            
            # Name
            name = stream_name if stream_name else "(default)"
            self.stream_table.setItem(row, 1, QTableWidgetItem(name))
            
            # File
            filename = stream_info.get('filename', 'N/A')
            self.stream_table.setItem(row, 2, QTableWidgetItem(filename))
            
            # Current Line
            line_num = stream_info.get('current_line', 0)
            self.stream_table.setItem(row, 3, QTableWidgetItem(str(line_num)))
            
            # Status
            is_eof = stream_info.get('eof', False)
            status = "EOF" if is_eof else "Active"
            status_item = QTableWidgetItem(status)
            if is_eof:
                status_item.setForeground(QColor("#F44336"))  # Red
            else:
                status_item.setForeground(QColor("#4CAF50"))  # Green
            self.stream_table.setItem(row, 4, status_item)
            
            row += 1
        
        # Add output streams
        for stream_name, stream_info in stream_manager.output_streams.items():
            self.stream_table.insertRow(row)
            
            # Type
            type_item = QTableWidgetItem("OUTPUT")
            type_item.setForeground(QColor("#2196F3"))  # Blue
            self.stream_table.setItem(row, 0, type_item)
            
            # Name
            name = stream_name if stream_name else "(default)"
            self.stream_table.setItem(row, 1, QTableWidgetItem(name))
            
            # File
            filename = stream_info.get('filename', 'N/A')
            self.stream_table.setItem(row, 2, QTableWidgetItem(filename))
            
            # Current Line
            lines_written = stream_info.get('lines_written', 0)
            self.stream_table.setItem(row, 3, QTableWidgetItem(str(lines_written)))
            
            # Status
            status_item = QTableWidgetItem("Active")
            status_item.setForeground(QColor("#4CAF50"))  # Green
            self.stream_table.setItem(row, 4, status_item)
            
            row += 1
        
        # Update info label
        total_streams = row
        if total_streams == 0:
            self.info_label.setText("No active streams")
        elif total_streams == 1:
            self.info_label.setText("1 active stream")
        else:
            self.info_label.setText(f"{total_streams} active streams")
    
    def clear(self):
        """Clear the stream display"""
        self.stream_table.setRowCount(0)
        self.info_label.setText("No active streams")
