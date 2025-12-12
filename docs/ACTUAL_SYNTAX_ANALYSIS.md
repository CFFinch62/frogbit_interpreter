# Actual Frogbit Syntax Analysis

Based on real code examples from Frogbit V1.01 (August 1997)

## Key Syntax Discoveries

### 1. Comments
```frogbit
// This is a comment (C++ style, not # as I initially thought)
```

### 2. Conditionals - Multiple Styles

#### Style 1: then/endif
```frogbit
if condition then
    statements
endif
```

#### Style 2: Postfix if
```frogbit
statement if condition
error "message" if condition
again if condition
leave unless condition
```

#### Style 3: if/elseif/else/endif
```frogbit
if condition then
    statements
elseif condition then
    statements
else
    statements
endif
```

### 3. Loops

#### do/loop (not do..loop)
```frogbit
do
    statements
loop

do while condition
    statements
loop

do until condition
    statements
loop
```

#### for each
```frogbit
for each line
    statements
next

for each line from data
    statements
next

for each file "*.txt" in directory
    statements
next
```

### 4. String Concatenation
Uses **space** for concatenation, not `&`:
```frogbit
write "Hello " name "!"
set message = "Count is " count
```

### 5. Pattern Matching with ~()

The `matches` operator uses `~(varname)` for capture groups:
```frogbit
if line matches "Total for ~(town), ~(month) ~(year): ~(total)" then
    write town ": " total
endif

// Extract from delimited text
do while rest matches " ~(year)|~(rest)"
    write year to years
loop
```

### 6. File I/O - Named Streams

Files can be assigned to named variables:
```frogbit
input "file.txt" to data
output "out.txt" from report

for each line from data
    write to report
next
```

### 7. Copy/Skip Lines - Extended Syntax

```frogbit
copy lines from data to report
copy lines from data to report where condition
copy lines from data to report until condition
copy lines until condition
skip lines until condition
skip lines from data until condition
```

### 8. Control Flow Keywords

```frogbit
leave           # exit loop
leave if condition
leave unless condition
again           # continue to next iteration
again if condition
found           # boolean set by skip/copy operations
```

### 9. Built-in Variables

```frogbit
line            # current line in for each line
filePath        # full path of current file in for each file
fileOf          # function to extract filename
windowsDir      # windows directory path
clipboard       # clipboard content
selectedText    # selected text (froglets)
beforeSelectedText
afterSelectedText
hotkey          # which hotkey was pressed
arg 1           # command line argument
```

### 10. File Existence Check

```frogbit
unless fileExists noteFile then
    set output=""
    output noteFile
endif
```

### 11. Tree/Array Syntax

```frogbit
set memory[n] = selectedText
set selectedText = memory[n]

# Tree access with @
set defn = defs@w
```

### 12. String Functions

```frogbit
trim line
lastWord txt
txt exceptLast w
defn withAll "~" replacedBy "`r`n"
line beginsWith "prefix"
line contains "text"
```

### 13. Special String Literals

```frogbit
"`r`n"          # carriage return + newline
asLines "a|b|c" # convert pipe-delimited to lines
```

### 14. Comparison Operators

```frogbit
=               # equality (not ==)
<>              # not equal (not !=)
```

### 15. File Operations

```frogbit
input "file.txt"
input "file.txt" to varname
output "file.txt"
output "file.txt" from varname
read            # read next line into 'line'
write           # write current line
write "text"
write to varname
write value to varname
```

### 16. Status and Control

```frogbit
status "message"        # update status bar
refresh                 # refresh display
```

### 17. Froglet-Specific

```frogbit
wait for key "ctrl+shift+C" minimised
choose menu item from choices atMousePointer trapCancel
shell execute file nowait
sendkeys keys
```

### 18. Loop Conditions

```frogbit
someLeft input      # true if input has more data
noneLeft input      # true if input is exhausted
```

### 19. Write Variations

```frogbit
write                   # write current line
write "text"            # write literal
write var1 var2 var3    # concatenate and write
write to stream         # write to named stream
write value to stream   # write value to named stream
```

### 20. Unless Keyword

```frogbit
unless condition then
    statements
endif

statement unless condition
```

## Complete Syntax Examples

### Example 1: Simple File Processing
```frogbit
// Remove blank lines
input "data.in"

for each line
    if line<>"" then
        write
    endif
next
```

### Example 2: Pattern Extraction
```frogbit
input "report.txt"

for each line
    if line matches "Total for ~(town), ~(month) ~(year): ~(total)" then
        write town ": " total " (" month " " year ")"
    endif
next
```

### Example 3: Multi-file Processing
```frogbit
for each file "*.txt" in windowsDir
    input filePath
    skip lines until line<>""
    write filePath ": " line
next
```

### Example 4: Named Streams
```frogbit
input "data.in" to data
copy lines from data to report where not (line beginsWith "--")
output "data.out" from report
```

### Example 5: Froglet (Hotkey App)
```frogbit
do
    wait for key "ctrl+shift+C" minimised
    set clipboard = clipboard selectedText
loop
```

