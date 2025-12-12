# basic-tests

A Frogbit project created with Frogbit IDE.

## Description

Frogbit project: basic-tests

## Project Structure

- `src/` - Frogbit source files (.fb)
  - `main.fb` - Main application file
  - Froglets (hotkey scripts) go here too
- `data/` - Input and output data files
  - All INPUT/OUTPUT file operations default to this folder
- `docs/` - Project documentation
- `tests/` - Test files

## Usage

1. Open the project in Frogbit IDE
2. Edit files in the `src/` folder
3. Place input data files in the `data/` folder
4. Run your Frogbit code - output files will be created in `data/`

## File I/O

Relative file paths in INPUT and OUTPUT commands are automatically
resolved to the `data/` folder. For example:

```frogbit
input "input.txt"   // Reads from data/input.txt
output "output.txt" // Writes to data/output.txt
```

Use absolute paths if you need to access files outside the project.
