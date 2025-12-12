# Frogbit Modern - Design Document

## Executive Summary

**Frogbit Modern** is a reimagining of the 1997 Frogbit IDE and programming language for text manipulation. The original was a Windows 95 application combining an integrated development environment with a domain-specific language optimized for file processing, text extraction, and automation tasks.

This modern version will be a cross-platform (Windows, macOS, Linux) application built with contemporary technologies while preserving the simplicity and power that made the original Frogbit valuable for text processing tasks.

## Original Frogbit Overview

### What It Was
- **Product**: Frogbit V1.01 (August 8, 1997)
- **Previous Version**: V1.00 (July 17, 1997)
- **Copyright**: © Axiomatic Software 1996, 1997
- **Purpose**: IDE + Programming Language for text manipulation and file processing
- **Platform**: Windows 95 and Windows NT 4
- **License**: Freeware (versions 0.xx and 1.xx)
- **Target Users**: Users needing to process text files, extract data from reports, automate file operations
- **Contact**: frogbit@axiomati.demon.co.uk
- **Website**: http://www.axiomati.demon.co.uk/

### Key Strengths
1. **Simplicity**: Easy-to-learn syntax focused on common text processing tasks
2. **Integration**: Built-in IDE with debugger, watches, and project management
3. **Specialization**: Domain-specific language optimized for text/file operations
4. **Interactivity**: Built-in dialogs and user interaction capabilities
5. **Automation**: Windows automation via sendkeys and shell execution

## Language Design

### Core Philosophy
- **Readable**: Natural language-like syntax
- **Focused**: Optimized for text/file processing, not general-purpose computing
- **Interactive**: First-class support for user dialogs and file selection
- **Practical**: Common operations should be simple one-liners
- **Implicit**: Many operations work on implicit variables (like `line` in loops)

### Data Types

#### Primitive Types
```
String      - Default type, implicit in most contexts
Number      - Numeric values (integers and floats)
Boolean     - true/false
```

#### Structured Types
```
File        - File handle with automatic line iteration (named streams)
Tree        - Hierarchical key-value store (accessed with @ or [])
Array       - Indexed collection (accessed with [])
```

### Key Syntax Features

#### Comments
```frogbit
// C++ style comments (not # or --)
```

#### String Concatenation
Strings are concatenated with **spaces**, not operators:
```frogbit
write "Hello " name "!"
set message = "Count is " count
```

#### Comparison Operators
```frogbit
=           # equality (not ==)
<>          # not equal (not !=)
<, >, <=, >= # comparison
```

### Variables

#### Built-in Variables
```
line            - Current line in 'for each line' loop
filePath        - Full path of current file in 'for each file'
input           - Current input file/stream
output          - Current output file/stream
selectedText    - Text selected in editor (froglets)
beforeSelectedText - Text before selection
afterSelectedText  - Text after selection
word            - Word under cursor
beforeWord      - Text before cursor word
afterLastWord   - Text after last word
currentDir      - Current working directory
windowsDir      - Windows system directory
clipboard       - Clipboard content
hotkey          - Which hotkey was pressed (froglets)
chosenFile      - File from dialog
chosenItem      - Item from list dialog
chosenButton    - Button clicked in dialog
found           - Boolean set by skip/copy operations
arg 1, arg 2... - Command line arguments
```

#### Variable Scopes
- **Local**: Default scope within blocks
- **Project**: Shared across program runs (persistent)
- **Shared**: Persistent across sessions

### Operators

#### String Concatenation
Strings are concatenated with **spaces** (no operator needed):
```frogbit
set message = "Hello " name "!"
write "Count: " count " items"
```

#### String Operators (as functions/methods)
```frogbit
line beginsWith "prefix"        - Check if starts with
line contains "text"            - Check if contains
line matches "pattern"          - Pattern matching with captures
str exceptLast n                - All but last n characters
str withAll "old" replacedBy "new"  - Replace all
str withFirst "old" replacedBy "new" - Replace first
```

#### Numeric Operators
```frogbit
+, -, *, /      - Arithmetic
```

#### Comparison Operators
```frogbit
=               - Equality (not ==)
<>              - Not equal (not !=)
<, >, <=, >=    - Comparison
```

