# Frogbit Testing Log

## Testing Session: Legacy Files and Basic Tests
**Date:** 2025-11-25
**Goal:** Test all example legacy files and basic test files, fix issues as needed

---

## Test Plan

### Phase 1: Basic Tests (basic-tests project)
1. ✅ file_io_demo.fb - Basic file I/O with data directory
2. ✅ simple_dialog_test.fb - Dialog commands (GET INPUT LINE, CHOOSE BUTTON)
3. ✅ phase2_simple_test.fb - Phase 2 features (SHELL EXECUTE, SENDKEYS, dialogs)
4. ✅ phase2_demo.fb - Full Phase 2 demo
5. ✅ test_again_debug.fb - AGAIN statement debugging

### Phase 2: Legacy Examples (examples project)
1. ⏳ matching/matching.FB - Pattern matching with .INI file
2. ⏳ freq/freq.fb - Complex pattern matching with SAS output
3. ⏳ inifind/inifind.FB - INI file searching
4. ⏳ report/Make Csv.FB - CSV generation
5. ⏳ report/Make Csv High.FB - High-level CSV generation
6. ⏳ froglets/* - Various froglet examples
7. ⏳ recipes/* - Recipe examples
8. ⏳ commands/* - Command examples

---

## Test Results

### Test 1: file_io_demo.fb ✅ PASSED
**Status:** COMPLETE
**Description:** Basic file I/O with automatic data directory resolution
**Input Files:** data/sample_input.txt
**Expected Output:** data/output.txt with numbered lines

**Actual Results:**
- ✅ Input file appears in left preview pane
- ✅ Output file appears in right preview pane with correct numbered lines
- ✅ No errors in error console
- ✅ Files created in correct location (data/ folder)

**Issues Found:** Issue #1 (see below)

---

### Test 2: simple_dialog_test.fb ✅ PASSED
**Status:** COMPLETE
**Description:** Tests Frogbit dialog commands (GET INPUT LINE, CHOOSE BUTTON)
**Input Files:** None
**Expected Output:** data/dialog_test_output.txt

**Actual Results:**
- ✅ Dialog appeared for name input
- ✅ Dialog appeared with OK button
- ✅ Output file appears in right preview pane
- ✅ Output file contains entered name and "Dialog test finished!"
- ✅ No errors

---

### Test 3: phase2_simple_test.fb ✅ PASSED (after fixes)
**Status:** COMPLETE
**Description:** Tests Phase 2 features (SHELL EXECUTE, SENDKEYS, dialogs)
**Input Files:** None
**Expected Output:** data/phase2_test_results.txt

**Initial Issues Found:**
- ❌ Shell execute commands ran in wrong directory (frogbit_interpreter/ instead of data/)
- ❌ Shell execute stdout/stderr not displayed in error console

**Fixes Applied:**
- ✅ Fixed SHELL EXECUTE to use project's data/ directory as working directory
- ✅ Added stdout/stderr capture and display in error/message console
- ✅ Shell commands now create files in correct location
- ✅ Shell command output now visible in error console

**Final Results (after fixes):**
- ✅ Shell execute commands run successfully (echo, touch, sleep)
- ✅ Echo output "Hello from Frogbit!" appears in error console
- ✅ Touch creates `test_created_file.txt` in correct location (data/ folder)
- ✅ Sendkeys executed (showed "[SENDKEYS (limited): would send '...']" message)
- ✅ Dialog appeared for name input
- ✅ Dialog appeared for button choice
- ✅ Output file appears in right preview pane
- ✅ Output file contains all test results with checkmarks
- ✅ No errors

**Notes:** SENDKEYS shows limitation message which is expected behavior for the basic implementation

---

### Test 4: phase2_demo.fb ✅ PASSED (after fixes)
**Status:** COMPLETE
**Description:** Full Phase 2 demo with all dialog types and system commands
**Input Files:** User will select a file via dialog
**Expected Output:** data/demo_output.txt

**Initial Issues Found:**
- ❌ Error: "INPUT requires a filename string" when using variable as filename

**Fixes Applied:**
- ✅ Updated parser's `input_expr()` to accept expressions (variables or string literals) instead of only STRING tokens
- ✅ Updated parser's `output_expr()` to accept expressions (variables or string literals) instead of only STRING tokens
- ✅ Updated interpreter's `visit_file_input()` to properly extract string values from variables
- ✅ Updated interpreter's `visit_file_output()` to properly extract string values from variables

**Final Results (after fixes):**
- ✅ GET INPUT LINE dialog works (name entry)
- ✅ CHOOSE LIST dialog works (color selection)
- ✅ CHOOSE BUTTON dialog works (Continue/Skip choice)
- ✅ CHOOSE INPUT dialog works (file selection)
- ✅ INPUT command accepts variable filename (`input chosenFile to selectedFile`)
- ✅ File reading works correctly with selected file
- ✅ Echo command output appears in error console: "=== Frogbit Phase 2 Feature Demo ==="
- ✅ Shell execute `ls -la` output appears in error console (full directory listing)
- ✅ SENDKEYS message appears: "[SENDKEYS (limited): would send '...']"
- ✅ Output file contains all user interactions and results
- ✅ No errors

**Expected Behavior:**
- User enters name
- User selects favorite color from list
- User chooses to continue or skip file selection
- If continue: user selects a file, first 5 lines are displayed
- User chooses whether to save output
- Output file contains all interaction results

---

### Test 5: test_again_debug.fb ✅ PASSED
**Status:** COMPLETE
**Description:** Tests `again` (continue) statement in for loops
**Input Files:** None
**Expected Output:** data/out.txt

**Expected Behavior:**
- Loop from 1 to 6
- For even numbers (2, 4, 6): write "skipping" and continue to next iteration
- For odd numbers (1, 3, 5): write the number
- "before check" appears for every iteration

**Results:**
- ✅ Output file `out.txt` appears in right preview pane
- ✅ "before check" appears 6 times (once per iteration)
- ✅ "skipping" appears 3 times (for i=2, 4, 6)
- ✅ Odd numbers (1, 3, 5) are written correctly
- ✅ `again` statement works correctly (skips rest of loop body)
- ✅ No errors

---

### Test 6: matching.FB ✅ PASSED
**Status:** COMPLETE
**Description:** Tests pattern matching with `matches` operator, capture groups `~(varname)`, ELSEIF chains, ERROR command, and REFRESH command
**Input Files:** data/example.ini
**Expected Output:** Console output (no output file)

**Expected Behavior:**
- Parse INI file with sections `[section]` and key=value pairs
- Extract section names using pattern `[~(section)]`
- Extract variable and value using pattern `~(variable)=~(value)`
- Display error if setting found before first section name
- Output parsed entries in format `section:variable:value` to console

**Results:**
- ✅ Pattern matching works with `~(varname)` capture syntax
- ✅ Variables auto-created from captures (section, variable, value)
- ✅ ELSEIF chains work correctly
- ✅ ERROR command with postfix conditionals works (`error "msg" if condition`)
- ✅ REFRESH command works (no-op in modern implementation)
- ✅ WRITE without output file writes to error/message console
- ✅ Output appears in console showing parsed INI entries
- ✅ Keywords (VALUE, VARIABLE) can be used as variable names
- ✅ Multi-encoding support handles legacy Windows files

**Issues Fixed:**
1. Added ELSEIF/ELSIF support to parser
2. Added multi-encoding support (UTF-8, CP1252, Latin-1, ISO-8859-1)
3. Added ERROR command support (parser + interpreter)
4. Fixed postfix conditionals on ERROR statements
5. Allowed keywords (VALUE, VARIABLE, KEY, FILE, CHILDREN, WORD) as variable names
6. Added REFRESH command support (no-op)
7. Fixed WRITE to output to console when no output file is open

---

## Phase 2: Legacy Example Files

**Status:** ⏳ IN PROGRESS

**Completed Tests:** 6/6 basic tests passed

**Next Steps:**
- Continue testing legacy example files from `projects/examples/src/`
- Test files in: freq/, inifind/, froglets/, report/, recipes/

---

## Issues Found

### Issue #1: File Preview Panes Not Loading Files
**Root Cause:** The `_code_needs_input()` method was checking for the `INPUT` keyword and routing all code with `INPUT` statements to interactive mode. However, in Frogbit, `INPUT` is used for file I/O (e.g., `input "filename.txt"`), not user input dialogs. This caused file I/O code to be executed in interactive mode (via QProcess), which doesn't support the GUI callbacks for file preview loading.

**Impact:** Input and output files were created correctly, but the preview panes remained empty.

**Fix Applied:** Removed the interactive mode routing logic. Frogbit doesn't have user input dialogs like PsIDE, so all code should run in normal (non-interactive) mode. Modified `run_code()` to always use `run_normal_code()`.

**Files Modified:**
- `frogbit_interpreter/pseudocode_interpreter/gui/main_window.py` - Removed `_code_needs_input()` check and interactive mode routing

**Status:** ✅ FIXED

---

### Issue #2: SHELL EXECUTE Working Directory
**Root Cause:** The `visit_shell_execute()` method in the interpreter was not setting a working directory for subprocess calls, so shell commands ran in the default working directory (frogbit_interpreter/) instead of the project's data/ folder.

**Impact:** Files created by shell commands (e.g., `touch test.txt`) were created in the wrong location.

**Fix Applied:** Modified `visit_shell_execute()` to use `self.stream_manager.data_dir` as the working directory (`cwd` parameter) for subprocess calls.

**Files Modified:**
- `frogbit_interpreter/pseudocode_interpreter/core/interpreter.py` - Added `cwd` parameter to subprocess.run() and subprocess.Popen()

**Status:** ✅ FIXED

---

### Issue #3: SHELL EXECUTE Output Not Displayed
**Root Cause:** The `visit_shell_execute()` method was using `print()` to output stdout/stderr, but the GUI's `run_normal_code()` method wasn't capturing stdout/stderr - it only displayed `self.interpreter.output_text`.

**Impact:** Shell command output (like `echo "Hello"`) was not visible in the error/message console.

**Fix Applied:**
1. Added stdout/stderr redirection in `run_normal_code()` using `io.StringIO()`
2. Captured all stdout/stderr during code execution
3. Displayed captured output in error console in the finally block

**Files Modified:**
- `frogbit_interpreter/pseudocode_interpreter/gui/main_window.py` - Added stdout/stderr capture and display

**Status:** ✅ FIXED

---

## Fixes Applied

### Fix #1: Remove Interactive Mode Routing
**Date:** 2025-11-25
**Issue:** Issue #1 - File preview panes not loading files
**Solution:** Modified `run_code()` method to always use normal execution mode since Frogbit has no user input dialogs
**Result:** ✅ File preview panes now load input and output files correctly

### Fix #2: SHELL EXECUTE Working Directory
**Date:** 2025-11-25
**Issue:** Issue #2 - Shell commands running in wrong directory
**Solution:** Added `cwd=self.stream_manager.data_dir` parameter to subprocess calls
**Result:** ✅ Shell commands now run in project's data/ folder

### Fix #3: SHELL EXECUTE Output Display
**Date:** 2025-11-25
**Issue:** Issue #3 - Shell command output not visible
**Solution:** Added stdout/stderr capture and display in error console
**Result:** ✅ Shell command output now appears in error/message console

### Fix #4: INPUT/OUTPUT Accept Variables as Filenames
**Date:** 2025-11-25
**Issue:** Issue #4 - Parser rejected variables as filenames for INPUT/OUTPUT commands
**Solution:**
1. Updated `input_expr()` and `output_expr()` in parser.py to use `arith_expr()` instead of requiring STRING tokens
2. Updated `visit_file_input()` and `visit_file_output()` in interpreter.py to handle both string literals and variables
**Result:** ✅ INPUT/OUTPUT commands now accept both string literals and variables containing filenames

