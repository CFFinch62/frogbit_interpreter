# Frogbit Implementation Roadmap

This document tracks the implementation progress of the modern Frogbit interpreter based on PsIDE.

## Phase 1: Core Language Foundation (Weeks 1-2)

### Week 1: Lexer Modifications
- [x] **Task 1.1**: Update token types for Frogbit ✅ COMPLETE
  - [x] Remove: `DECLARE`, `PROCEDURE`, `FUNCTION`, `RETURNS`, type keywords
  - [x] Add: `set`, `matches`, `to`, `from`, `where`, `each`, `unless`
  - [x] Add: `input`, `output`, `read`, `write`, `copy`, `skip`
  - [x] Add: `shell`, `sendkeys`, `wait`, `choose`, `get`
  - [x] Add special characters: `@` (tree access), `~` (pattern capture), `|` (delimiter)
  - [x] Remove `&` concatenation operator (Frogbit uses space concatenation)
  - [x] Update comparison operators: `=` for equality, `<>` for not-equal
  - [x] Make keywords case-insensitive
  - [x] Remove REM comment handling (Frogbit uses `//`)
  - [x] Created comprehensive test suite (test_lexer_frogbit.py)

- [x] **Task 1.2**: Implement space-based string concatenation ✅ COMPLETE
  - [x] Detect adjacent string literals and identifiers in parser
  - [x] Create implicit CONCAT nodes for adjacent terms
  - [x] Handle mixed expressions: `"Hello " name "!"`
  - [x] Support all types: strings, numbers, identifiers
  - [x] Modified `arith_expr()` to detect concatenatable tokens
  - [x] Added `_can_start_concat()` helper method
  - [x] Removed all references to `TokenType.SEP`, `TokenType.NONE`, `TokenType.EE`, `TokenType.CONCAT`
  - [x] Updated parser to use `TokenType.EOF` instead of `NONE`
  - [x] Added tests for space concatenation

- [x] **Task 1.3**: Update keyword list ✅ COMPLETE (done in 1.1)
  - [x] Make keywords case-insensitive (Frogbit uses lowercase)
  - [x] Remove pseudocode-specific keywords
  - [x] Add Frogbit-specific keywords

### Week 2: Parser Foundation
- [x] **Task 2.1**: Remove type system ✅ COMPLETE
  - [x] Remove `declare_expr()` method
  - [x] Remove `constant_expr()` method
  - [x] Remove DECLARE and CONSTANT keyword handling in `expr()`
  - [x] Remove type annotations from function parameters
  - [x] Remove RETURNS clause from function definitions
  - [x] All tests still passing

- [x] **Task 2.2**: Update assignment syntax ✅ COMPLETE
  - [x] Require `set` keyword for assignments
  - [x] Support: `set x = value`
  - [x] Support: `set array[index] = value`
  - [x] Support: `increment x`, `decrement x`
  - [x] Removed old-style assignments (x = value now parsed as comparison)
  - [x] Added `set_expr()`, `increment_expr()`, `decrement_expr()` methods

- [x] **Task 2.3**: Add postfix conditionals ✅ COMPLETE
  - [x] Parse: `statement if condition`
  - [x] Parse: `statement unless condition`
  - [x] Parse: `again if condition`, `leave if condition`
  - [x] Added AGAIN and LEAVE node types
  - [x] Added `again_expr()` and `leave_expr()` methods
  - [x] Modified `expr()` to support postfix conditionals
  - [x] Postfix conditionals work with SET, INCREMENT, DECREMENT, AGAIN, LEAVE