#### Logical Operators
```frogbit
and, or, not    - Boolean logic
```

### String Functions

```frogbit
# Extraction
atIndex(str, n, len)        - Substring at position
str exceptLast n            - All but last n chars (method syntax)
lastWord str                - Get last word
trim str                    - Remove whitespace (method syntax)

# Replacement
str withAll "old" replacedBy "new"   - Replace all (method syntax)
str withFirst "old" replacedBy "new" - Replace first (method syntax)

# Path manipulation
driveDirOf(path)            - Extract directory
fileOf(path)                - Extract filename
withDriveDir(file, dir)     - Combine directory and filename
withFileExt(file, ext)      - Change file extension

# Line processing
nextLineIn(str)             - Extract next line
asLines "a|b|c"             - Convert pipe-delimited to lines

# Case conversion
lowerCase(str)              - Convert to lowercase
upperCase(str)              - Convert to uppercase

# Formatting
leftJustify(str, width)     - Left-align in field
rightJustify(str, width)    - Right-align in field
```

### File/Tree Functions

```frogbit
fileExists(path)            - Check if file exists
fileDateTimeOf(path)        - Get file timestamp
dateTimeAs(dt, format)      - Format datetime
childKeysOf(tree, key)      - Get child keys
hasChildren(tree, key)      - Check for children
someLeft stream             - True if stream has more data
noneLeft stream             - True if stream is exhausted
```

## Command Reference

### Control Flow

#### if..then..elseif..else..endif
```frogbit
if condition then
    // statements
endif

if condition then
    // statements
elseif condition then
    // statements
else
    // statements
endif
```

#### Postfix conditionals
```frogbit
statement if condition
statement unless condition

write "Found!" if line contains "test"
again if line = ""
leave unless found
error "Missing data" if count = 0
```

#### do..loop
```frogbit
do
    // statements
loop

do while condition
    // statements
loop

do until condition
    // statements
loop

// Control flow within loops
leave               // exit loop
leave if condition
leave unless condition
again               // continue to next iteration
again if condition
```

#### for each..next
```frogbit
// Iterate over lines (implicit input)
for each line
    // 'line' variable contains current line
next

// Iterate over lines from named stream
for each line from data
    // process line
next

// Iterate over files
for each file "*.txt" in directory
    // 'filePath' contains full path
next

// Iterate over words
for each word in text
    // process word
next
```

### File I/O Commands

#### input
```frogbit
input "filename.txt"                    // Open file for reading (implicit)
input "filename.txt" to data            // Open file to named stream
```

#### output
```frogbit
output "result.txt"                     // Open file for writing (implicit)
output "result.txt" from report         // Write named stream to file
output "result.txt" append              // Append to file
```

#### read
```frogbit
read                                    // Read next line into 'line'
read from data                          // Read from named stream
```

#### write
```frogbit
write                                   // Write current 'line' to output
write "text"                            // Write literal text
write var1 var2 var3                    // Concatenate and write
write to report                         // Write to named stream
write value to report                   // Write value to named stream
```

#### copy lines
```frogbit
copy lines                              // Copy all remaining lines
copy lines from data to report          // Copy between named streams
copy lines until condition              // Copy until condition met
copy lines where condition              // Copy only matching lines
copy lines from data to report where not (line beginsWith "--")
copy lines from data to report until line contains "END"
```

#### skip lines
```frogbit
skip lines until condition              // Skip until condition met
skip lines from data until line beginsWith "=="
skip 5 lines                            // Skip specific count
```

### Pattern Matching

#### matches operator
The `matches` operator uses `~(varname)` for capture groups:
```frogbit
if line matches "Total for ~(town), ~(month) ~(year): ~(total)" then
    write town ": " total " (" month " " year ")"
endif

// Extract section headers
if line matches "[~(section)]" then
    // section variable now contains the captured text
endif

// Parse key=value
if line matches "~(key)=~(value)" then
    write key " is " value
endif

// Extract delimited fields in a loop
do while rest matches " ~(field)|~(rest)"
    write field to fields
loop
```

### User Interaction Commands

#### choose button
```frogbit
choose button "Continue" or "Cancel" title "Confirm"
if chosenButton = "Continue" then
    // proceed
endif
```

