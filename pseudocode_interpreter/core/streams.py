"""
Frogbit Stream Management System

This module handles file I/O streams for the Frogbit interpreter.
Frogbit supports:
- Implicit streams (default input/output)
- Named streams (e.g., "input 'file.txt' to data")
- Multiple open streams simultaneously
"""

import os
from typing import Optional, Dict, List


class Stream:
    """Represents a file stream (input or output)"""
    
    def __init__(self, filename: Optional[str], mode: str = 'r', append: bool = False):
        """
        Initialize a stream

        Args:
            filename: Path to the file (can be None for in-memory streams)
            mode: 'r' for reading, 'w' for writing
            append: If True and mode is 'w', append to file instead of overwriting
        """
        self.filename = filename
        self.mode = mode
        self.append = append
        self.file_handle: Optional[object] = None
        self.lines: List[str] = []
        self.current_line_index: int = 0
        self.is_open: bool = False
        self.buffer: List[str] = []  # For output streams
        self.is_memory_stream: bool = (filename is None)  # In-memory stream flag
        
    def open(self):
        """Open the file stream"""
        if self.is_open:
            return

        try:
            if self.mode == 'r':
                # Reading mode - load all lines into memory
                if self.is_memory_stream:
                    raise Exception("Cannot open in-memory stream for reading")

                if not os.path.exists(self.filename):
                    raise Exception(f"File not found: {self.filename}")

                # Try multiple encodings (for legacy Windows files)
                encodings = ['utf-8', 'cp1252', 'latin-1', 'iso-8859-1']
                lines = None
                last_error = None

                for encoding in encodings:
                    try:
                        with open(self.filename, 'r', encoding=encoding) as f:
                            # Read all lines, preserving line endings
                            lines = [line.rstrip('\n\r') for line in f.readlines()]
                        break  # Success!
                    except (UnicodeDecodeError, LookupError) as e:
                        last_error = e
                        continue

                if lines is None:
                    raise Exception(f"Could not decode file with any supported encoding: {last_error}")

                self.lines = lines
                self.current_line_index = 0
                self.is_open = True

            elif self.mode == 'w':
                # Writing mode - just mark as open, we'll write on close
                self.buffer = []
                self.is_open = True

        except Exception as e:
            raise Exception(f"Error opening file '{self.filename}': {str(e)}")
    
    def read_line(self) -> Optional[str]:
        """
        Read the next line from the stream
        
        Returns:
            The next line, or None if end of file
        """
        if not self.is_open:
            raise Exception(f"Stream '{self.filename}' is not open")
            
        if self.mode != 'r':
            raise Exception(f"Cannot read from output stream '{self.filename}'")
            
        if self.current_line_index >= len(self.lines):
            return None
            
        line = self.lines[self.current_line_index]
        self.current_line_index += 1
        return line
    
    def write_line(self, text: str):
        """
        Write a line to the stream

        Args:
            text: The text to write
        """
        if not self.is_open:
            raise Exception(f"Stream '{self.filename}' is not open")

        if self.mode != 'w':
            raise Exception(f"Cannot write to input stream '{self.filename}'")

        # Ensure text is not None
        if text is None:
            text = ""

        self.buffer.append(text)
    
    def has_more_lines(self) -> bool:
        """Check if there are more lines to read"""
        if not self.is_open or self.mode != 'r':
            return False
        return self.current_line_index < len(self.lines)
    
    def close(self):
        """Close the stream and write buffered data if output stream"""
        if not self.is_open:
            return

        if self.mode == 'w' and self.buffer and not self.is_memory_stream:
            # Write all buffered lines to file (only if not in-memory stream)
            mode = 'a' if self.append else 'w'
            try:
                with open(self.filename, mode, encoding='utf-8') as f:
                    for line in self.buffer:
                        f.write(line + '\n')
            except Exception as e:
                raise Exception(f"Error writing to file '{self.filename}': {str(e)}")

        self.is_open = False
        # Don't clear buffer for in-memory streams - they might be written later
        if not self.is_memory_stream:
            self.buffer = []


