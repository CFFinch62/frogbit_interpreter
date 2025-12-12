"""
File Browser Widget for PsIDE - Hierarchical file browser for project management
"""

from PyQt6.QtWidgets import (
    QTreeView, QMenu, QInputDialog, QMessageBox, QVBoxLayout,
    QWidget, QHBoxLayout, QPushButton, QHeaderView
)
from PyQt6.QtCore import Qt, pyqtSignal, QModelIndex
from PyQt6.QtGui import QIcon, QAction, QStandardItemModel, QStandardItem
import os
import shutil


class FileBrowserWidget(QWidget):
    """File browser widget for navigating and managing project files"""

    # Signals
    file_selected = pyqtSignal(str)  # file_path
    file_opened = pyqtSignal(str)    # file_path

    def __init__(self, parent=None):
        super().__init__(parent)

        # Set up layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)

        # Create item model
        self.model = QStandardItemModel()
        self.model.setHorizontalHeaderLabels(["Files"])

        # Configure tree view
        self.tree_view = QTreeView()
        self.tree_view.setModel(self.model)
        self.tree_view.setAnimated(True)
        self.tree_view.setIndentation(20)
        self.tree_view.setSortingEnabled(True)
        self.tree_view.setAlternatingRowColors(True)

        # Hide header
        self.tree_view.header().hide()

        # Connect signals
        self.tree_view.clicked.connect(self._on_item_clicked)
        self.tree_view.doubleClicked.connect(self._on_item_double_clicked)
        self.tree_view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree_view.customContextMenuRequested.connect(self._show_context_menu)

        # Add tree view to layout
        layout.addWidget(self.tree_view)

        # Button layout for file operations
        button_layout = QHBoxLayout()

        # Add file/folder buttons
        self.new_file_button = QPushButton("New File")
        self.new_folder_button = QPushButton("New Folder")
        self.delete_button = QPushButton("Delete")

        # Make buttons smaller
        for btn in [self.new_file_button, self.new_folder_button, self.delete_button]:
            btn.setMaximumHeight(30)

        self.new_file_button.clicked.connect(lambda: self.create_new_file())
        self.new_folder_button.clicked.connect(lambda: self.create_new_folder())
        self.delete_button.clicked.connect(self.delete_selected)

        button_layout.addWidget(self.new_file_button)
        button_layout.addWidget(self.new_folder_button)
        button_layout.addWidget(self.delete_button)

        layout.addLayout(button_layout)

        # Set properties
        self.setMinimumWidth(250)
        self.current_project_path = None

    def set_root_path(self, path):
        """Set the root path for the file browser"""
        if not path or not path.strip():
            self.current_project_path = None
            self.model.clear()
            return

        if not os.path.exists(path):
            os.makedirs(path, exist_ok=True)

        self.current_project_path = path
        self._populate_model(path)

    def _populate_model(self, root_path):
        """Populate the model with items from the file system"""
        self.model.clear()
        self.model.setHorizontalHeaderLabels(["Files"])

        if not root_path or not os.path.exists(root_path):
            return

        # Create the root item (project folder)
        root_item = QStandardItem(os.path.basename(root_path))
        root_item.setData(root_path, Qt.ItemDataRole.UserRole)
        root_item.setIcon(self._get_folder_icon())

        self.model.appendRow(root_item)

        # Recursively add all files and folders
        self._add_children(root_item, root_path)

        # Expand the root node
        self.tree_view.expand(root_item.index())

    def _add_children(self, parent_item, parent_path):
        """Add child items (files and folders) to the parent item"""
        try:
            # Get all items in the directory
            items = os.listdir(parent_path)

            # Add folders first
            folders = []
            files = []

            for name in sorted(items):
                path = os.path.join(parent_path, name)

                if os.path.isdir(path):
                    folders.append((name, path))
                elif os.path.isfile(path):
                    files.append((name, path))

            # Add folders
            for name, path in folders:
                item = QStandardItem(name)
                item.setData(path, Qt.ItemDataRole.UserRole)
                item.setIcon(self._get_folder_icon())
                parent_item.appendRow(item)

                # Recursively add children of this folder
                self._add_children(item, path)

            # Add files
            for name, path in files:
                item = QStandardItem(name)
                item.setData(path, Qt.ItemDataRole.UserRole)
                item.setIcon(self._get_file_icon(name))
                parent_item.appendRow(item)

        except Exception as e:
            print(f"Error populating directory {parent_path}: {e}")

    def _get_file_icon(self, filename):
        """Get appropriate icon for file type"""
        return self.style().standardIcon(self.style().StandardPixmap.SP_FileIcon)

    def _get_folder_icon(self):
        """Get folder icon"""
        return self.style().standardIcon(self.style().StandardPixmap.SP_DirIcon)

    def _on_item_clicked(self, index):
        """Handle item click"""
        item = self.model.itemFromIndex(index)
        if item:
            file_path = item.data(Qt.ItemDataRole.UserRole)
            if file_path and os.path.isfile(file_path):
                self.file_selected.emit(file_path)

    def _on_item_double_clicked(self, index):
        """Handle item double click"""
        item = self.model.itemFromIndex(index)
        if item:
            file_path = item.data(Qt.ItemDataRole.UserRole)
            if file_path and os.path.isfile(file_path):
                self.file_opened.emit(file_path)

    def _show_context_menu(self, position):
        """Show context menu for file operations"""
        index = self.tree_view.indexAt(position)

        menu = QMenu(self)

        if index.isValid():
            item = self.model.itemFromIndex(index)
            file_path = item.data(Qt.ItemDataRole.UserRole)

            if os.path.isfile(file_path):
                # File context menu
                open_action = QAction("Open", self)
                open_action.triggered.connect(lambda: self.file_opened.emit(file_path))
                menu.addAction(open_action)

                menu.addSeparator()

                rename_action = QAction("Rename", self)
                rename_action.triggered.connect(lambda: self._rename_item(item))
                menu.addAction(rename_action)

                delete_action = QAction("Delete", self)
                delete_action.triggered.connect(lambda: self._delete_item(item))
                menu.addAction(delete_action)

            elif os.path.isdir(file_path):
                # Folder context menu
                new_file_action = QAction("New File", self)
                new_file_action.triggered.connect(lambda: self.create_new_file(file_path))
                menu.addAction(new_file_action)

                new_folder_action = QAction("New Folder", self)
                new_folder_action.triggered.connect(lambda: self.create_new_folder(file_path))
                menu.addAction(new_folder_action)

                menu.addSeparator()

                rename_action = QAction("Rename", self)
                rename_action.triggered.connect(lambda: self._rename_item(item))
                menu.addAction(rename_action)

                if file_path != self.current_project_path:  # Don't allow deleting project root
                    delete_action = QAction("Delete", self)
                    delete_action.triggered.connect(lambda: self._delete_item(item))
                    menu.addAction(delete_action)
        else:
            # Empty space context menu
            new_file_action = QAction("New File", self)
            new_file_action.triggered.connect(lambda: self.create_new_file())
            menu.addAction(new_file_action)

            new_folder_action = QAction("New Folder", self)
            new_folder_action.triggered.connect(lambda: self.create_new_folder())
            menu.addAction(new_folder_action)

        if not menu.isEmpty():
            menu.exec(self.tree_view.mapToGlobal(position))

    def create_new_file(self, parent_dir=None):
        """Create a new file"""
        if parent_dir is None:
            # Check if there's a selected item in the tree view
            current_index = self.tree_view.currentIndex()
            if current_index.isValid():
                item = self.model.itemFromIndex(current_index)
                selected_path = item.data(Qt.ItemDataRole.UserRole)
                if selected_path:
                    if os.path.isdir(selected_path):
                        # If selected item is a folder, use it as parent
                        parent_dir = selected_path
                    else:
                        # If selected item is a file, use its parent directory
                        parent_dir = os.path.dirname(selected_path)

            # Fall back to project root if no selection or invalid selection
            if not parent_dir:
                parent_dir = self.current_project_path

        if not parent_dir:
            QMessageBox.warning(self, "Warning", "No project directory selected")
            return

        # Get filename from user
        filename, ok = QInputDialog.getText(
            self, "New File", "Enter filename:", text="new_file.psc"
        )

        if not ok or not filename:
            return

        # Ensure .psc extension for Pseudocode files
        if not filename.endswith('.psc') and not '.' in filename:
            filename += '.psc'

        file_path = os.path.join(parent_dir, filename)

        try:
            # Check if file already exists
            if os.path.exists(file_path):
                QMessageBox.warning(self, "Warning", f"File '{filename}' already exists")
                return

            # Create the file
            with open(file_path, 'w') as f:
                f.write(f"// {filename}\n")
                f.write("// Created with Frogbit IDE\n\n")
                f.write("// Your Frogbit code goes here\n")
                f.write("// Remember: File I/O uses the data/ folder for relative paths\n")

            # Refresh the view
            self._populate_model(self.current_project_path)

            # Emit signal to open the new file
            self.file_opened.emit(file_path)

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to create file: {str(e)}")

    def create_new_folder(self, parent_dir=None):
        """Create a new folder"""
        if parent_dir is None:
            # Check if there's a selected item in the tree view
            current_index = self.tree_view.currentIndex()
            if current_index.isValid():
                item = self.model.itemFromIndex(current_index)
                selected_path = item.data(Qt.ItemDataRole.UserRole)
                if selected_path:
                    if os.path.isdir(selected_path):
                        # If selected item is a folder, use it as parent
                        parent_dir = selected_path
                    else:
                        # If selected item is a file, use its parent directory
                        parent_dir = os.path.dirname(selected_path)

            # Fall back to project root if no selection or invalid selection
            if not parent_dir:
                parent_dir = self.current_project_path

        if not parent_dir:
            QMessageBox.warning(self, "Warning", "No project directory selected")
            return

        # Get folder name from user
        folder_name, ok = QInputDialog.getText(
            self, "New Folder", "Enter folder name:"
        )

        if not ok or not folder_name:
            return

        folder_path = os.path.join(parent_dir, folder_name)

        try:
            os.makedirs(folder_path, exist_ok=False)

            # Refresh the view
            self._populate_model(self.current_project_path)

        except FileExistsError:
            QMessageBox.warning(self, "Warning", f"Folder '{folder_name}' already exists")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to create folder: {str(e)}")

    def delete_selected(self):
        """Delete the currently selected item"""
        current_index = self.tree_view.currentIndex()
        if current_index.isValid():
            item = self.model.itemFromIndex(current_index)
            self._delete_item(item)

    def _delete_item(self, item):
        """Delete an item (file or folder)"""
        if not item:
            return

        file_path = item.data(Qt.ItemDataRole.UserRole)
        if not file_path:
            return

        # Confirm deletion
        name = os.path.basename(file_path)
        item_type = "folder" if os.path.isdir(file_path) else "file"

        reply = QMessageBox.question(
            self, "Confirm Deletion",
            f"Are you sure you want to delete the {item_type} '{name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            if os.path.isdir(file_path):
                shutil.rmtree(file_path)
            else:
                os.remove(file_path)

            # Refresh the view
            self._populate_model(self.current_project_path)

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to delete {item_type}: {str(e)}")

    def _rename_item(self, item):
        """Rename an item"""
        if not item:
            return

        file_path = item.data(Qt.ItemDataRole.UserRole)
        if not file_path:
            return

        old_name = os.path.basename(file_path)

        # Get new name from user
        new_name, ok = QInputDialog.getText(
            self, "Rename", "Enter new name:", text=old_name
        )

        if not ok or not new_name or new_name == old_name:
            return

        new_path = os.path.join(os.path.dirname(file_path), new_name)

        try:
            os.rename(file_path, new_path)

            # Refresh the view
            self._populate_model(self.current_project_path)

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to rename: {str(e)}")

    def refresh(self):
        """Refresh the file browser"""
        if self.current_project_path:
            # Save expanded state
            expanded_paths = self._get_expanded_paths()

            # Repopulate the model
            self._populate_model(self.current_project_path)

            # Restore expanded state
            self._restore_expanded_paths(expanded_paths)

    def _get_expanded_paths(self):
        """Get list of expanded folder paths"""
        expanded = []

        def check_expanded(item):
            if item is None:
                return

            # Get the path for this item
            path = item.data(Qt.ItemDataRole.UserRole)
            if path and os.path.isdir(path):
                index = item.index()
                if self.tree_view.isExpanded(index):
                    expanded.append(path)

            # Check children
            for row in range(item.rowCount()):
                child = item.child(row)
                check_expanded(child)

        # Start from root
        for row in range(self.model.rowCount()):
            root_item = self.model.item(row)
            check_expanded(root_item)

        return expanded

    def _restore_expanded_paths(self, expanded_paths):
        """Restore expanded state for folders"""
        if not expanded_paths:
            return

        def expand_matching(item):
            if item is None:
                return

            # Get the path for this item
            path = item.data(Qt.ItemDataRole.UserRole)
            if path and path in expanded_paths:
                index = item.index()
                self.tree_view.expand(index)

            # Check children
            for row in range(item.rowCount()):
                child = item.child(row)
                expand_matching(child)

        # Start from root
        for row in range(self.model.rowCount()):
            root_item = self.model.item(row)
            expand_matching(root_item)