#### choose input/output
```frogbit
choose input "*.txt" title "Select Input File"
choose output defaultExt ".csv" title "Save Results"
```

#### choose list item
```frogbit
choose list item from items title "Select Option"
// Result in chosenItem
```

#### choose menu item
```frogbit
choose menu item from choices atMousePointer trapCancel
if chosenItem <> "" then
    // user didn't cancel
endif
```

#### get input line
```frogbit
get input line prompt "Enter name:" into name
```

### System Commands

#### shell execute
```frogbit
shell execute "notepad.exe" with "file.txt"
shell execute "program.exe" wait
shell execute file nowait               // Execute without waiting
```

#### sendkeys
```frogbit
sendkeys "{TAB}{ENTER}"
sendkeys "text to type"
sendkeys keys                           // Send variable content
```

#### foreground
```frogbit
foreground "Window Title"               // Bring window to front
```

#### wait for
```frogbit
wait for "Window Title"                 // Wait for window to appear
wait for 1000                           // Wait milliseconds
wait for key "ctrl+shift+C" minimised   // Wait for hotkey (froglets)
```

### Variable Commands

#### set
```frogbit
set variable = expression
set counter = counter + 1
set message = "Hello " name "!"         // Space concatenation
set output = ""                         // Empty string
```

#### Array/Tree access
```frogbit
set memory[n] = selectedText            // Array indexing
set value = defs@key                    // Tree access with @
```

#### increment/decrement
```frogbit
increment counter
increment counter by 5
decrement counter
```

#### delete value
```frogbit
delete tree.key.value
```

#### delete children
```frogbit
delete children of tree.key
```

### Control Commands

#### error
```frogbit
error "Error message"                   # Raise error and stop
```

#### pause
```frogbit
pause                                   # Pause execution (IDE)
```

#### status
```frogbit
status "Processing file..."             # Update status bar
```

#### refresh
```frogbit
refresh                                 # Refresh IDE display
```

#### reset
```frogbit
reset                                   # Reset program state
```

## Example Programs

### Example 1: Remove Blank Lines
```frogbit
// Remove blank lines from a file
input "data.in"

for each line
    if line <> "" then
        write
    endif
next
```

### Example 2: Extract Data with Pattern Matching
```frogbit
// Extract data from report using pattern matching
input "report.txt"

for each line
    if line matches "Total for ~(town), ~(month) ~(year): ~(total)" then
        write town ": " total " (" month " " year ")"
    endif
next
```

### Example 3: Process Files in Directory
```frogbit
// Show first non-blank line of all .txt files
for each file "*.txt" in windowsDir
    input filePath
    skip lines until line <> ""
    write filePath ": " line
next
```

### Example 4: Named Streams
```frogbit
// Copy non-separator lines using named streams
input "data.in" to data
copy lines from data to report where not (line beginsWith "--")
output "data.out" from report
```

### Example 5: Interactive File Processing
```frogbit
// Let user select files and processing options
choose input "*.log" title "Select Log File"
choose button "Summary" or "Detail" or "Cancel" title "Report Type"

if chosenButton = "Cancel" then
    error "Cancelled by user"
endif

set reportType = chosenButton
input chosenFile
choose output defaultExt ".txt" title "Save Report"

set lineCount = 0
set errorCount = 0

for each line
    set lineCount = lineCount + 1

    if line contains "ERROR" then
        set errorCount = errorCount + 1
        if reportType = "Detail" then
            write line
        endif
    endif
next

if reportType = "Summary" then
    write "Total lines: " lineCount
    write "Errors found: " errorCount
endif
```

### Example 6: Froglet (Hotkey Application)
```frogbit
// Append selected text to clipboard with ctrl+shift+C
do
    wait for key "ctrl+shift+C" minimised
    set clipboard = clipboard selectedText
loop
```

### Example 7: Parse INI File
```frogbit
// Parse .INI file structure
input "config.ini"

set section = ""

for each line
    again if line = ""                  // skip blank lines

    if line matches "[~(section)]" then
        // section variable is now set

    elseif line matches "~(key)=~(value)" then
        error "setting found before first section" if section = ""
        write section ":" key ":" value

    else
        error "unrecognised line: " line
    endif
next
```

## IDE Features

### Core Components

