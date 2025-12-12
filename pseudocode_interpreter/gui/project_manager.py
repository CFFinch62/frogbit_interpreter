"""
Project Manager for PsIDE - Handles project creation, loading, and management
"""

import json
import shutil
from pathlib import Path
from datetime import datetime
from PyQt6.QtCore import QObject, pyqtSignal


class ProjectManager(QObject):
    """Manages Frogbit projects including creation, loading, and file organization"""
    
    # Signals
    project_created = pyqtSignal(str)  # project_name
    project_loaded = pyqtSignal(str)   # project_name
    project_deleted = pyqtSignal(str)  # project_name
    
    def __init__(self, parent=None):
        super().__init__(parent)
        # Get the directory where this file is located (PsIDE/pseudocode_interpreter/gui/)
        # and go up to the PsIDE root directory, then add projects
        current_file_dir = Path(__file__).parent
        pside_root = current_file_dir.parent.parent  # Go up two levels to PsIDE root
        self.projects_dir = pside_root / "projects"
        self.current_project = None
        self.current_project_path = None

        # Ensure projects directory exists
        self.projects_dir.mkdir(exist_ok=True)
    
    def create_project(self, project_name):
        """Create a new Frogbit project with standard structure"""
        if not project_name or not project_name.strip():
            raise ValueError("Project name cannot be empty")
        
        # Sanitize project name
        project_name = project_name.strip()
        if not self._is_valid_project_name(project_name):
            raise ValueError("Invalid project name. Use only letters, numbers, underscores, and hyphens.")
        
        project_path = self.projects_dir / project_name
        
        # Check if project already exists
        if project_path.exists():
            raise ValueError(f"Project '{project_name}' already exists")
        
        try:
            # Create project directory structure
            project_path.mkdir(parents=True)
            
            # Create subdirectories
            (project_path / "src").mkdir()
            (project_path / "tests").mkdir()
            (project_path / "docs").mkdir()
            (project_path / "data").mkdir()
            
            # Create project configuration file
            project_config = {
                "name": project_name,
                "version": "1.0.0",
                "description": f"Frogbit project: {project_name}",
                "main_file": "src/main.fb",
                "created_date": datetime.now().isoformat(),
                "language": "Frogbit",
                "language_version": "1.01",
                "data_directory": "data",
                "dependencies": [],
                "settings": {
                    "auto_save": True,
                    "show_line_numbers": True,
                    "tab_size": 4
                }
            }
            
            config_file = project_path / "project.json"
            with open(config_file, 'w') as f:
                json.dump(project_config, f, indent=4)
            
            # Create initial main.fb file
            main_file = project_path / "src" / "main.fb"
            with open(main_file, 'w') as f:
                f.write(f'// {project_name} - Main Frogbit file\n')
                f.write('// Created with Frogbit IDE\n')
                f.write('//\n')
                f.write('// Frogbit is a text processing language from 1997\n')
                f.write('// File I/O: Relative paths automatically use the data/ folder\n\n')
                f.write('// Example: Read from data/input.txt, write to data/output.txt\n')
                f.write('// input "input.txt"\n')
                f.write('// output "output.txt"\n')
                f.write('// for each line\n')
                f.write('//     write line\n')
                f.write('// next\n\n')
                f.write('// Your Frogbit code goes here\n')
            
            # Create README file
            readme_file = project_path / "README.md"
            with open(readme_file, 'w') as f:
                f.write(f"# {project_name}\n\n")
                f.write(f"A Frogbit project created with Frogbit IDE.\n\n")
                f.write("## Description\n\n")
                f.write(f"{project_config['description']}\n\n")
                f.write("## Project Structure\n\n")
                f.write("- `src/` - Frogbit source files (.fb)\n")
                f.write("  - `main.fb` - Main application file\n")
                f.write("  - Froglets (hotkey scripts) go here too\n")
                f.write("- `data/` - Input and output data files\n")
                f.write("  - All INPUT/OUTPUT file operations default to this folder\n")
                f.write("- `docs/` - Project documentation\n")
                f.write("- `tests/` - Test files\n\n")
                f.write("## Usage\n\n")
                f.write("1. Open the project in Frogbit IDE\n")
                f.write("2. Edit files in the `src/` folder\n")
                f.write("3. Place input data files in the `data/` folder\n")
                f.write("4. Run your Frogbit code - output files will be created in `data/`\n\n")
                f.write("## File I/O\n\n")
                f.write("Relative file paths in INPUT and OUTPUT commands are automatically\n")
                f.write("resolved to the `data/` folder. For example:\n\n")
                f.write("```frogbit\n")
                f.write('input "input.txt"   // Reads from data/input.txt\n')
                f.write('output "output.txt" // Writes to data/output.txt\n')
                f.write("```\n\n")
                f.write("Use absolute paths if you need to access files outside the project.\n")
            
            # Create example test file
            test_file = project_path / "tests" / "test_main.fb"
            with open(test_file, 'w') as f:
                f.write(f'// Test file for {project_name}\n')
                f.write('// Add your tests here\n\n')
                f.write('// Example: Test string methods\n')
                f.write('set txt = "Hello World"\n')
                f.write('if txt beginsWith "Hello" then\n')
                f.write('    // Test passed\n')
                f.write('endif\n\n')
                f.write('// Example: Test pattern matching\n')
                f.write('set line = "[section]"\n')
                f.write('if line matches "[~(name)]" then\n')
                f.write('    // name variable now contains "section"\n')
                f.write('endif\n')
            
            self.current_project = project_name
            self.current_project_path = str(project_path)
            
            self.project_created.emit(project_name)
            return str(project_path)
            
        except Exception as e:
            # Clean up on failure
            if project_path.exists():
                shutil.rmtree(project_path)
            raise e
    
    def load_project(self, project_name):
        """Load an existing project"""
        project_path = self.projects_dir / project_name
        
        if not project_path.exists():
            raise ValueError(f"Project '{project_name}' does not exist")
        
        config_file = project_path / "project.json"
        if not config_file.exists():
            raise ValueError(f"Project '{project_name}' is missing configuration file")
        
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            
            self.current_project = project_name
            self.current_project_path = str(project_path)
            
            self.project_loaded.emit(project_name)
            return config
            
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid project configuration: {e}")
    
    def delete_project(self, project_name):
        """Delete a project (with confirmation)"""
        # Validate project name
        if not project_name or not project_name.strip():
            raise ValueError("Project name cannot be empty")
        
        project_name = project_name.strip()
        project_path = self.projects_dir / project_name

        if not project_path.exists():
            raise ValueError(f"Project '{project_name}' does not exist")

        try:
            shutil.rmtree(str(project_path))

            if self.current_project == project_name:
                self.current_project = None
                self.current_project_path = None

            self.project_deleted.emit(project_name)

        except Exception as e:
            raise ValueError(f"Failed to delete project: {e}")
    
    def get_projects(self):
        """Get list of all available projects"""
        projects = []
        
        if not self.projects_dir.exists():
            return projects
        
        for item in self.projects_dir.iterdir():
            if item.is_dir() and (item / "project.json").exists():
                projects.append(item.name)
        
        return sorted(projects)
    
    def get_project_info(self, project_name):
        """Get project information from config file"""
        project_path = self.projects_dir / project_name
        config_file = project_path / "project.json"
        
        if not config_file.exists():
            return None
        
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except:
            return None
    
    def get_current_project(self):
        """Get the currently loaded project name"""
        return self.current_project
    
    def get_current_project_path(self):
        """Get the currently loaded project path"""
        return self.current_project_path
    
    def _is_valid_project_name(self, name):
        """Check if project name is valid"""
        import re
        # Allow letters, numbers, underscores, hyphens, and spaces
        pattern = r'^[a-zA-Z0-9_\-\s]+$'
        return bool(re.match(pattern, name)) and len(name) <= 50
    
    def save_project_config(self, config):
        """Save project configuration"""
        if not self.current_project:
            raise ValueError("No project currently loaded")
        
        project_path = self.projects_dir / self.current_project
        config_file = project_path / "project.json"
        
        try:
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=4)
        except Exception as e:
            raise ValueError(f"Failed to save project configuration: {e}")