class StreamManager:
    """Manages all file streams for the Frogbit interpreter"""

    def __init__(self, base_dir: Optional[str] = None):
        """
        Initialize the stream manager

        Args:
            base_dir: Base directory for resolving relative file paths.
                     If None, uses current working directory.
        """
        self.streams: Dict[str, Stream] = {}
        self.implicit_input: Optional[Stream] = None
        self.implicit_output: Optional[Stream] = None
        self.base_dir = base_dir or os.getcwd()
        self.data_dir = None  # Will be set to project's data folder if available

        # Callbacks for GUI integration
        self.on_input_opened = None  # Callback(file_path) when input file is opened
        self.on_output_opened = None  # Callback(file_path) when output file is opened
        
    def _resolve_path(self, filename: str) -> str:
        """
        Resolve a file path relative to the base directory or data directory

        Args:
            filename: The filename or path to resolve

        Returns:
            Absolute path to the file
        """
        # If it's already an absolute path, use it as-is
        if os.path.isabs(filename):
            return filename

        # Try data directory first (if set)
        if self.data_dir:
            data_path = os.path.join(self.data_dir, filename)
            # For input files, check if it exists in data dir
            if os.path.exists(data_path):
                return data_path
            # For output files, default to data dir even if it doesn't exist yet
            return data_path

        # Fall back to base directory
        return os.path.join(self.base_dir, filename)

    def set_data_directory(self, data_dir: str):
        """
        Set the data directory for file I/O operations

        Args:
            data_dir: Path to the data directory (typically project_root/data)
        """
        self.data_dir = data_dir

    def open_input(self, filename: str, stream_name: Optional[str] = None):
        """
        Open a file for reading

        Args:
            filename: Path to the file (relative paths resolved to data directory)
            stream_name: Optional name for the stream. If None, uses implicit input
        """
        resolved_path = self._resolve_path(filename)
        stream = Stream(resolved_path, mode='r')
        stream.open()

        if stream_name:
            # Named stream
            self.streams[stream_name] = stream
        else:
            # Implicit input
            if self.implicit_input:
                self.implicit_input.close()
            self.implicit_input = stream

        # Notify GUI if callback is set
        if self.on_input_opened:
            self.on_input_opened(resolved_path)

    def open_output(self, filename: str, stream_name: Optional[str] = None, append: bool = False):
        """
        Open a file for writing

        Args:
            filename: Path to the file (relative paths resolved to data directory)
            stream_name: Optional name for the stream. If None, uses implicit output
            append: If True, append to file instead of overwriting
        """
        resolved_path = self._resolve_path(filename)
        stream = Stream(resolved_path, mode='w', append=append)
        stream.open()

        if stream_name:
            # Named stream
            self.streams[stream_name] = stream
        else:
            # Implicit output
            if self.implicit_output:
                self.implicit_output.close()
            self.implicit_output = stream

        # Notify GUI if callback is set
        if self.on_output_opened:
            self.on_output_opened(resolved_path)

    def read_line(self, stream_name: Optional[str] = None) -> Optional[str]:
        """
        Read a line from a stream

        Args:
            stream_name: Name of the stream. If None, uses implicit input

        Returns:
            The next line, or None if end of file
        """
        if stream_name:
            if stream_name not in self.streams:
                raise Exception(f"Stream '{stream_name}' not found")
            return self.streams[stream_name].read_line()
        else:
            if not self.implicit_input:
                raise Exception("No implicit input stream open")
            return self.implicit_input.read_line()

    def write_line(self, text: str, stream_name: Optional[str] = None):
        """
        Write a line to a stream

        Args:
            text: The text to write
            stream_name: Name of the stream. If None, uses implicit output
        """
        if stream_name:
            # Auto-create named output stream if it doesn't exist (in-memory buffer)
            if stream_name not in self.streams:
                stream = Stream(None, mode='w')  # In-memory stream
                stream.open()
                self.streams[stream_name] = stream
            self.streams[stream_name].write_line(text)
        else:
            if not self.implicit_output:
                # No output file opened - write to stdout (will be captured by GUI)
                print(text)
            else:
                self.implicit_output.write_line(text)

    def has_more_lines(self, stream_name: Optional[str] = None) -> bool:
        """
        Check if a stream has more lines to read

        Args:
            stream_name: Name of the stream. If None, uses implicit input

        Returns:
            True if there are more lines, False otherwise
        """
        if stream_name:
            if stream_name not in self.streams:
                return False
            return self.streams[stream_name].has_more_lines()
        else:
            if not self.implicit_input:
                return False
            return self.implicit_input.has_more_lines()

    def get_stream(self, stream_name: str) -> Optional[Stream]:
        """Get a named stream"""
        return self.streams.get(stream_name)

    def close_stream(self, stream_name: str):
        """Close a named stream"""
        if stream_name in self.streams:
            self.streams[stream_name].close()
            del self.streams[stream_name]

    def close_all(self):
        """Close all streams"""
        if self.implicit_input:
            self.implicit_input.close()
            self.implicit_input = None

        if self.implicit_output:
            self.implicit_output.close()
            self.implicit_output = None

        for stream in self.streams.values():
            stream.close()

        self.streams.clear()

    def write_stream_to_file(self, stream_name: str, filename: str, append: bool = False):
        """
        Write a named stream's buffer to a file

        This is used for: output "file.txt" from streamName

        Args:
            stream_name: Name of the stream to write
            filename: Path to the output file
            append: If True, append to file instead of overwriting
        """
        if stream_name not in self.streams:
            raise Exception(f"Stream '{stream_name}' not found")

        stream = self.streams[stream_name]

        if stream.mode != 'w':
            raise Exception(f"Stream '{stream_name}' is not an output stream")

        # Write the buffer to the specified file
        mode = 'a' if append else 'w'
        try:
            with open(filename, mode, encoding='utf-8') as f:
                for line in stream.buffer:
                    f.write(line + '\n')
        except Exception as e:
            raise Exception(f"Error writing stream '{stream_name}' to file '{filename}': {str(e)}")