#### 1. Code Editor
- Syntax highlighting for Frogbit language
- Auto-completion for commands and variables
- Code folding for blocks (if/for/do)
- Line numbers and current line highlighting
- Multiple file tabs

#### 2. Project Management
- Project files (.frogbit) containing:
  - Source code
  - Project settings
  - Breakpoints
  - Watch variables
- Project wizard for common tasks:
  - File processing templates
  - Data extraction templates
  - Batch processing templates

#### 3. Debugger
- **Breakpoints**: Click line to toggle
- **Step execution**: Step into/over/out
- **Auto-step**: Slow motion execution with visual feedback
- **Variable watches**: Monitor variable values in real-time
- **Call stack**: View execution path
- **Variable tooltips**: Hover over variables to see values

#### 4. Watches Panel
- Grid view of watched variables
- Add/edit/delete watches
- Automatic update during execution
- Support for expressions, not just variables
- Tree view for structured data

#### 5. Output/Console
- Program output display
- Error messages with line numbers
- Runtime statistics
- Status messages

#### 6. File Views
- Quick preview of input/output files
- Synchronized with program execution
- Highlight current line being processed

### Menu Structure

#### Project Menu
- New Project
- Open Project
- Save Project / Save As
- Project Wizard
- Make Shortcut (create standalone executable)
- Recent Projects (1-4)
- Exit

#### Edit Menu
- Undo / Redo
- Cut / Copy / Paste
- Find / Find Next
- Replace
- Comment/Uncomment
- Go to Line

#### View Menu
- Watches Panel
- Output Panel
- File Views
- Highlight Current Line
- Notes/Comments Panel
- Profiler (execution statistics)

#### Run Menu
- Run (F5)
- Step Over (F10)
- Step Into (F11)
- Step Out (Shift+F11)
- Auto-Step (slow motion)
- Toggle Breakpoint (F9)
- Clear All Breakpoints
- Command Line Arguments

#### Tools Menu
- Options/Preferences
- Fonts
- Color Scheme
- External Tools

#### Help Menu
- Help Topics
- Word Under Cursor (context help)
- Tip of the Day
- Examples/Recipes
- Online Documentation
- About

### Configuration Options

#### Compiler Options
- Show warnings
- Auto-indent after compile
- Indentation spaces (default: 4)

#### File Options
- Auto-save before run
- Auto-save before close
- Backup files (.bak)

#### Display Options
- Show 'changed' indicator in status
- Show tips at startup
- Show variable tooltips
- Show tooltips even on white background
- Redraw while dragging splitter

#### Performance Options
- Memory allocation strategy
- Sendkeys shell execute delay
- Sendkeys between-keys delay

## Technical Architecture

### Technology Stack