- [x] **Task 2.4**: Add pattern matching support ✅ COMPLETE
  - [x] `matches` keyword ✅ (already added in lexer)
  - [x] Parse `matches` operator in expressions
  - [x] Parse `~(varname)` capture syntax in pattern strings
  - [x] Create AST nodes for pattern matching (NodeType.MATCHES)
  - [x] Removed 'LINE' from keywords (it's an implicit variable, not a keyword)
  - [x] Pattern strings with captures are correctly parsed
  - Note: Actual pattern matching execution will be implemented in Phase 3 (interpreter work)

- [x] **Task 2.5**: Remove function/procedure support ✅ COMPLETE
  - [x] Remove `def_expr()` method (handled both FUNCTION and PROCEDURE)
  - [x] Remove `return_expr()` method
  - [x] Remove `call_expr()` method
  - [x] Remove FUNCTION, PROCEDURE, RETURN, and CALL keyword handling in `expr()`
  - [x] All tests still passing

## Phase 2: File I/O System (Weeks 3-4)

### Week 3: Stream Management
- [x] **Task 3.1**: Create `streams.py` module ✅ COMPLETE
  - [x] `Stream` class for file handles
  - [x] `StreamManager` for named streams
  - [x] Support for implicit streams (default input/output)
  - [x] Support for named streams: `input "file.txt" to streamName`
  - [x] Support for in-memory streams (for buffering)
  - [x] `write_stream_to_file()` for: `output "file.txt" from streamName`
  - [x] All stream tests passing

- [x] **Task 3.2**: Implement basic file commands ✅ COMPLETE
  - [x] Added FILE_INPUT, FILE_OUTPUT, FILE_READ, FILE_WRITE AST nodes
  - [x] `input` command parsing: `input "file.txt"` and `input "file.txt" to streamName`
  - [x] `output` command parsing: `output "file.txt"`, `output "file.txt" from streamName`, `output "file.txt" append`
  - [x] `read` command parsing: `read` and `read from streamName`
  - [x] `write` command parsing: `write`, `write "text"`, `write to streamName`, `write value to streamName`
  - [x] All parsing tests passing
  
- [x] **Task 3.3**: Add implicit variables ✅ COMPLETE
  - [x] `line` variable initialized and auto-set by READ command
  - [x] `filePath` variable initialized (will be auto-set in `for each file` loops - Task 4.4)
  - [x] `found` variable initialized (will be auto-set by `skip lines` / `copy lines` - Task 4.2)
  - [x] Added StreamManager to Interpreter
  - [x] Implemented visit_file_input, visit_file_output, visit_file_read, visit_file_write
  - [x] Auto-close streams when program finishes
  - [x] Auto-create named output streams on first write
  - [x] All file I/O tests passing

### Week 4: Advanced File Operations
- [x] **Task 4.1**: Implement `for each line` ✅
  - [x] Parse: `for each line`
  - [x] Parse: `for each line from streamName`
  - [x] Auto-set `line` variable
  - [x] Handle `next` terminator
  - [x] Added `LINE` to keywords (dual-purpose: keyword and implicit variable)
  - [x] Added special handling in `atom()` and `_can_start_concat()` for LINE
  - [x] Implemented `for_each_line_expr()` parser method
  - [x] Implemented `visit_for_each_line()` interpreter method

- [x] **Task 4.2**: Implement `for each file` ✅
  - [x] Parse: `for each file "pattern"`
  - [x] Parse: `for each file "pattern" in directory`
  - [x] Auto-set `filePath` variable
  - [x] Support wildcards (using Python's glob module)
  - [x] Implemented `for_each_file_expr()` parser method
  - [x] Implemented `visit_for_each_file()` interpreter method

- [x] **Task 4.3**: Implement `copy lines` and `skip lines` ✅
  - [x] Parse: `copy lines [from stream] [to stream] where/until condition`
  - [x] Parse: `skip lines [from stream] until condition`
  - [x] Set `found` variable
  - [x] Implemented `copy_lines_expr()` and `skip_lines_expr()` parser methods
  - [x] Implemented `visit_copy_lines()` and `visit_skip_lines()` interpreter methods
  - [ ] Support `someLeft`, `noneLeft` checks (deferred - not in examples)
  - [ ] Support in-place file modification (deferred - needs more design)

## Phase 3: Pattern Matching (Weeks 5-6)

### Week 5: Pattern Matching Engine
- [x] **Task 5.1**: Create `pattern_matcher.py` module ✅
  - [x] Convert Frogbit patterns to regex
  - [x] Handle `~(varname)` capture syntax
  - [x] Return captured variables as dict
  - [x] Implemented `PatternMatcher.frogbit_to_regex()` and `PatternMatcher.match()`

- [x] **Task 5.2**: Implement `matches` operator ✅
  - [x] Parse: `if line matches "pattern" then` (already implemented in parser)
  - [x] Execute pattern matching via `visit_matches()`
  - [x] Auto-create captured variables in current scope
  - [x] Support literal strings and patterns
  - [x] Fixed lexer to generate newline tokens (was skipping them)
  - [x] Fixed postfix conditional logic to not apply across newlines

- [x] **Task 5.3**: Test pattern matching ✅
  - [x] Test simple patterns (`[~(section)]`)
  - [x] Test multiple captures (`~(variable)=~(value)`)
  - [x] Test non-matching patterns

### Week 6: Method-Style Syntax
- [x] **Task 6.1**: Implement method-style parsing ✅
  - [x] Parse postfix methods: `str beginsWith "prefix"`, `str contains "substring"`
  - [x] Parse postfix methods: `str exceptLast n`, `str withAll "old" replacedBy "new"`
  - [x] Parse prefix methods: `trim str`, `lastWord str`
  - [x] Added METHOD_CALL node type
  - [x] Implemented `method_call_expr()` parser method

- [x] **Task 6.2**: Implement string methods ✅
  - [x] `beginsWith(str, prefix)` → boolean
  - [x] `contains(str, substring)` → boolean
  - [x] `exceptLast(str, n)` → string
  - [x] `exceptFirst(str, n)` → string
  - [x] `withAll(str, old, new)` → string (replace all)
  - [x] `withFirst(str, old, new)` → string (replace first)
  - [x] `trim(str)` → string
  - [x] `lastWord(str)` → string
  - [x] `firstWord(str)` → string

- [x] **Task 6.3**: Implement file/path methods ✅
  - [x] `fileExists(path)` → boolean
  - [x] `directoryOf(path)` → string
  - [x] `nameOf(path)` → string
  - [x] `extensionOf(path)` → string

## Phase 4: Advanced Features (Weeks 7-8)

### Week 7: Data Structures
- [ ] **Task 7.1**: Implement tree access
  - [ ] Parse: `tree@key`
  - [ ] Parse: `tree.key.subkey`
  - [ ] Support nested access
  - [ ] Auto-create tree nodes
  
- [ ] **Task 7.2**: Update array support
  - [ ] Remove array declarations
  - [ ] Support dynamic arrays: `arr[index]`
  - [ ] Auto-grow arrays as needed
  
- [ ] **Task 7.3**: Implement loop control
  - [ ] `again` - continue loop
  - [ ] `leave` - break loop
  - [ ] `again if condition`
  - [ ] `leave if condition`

### Week 8: User Interaction & System Commands
- [ ] **Task 8.1**: Implement dialog commands
  - [ ] `choose file prompt "Select file" into var`
  - [ ] `choose directory prompt "Select dir" into var`
  - [ ] `choose item from list prompt "Pick" into var`
  - [ ] `get input line prompt "Enter:" into var`
  
- [ ] **Task 8.2**: Implement system commands
  - [ ] `shell execute "command"`
  - [ ] `shell execute "command" wait`
  - [ ] `sendkeys "keystrokes"` (basic implementation)
  
- [ ] **Task 8.3**: Implement wait commands
  - [ ] `wait for "window title"`
  - [ ] `wait for key "hotkey" minimised` (froglet mode)
  - [ ] `pause milliseconds n`

## Phase 5: IDE Integration (Weeks 9-10)

### Week 9: Syntax Highlighting & Editor
- [ ] **Task 9.1**: Update syntax highlighter
  - [ ] Frogbit keywords (lowercase)
  - [ ] Pattern capture syntax `~(var)`
  - [ ] String concatenation highlighting
  - [ ] Comment style (`//` only)
  
- [ ] **Task 9.2**: Update code editor
  - [ ] Auto-indent for Frogbit
  - [ ] Code completion for Frogbit keywords
  - [ ] Snippet templates for common patterns
  
- [ ] **Task 9.3**: File associations
  - [ ] `.fb` file extension
  - [ ] `.FB` file extension (case-insensitive)
  - [ ] Frogbit file icon

### Week 10: IDE Features
- [ ] **Task 10.1**: Create stream viewer panel
  - [ ] Show active input streams
  - [ ] Show active output streams
  - [ ] Display current line numbers
  - [ ] Show EOF status
  
- [ ] **Task 10.2**: Create pattern tester tool
  - [ ] Input: pattern and test string
  - [ ] Output: match result and captures
  - [ ] Live preview as you type
  
- [ ] **Task 10.3**: Update project templates
  - [ ] "File Processor" template
  - [ ] "Data Extractor" template
  - [ ] "Froglet" template
  - [ ] "Report Generator" template

## Phase 6: Testing & Polish (Weeks 11-12)

### Week 11: Example Migration & Testing
- [ ] **Task 11.1**: Port original examples
  - [ ] Test all examples from `frogbit_info/examples/`
  - [ ] Fix any compatibility issues
  - [ ] Document any differences
  
- [ ] **Task 11.2**: Create test suite
  - [ ] Unit tests for lexer
  - [ ] Unit tests for parser
  - [ ] Integration tests for interpreter
  - [ ] End-to-end tests with example programs
  
- [ ] **Task 11.3**: Performance testing
  - [ ] Test with large files (1MB+)
  - [ ] Test with many files (100+)
  - [ ] Optimize bottlenecks

### Week 12: Documentation & Distribution
- [ ] **Task 12.1**: User documentation
  - [ ] Getting started guide
  - [ ] Language reference
  - [ ] IDE user manual
  - [ ] Tutorial series
  
- [ ] **Task 12.2**: Developer documentation
  - [ ] Architecture overview
  - [ ] API documentation
  - [ ] Contributing guide
  
- [ ] **Task 12.3**: Distribution
  - [ ] PyInstaller configuration
  - [ ] Build scripts for Windows/Mac/Linux
  - [ ] Installation packages
  - [ ] GitHub release

## Current Status

**Phase**: 0 - Setup Complete ✅
**Next Task**: Task 1.1 - Update token types for Frogbit

## Notes

- Test each feature incrementally
- Commit frequently with clear messages
- Update this roadmap as we progress