#### Frontend (IDE)
- **Framework**: Electron or Tauri (cross-platform desktop)
- **UI Library**: React or Vue.js
- **Editor**: Monaco Editor (VS Code's editor) or CodeMirror
- **Styling**: Tailwind CSS or Material-UI

#### Backend (Language Runtime)
- **Language**: Rust or Go (for performance and safety)
- **Parser**: Tree-sitter or hand-written recursive descent
- **Execution**: Bytecode interpreter or tree-walking interpreter

#### Alternative: Web-Based
- **Frontend**: Modern web app (React/Vue)
- **Backend**: Node.js or Python FastAPI
- **Deployment**: Desktop app via Electron or web service

### Architecture Layers

```
┌─────────────────────────────────────────┐
│           IDE User Interface            │
│  (Editor, Debugger, Watches, Output)    │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│         Language Services               │
│  (Syntax Highlighting, Auto-complete,   │
│   Error Checking, Formatting)           │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│            Compiler/Parser              │
│  (Lexer → Parser → AST → Bytecode)      │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│         Runtime/Interpreter             │
│  (Bytecode Execution, Memory Mgmt,      │
│   File I/O, System Calls)               │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│         Standard Library                │
│  (String Functions, File Operations,    │
│   Dialog Boxes, System Integration)     │
└─────────────────────────────────────────┘
```

### File Formats

#### Project File (.frogbit)
```json
{
  "version": "2.0",
  "name": "MyProject",
  "source": "main.fb",
  "settings": {
    "autoSave": true,
    "indentSpaces": 4
  },
  "breakpoints": [10, 25, 42],
  "watches": ["lineCount", "errorCount"],
  "commandLine": "--verbose"
}
```

#### Source File (.fb)
Plain text file with Frogbit code

#### Compiled/Standalone (.exe or binary)
- Bundled runtime + bytecode
- No external dependencies
- Can run without IDE (FrogbitRUN)

## Language Grammar (EBNF-style)

```
program         ::= statement*

statement       ::= command
                  | control_flow
                  | assignment
                  | comment
                  | postfix_statement

comment         ::= '//' text EOL

assignment      ::= 'set' lvalue '=' expression

lvalue          ::= identifier
                  | identifier '[' expression ']'
                  | identifier '@' identifier
                  | identifier '.' identifier

control_flow    ::= if_statement
                  | for_statement
                  | do_loop
                  | unless_statement

if_statement    ::= 'if' expression 'then' EOL
                    statement*
                    ('elseif' expression 'then' EOL statement*)*
                    ('else' EOL statement*)?
                    'endif'

unless_statement ::= 'unless' expression 'then' EOL
                     statement*
                     'endif'

postfix_statement ::= simple_statement ('if' | 'unless') expression

for_statement   ::= 'for' 'each' iterator ('from' identifier)? ('in' source)? EOL
                    statement*
                    'next'

iterator        ::= 'file' | 'line' | 'word' | 'child'

do_loop         ::= 'do' ('while' | 'until')? expression? EOL
                    statement*
                    'loop' ('while' | 'until')? expression?

command         ::= input_cmd | output_cmd | read_cmd | write_cmd
                  | copy_cmd | skip_cmd | choose_cmd | shell_cmd
                  | sendkeys_cmd | foreground_cmd | wait_cmd
                  | increment_cmd | delete_cmd | error_cmd
                  | pause_cmd | status_cmd | refresh_cmd | reset_cmd
                  | 'again' | 'leave'

// String concatenation is implicit via whitespace
expression      ::= logical_or (logical_or)*

logical_or      ::= logical_and ('or' logical_and)*

logical_and     ::= equality ('and' equality)*

equality        ::= comparison (('=' | '<>') comparison)*

comparison      ::= additive (('<' | '>' | '<=' | '>=') additive)*

additive        ::= multiplicative (('+' | '-') multiplicative)*

multiplicative  ::= unary (('*' | '/') unary)*

unary           ::= 'not' unary | postfix

postfix         ::= primary method_call*

method_call     ::= identifier expression*
                  | 'matches' STRING
                  | 'beginsWith' expression
                  | 'contains' expression
                  | 'exceptLast' expression
                  | 'withAll' expression 'replacedBy' expression
                  | 'withFirst' expression 'replacedBy' expression

primary         ::= NUMBER | STRING | IDENTIFIER
                  | identifier '[' expression ']'
                  | identifier '@' identifier
                  | function_call
                  | '(' expression ')'

function_call   ::= IDENTIFIER '(' (expression (',' expression)*)? ')'
```

## Operator Precedence (Highest to Lowest)

1. Function calls, array/tree access `[]` `@`, parentheses
2. Method calls (postfix): `beginsWith`, `contains`, `matches`, `exceptLast`, etc.
3. Unary operators: `not`, `-`
4. Multiplicative: `*`, `/`
5. Additive: `+`, `-`
6. String concatenation: **implicit via whitespace**
7. Comparison: `<`, `>`, `<=`, `>=`
8. Equality: `=`, `<>`
9. Logical AND: `and`
10. Logical OR: `or`

## Special Syntax Notes

### String Literals
```frogbit
"normal string"
"`r`n"              // carriage return + newline
"`t"                // tab (possibly)
```

### Implicit Variables
- `line` - automatically set in `for each line` loops
- `filePath` - automatically set in `for each file` loops
- `found` - automatically set by `skip lines` and `copy lines` commands

### Postfix Conditionals
```frogbit
write "test" if condition
again if line = ""
leave unless found
error "message" unless condition
```

## Standard Library

### String Manipulation
- `atIndex(str, pos, len)` - Extract substring
- `indexOf(str, substr)` - Find position of substring
- `lastIndexOf(str, substr)` - Find last occurrence
- `beginsWith(str, prefix)` - Check if starts with
- `endsWith(str, suffix)` - Check if ends with
- `contains(str, substr)` - Check if contains
- `matches(str, pattern)` - Regex matching
- `replace(str, old, new)` - Replace first occurrence
- `replaceAll(str, old, new)` - Replace all occurrences
- `split(str, delimiter)` - Split into list
- `join(list, delimiter)` - Join list into string
- `trim(str)` - Remove leading/trailing whitespace
- `trimLeft(str)` - Remove leading whitespace
- `trimRight(str)` - Remove trailing whitespace
- `upperCase(str)` - Convert to uppercase
- `lowerCase(str)` - Convert to lowercase
- `capitalize(str)` - Capitalize first letter
- `length(str)` - Get string length
- `leftJustify(str, width, fill)` - Left-align in field
- `rightJustify(str, width, fill)` - Right-align in field
- `center(str, width, fill)` - Center in field
- `repeat(str, count)` - Repeat string n times

### File/Path Operations
- `fileExists(path)` - Check if file exists
- `dirExists(path)` - Check if directory exists
- `fileName(path)` - Extract filename
- `fileExt(path)` - Extract extension
- `fileDir(path)` - Extract directory
- `fileDrive(path)` - Extract drive (Windows)
- `combinePath(dir, file)` - Combine paths
- `changeExt(path, ext)` - Change file extension
- `absolutePath(path)` - Get absolute path
- `relativePath(from, to)` - Get relative path
- `fileSize(path)` - Get file size in bytes
- `fileDateTime(path)` - Get file modification time
- `fileCreate(path)` - Create empty file
- `fileDelete(path)` - Delete file
- `fileCopy(src, dst)` - Copy file
- `fileMove(src, dst)` - Move/rename file
- `dirCreate(path)` - Create directory
- `dirDelete(path)` - Delete directory
- `dirList(path, pattern)` - List files in directory

### Date/Time
- `now()` - Current date/time
- `today()` - Current date (midnight)
- `formatDateTime(dt, format)` - Format date/time
- `parseDateTime(str, format)` - Parse date/time
- `year(dt)`, `month(dt)`, `day(dt)` - Extract components
- `hour(dt)`, `minute(dt)`, `second(dt)` - Extract time components
- `addDays(dt, n)`, `addHours(dt, n)` - Date arithmetic
- `diffDays(dt1, dt2)` - Difference in days

### Math
- `abs(n)` - Absolute value
- `min(a, b)`, `max(a, b)` - Minimum/maximum
- `round(n)`, `floor(n)`, `ceil(n)` - Rounding
- `sqrt(n)`, `pow(base, exp)` - Power functions
- `random()` - Random number 0-1
- `randomInt(min, max)` - Random integer in range

### Lists
- `listCreate()` - Create empty list
- `listAdd(list, item)` - Add item to list
- `listRemove(list, index)` - Remove item at index
- `listGet(list, index)` - Get item at index
- `listSet(list, index, value)` - Set item at index
- `listSize(list)` - Get list size
- `listClear(list)` - Clear all items
- `listSort(list)` - Sort list
- `listReverse(list)` - Reverse list
- `listContains(list, item)` - Check if contains item

### Tree/Registry Operations
- `treeGet(tree, key)` - Get value
- `treeSet(tree, key, value)` - Set value
- `treeDelete(tree, key)` - Delete key
- `treeExists(tree, key)` - Check if key exists
- `treeKeys(tree, key)` - Get child keys
- `treeHasChildren(tree, key)` - Check for children
- `treeDeleteChildren(tree, key)` - Delete all children

### Dialog Boxes
- `messageBox(text, title, buttons)` - Show message box
- `inputBox(prompt, title, default)` - Get user input
- `confirmBox(text, title)` - Yes/No confirmation
- `openFileDialog(filter, title)` - File open dialog
- `saveFileDialog(filter, title, defaultExt)` - File save dialog
- `folderDialog(title)` - Folder selection dialog
- `listDialog(items, title)` - List selection dialog

### System
- `execute(command, args, wait)` - Execute external program
- `sendKeys(keys)` - Send keyboard input
- `setForeground(title)` - Bring window to front
- `waitForWindow(title, timeout)` - Wait for window
- `getEnv(name)` - Get environment variable
- `setEnv(name, value)` - Set environment variable
- `sleep(milliseconds)` - Pause execution
- `exit(code)` - Exit program

## Error Handling

### Runtime Errors
```frogbit
# Automatic error handling
input "nonexistent.txt"  # Raises ERROR_NOFILE

# Manual error handling
if not fileExists("data.txt")
    error "File not found: data.txt"
endif

# Trap errors
set trapCancel = true
choose input "*.txt"
if chosenFile = ""
    # User cancelled
    exit 0
endif
```

### Error Types
- `ERROR_NOFILE` - File not found
- `ERROR_NOACCESS` - Access denied
- `ERROR_DISKFULL` - Disk full
- `ERROR_SYNTAX` - Syntax error
- `ERROR_TYPE` - Type mismatch
- `ERROR_RANGE` - Index out of range
- `ERROR_CANCELLED` - User cancelled operation

## Recipes and Common Patterns

### Recipe 1: CSV Processing
```frogbit
# Convert CSV to fixed-width format
input "data.csv"
output "data.txt"

for each line in input
    set fields = split(line, ",")
    set output_line = ""
    set output_line = output_line & leftJustify(fields[0], 20)
    set output_line = output_line & leftJustify(fields[1], 15)
    set output_line = output_line & rightJustify(fields[2], 10)
    write output_line
next
```

### Recipe 2: Log File Analysis
```frogbit
# Count error types in log file
input "application.log"

set errors = treeCreate()

for each line in input
    if line contains "ERROR"
        # Extract error type
        set errorType = line atIndex (indexOf(line, "ERROR") + 7), 30
        set errorType = trim(errorType)

        # Count occurrences
        if treeExists(errors, errorType)
            set count = treeGet(errors, errorType)
            set count = count + 1
        else
            set count = 1
        endif
        treeSet(errors, errorType, count)
    endif
next

# Output results
output "error_summary.txt"
for each child in errors
    write child & ": " & treeGet(errors, child)
next
```

### Recipe 3: Batch File Renaming
```frogbit
# Rename files with date prefix
for each file in "*.jpg" withSubDirs
    set dt = fileDateTimeOf(file)
    set datePrefix = formatDateTime(dt, "yyyy-MM-dd")
    set newName = datePrefix & "_" & fileName(file)
    set newPath = combinePath(fileDir(file), newName)

    status "Renaming " & file & " to " & newName
    fileMove(file, newPath)
next

status "Complete!"
```

## Implementation Roadmap

### Phase 1: Core Language (Weeks 1-4)
- [ ] Lexer/Tokenizer
- [ ] Parser (AST generation)
- [ ] Basic interpreter
- [ ] String operations
- [ ] Variables and expressions
- [ ] Control flow (if/for/do)
- [ ] File I/O (input/output/read/write)
- [ ] Unit tests for language core

### Phase 2: Standard Library (Weeks 5-6)
- [ ] String manipulation functions
- [ ] File/path operations
- [ ] Date/time functions
- [ ] Math functions
- [ ] List operations
- [ ] Tree/registry operations

### Phase 3: Basic IDE (Weeks 7-10)
- [ ] Code editor with syntax highlighting
- [ ] Project management
- [ ] Run/execute programs
- [ ] Output console
- [ ] Basic error display
- [ ] File open/save dialogs

### Phase 4: Debugger (Weeks 11-13)
- [ ] Breakpoint support
- [ ] Step execution (over/into/out)
- [ ] Variable watches
- [ ] Call stack display
- [ ] Auto-step mode
- [ ] Variable tooltips

### Phase 5: Advanced Features (Weeks 14-16)
- [ ] Dialog boxes (message/input/file selection)
- [ ] System integration (shell execute, sendkeys)
- [ ] Tree variables with persistence
- [ ] Project wizard templates
- [ ] Code completion
- [ ] Profiler

### Phase 6: Polish & Distribution (Weeks 17-20)
- [ ] Help system
- [ ] Example programs/recipes
- [ ] Standalone executable builder
- [ ] Installer/packaging
- [ ] Documentation
- [ ] Website/landing page
- [ ] Beta testing

## Technology Recommendations

### Recommended Stack
**Language Runtime**: **Rust**
- Memory safety without garbage collection
- Excellent performance
- Great tooling (cargo, clippy)
- Cross-platform support
- Strong type system prevents bugs

**IDE Framework**: **Tauri**
- Lightweight (uses system webview)
- Rust backend + web frontend
- Smaller binaries than Electron
- Better security model
- Native system integration

**Frontend**: **React + TypeScript**
- Large ecosystem
- Excellent tooling
- Type safety
- Component reusability

**Editor**: **Monaco Editor**
- Same editor as VS Code
- Excellent syntax highlighting
- Built-in diff viewer
- Minimap, find/replace
- Easy to extend

**Parser Generator**: **Tree-sitter** or **pest**
- Tree-sitter: Incremental parsing, syntax highlighting
- pest: Rust-native PEG parser, easier to learn

### Alternative Stack (Simpler)
**Language Runtime**: **Python**
- Faster development
- Easier to learn
- Rich standard library
- Good for prototyping

**IDE Framework**: **Electron + Python backend**
- Electron for UI
- Python subprocess for execution
- JSON-RPC for communication

## Differences from Original Frogbit

### Improvements
1. **Cross-platform**: Windows, macOS, Linux (original: Windows only)
2. **Modern UI**: Contemporary look and feel
3. **Unicode support**: Full UTF-8 support (original: ASCII/ANSI)
4. **Better error messages**: Detailed error reporting with suggestions
5. **Code completion**: IntelliSense-style auto-completion
6. **Git integration**: Version control support
7. **Extensions**: Plugin system for custom functions
8. **Cloud sync**: Optional cloud storage for projects
9. **Regex support**: Modern regex engine
10. **JSON/XML support**: Parse and generate structured data

### Preserved Features
1. **Simplicity**: Easy-to-learn syntax
2. **Specialization**: Focus on text/file processing
3. **Integrated debugger**: Visual debugging with watches
4. **Project wizard**: Templates for common tasks
5. **Standalone executables**: Deploy without IDE
6. **Interactive dialogs**: Built-in UI for user interaction

### Removed Features
1. **Windows-specific**: Registry access (replaced with tree variables)
2. **Sendkeys**: May be limited on non-Windows platforms
3. **DDE/OLE**: Obsolete Windows technologies

## Success Metrics

### User Adoption
- 1,000 downloads in first 3 months
- 100 active users creating projects
- 10 community-contributed examples

### Technical Quality
- 90%+ test coverage
- < 100ms startup time
- < 50MB memory usage for typical projects
- Zero critical bugs in production

### Community
- Active GitHub repository
- Documentation with 50+ examples
- Tutorial videos
- User forum or Discord server

## Licensing

### Recommended License
**MIT License** or **Apache 2.0**
- Permissive open source
- Allows commercial use
- Encourages adoption and contributions

### Dual Licensing Option
- **Open Source**: Free for personal/educational use
- **Commercial**: Paid license for business use with support

## Marketing & Distribution

### Target Audience
1. **Data analysts**: Processing reports and logs
2. **System administrators**: Automating file operations
3. **QA testers**: Test data generation and validation
4. **Students**: Learning programming with practical tasks
5. **Hobbyists**: Personal automation projects

### Distribution Channels
1. **GitHub**: Source code and releases
2. **Website**: frogbit.dev or similar
3. **Package managers**: Homebrew, Chocolatey, apt
4. **Microsoft Store / Mac App Store**: Optional
5. **Social media**: Twitter, Reddit (r/programming)

### Marketing Messages
- "Text processing made simple"
- "The IDE for file automation"
- "From spreadsheet to script in minutes"
- "Debugging that makes sense"
- "No boilerplate, just results"

## Conclusion

Frogbit Modern reimagines a classic text processing tool for the modern era. By preserving the simplicity and focus that made the original valuable while adding contemporary features and cross-platform support, we can create a tool that serves a real need in today's development landscape.

The combination of a domain-specific language optimized for text processing with an integrated development environment that makes debugging visual and intuitive creates a unique offering in a market dominated by general-purpose languages and text editors.

With a phased implementation approach and clear success metrics, this project can grow from a nostalgic recreation into a genuinely useful tool for modern developers and power users.


