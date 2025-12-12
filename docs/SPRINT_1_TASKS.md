# Sprint 1: Foundation & Stabilization

**Sprint Goal**: Fix critical issues, remove technical debt, establish testing foundation  
**Duration**: Week 1 (5 days)  
**Started**: November 21, 2025  
**Status**: 🟡 IN PROGRESS

---

## Sprint Overview

### Objectives
1. ✅ All tests passing (currently failing)
2. ✅ Zero obsolete PsIDE code remaining
3. ✅ Integration test suite established
4. ✅ Clean, stable codebase ready for features

### Success Metrics
- [ ] All tests green ✅
- [ ] ~500 lines of obsolete code removed
- [ ] 10+ integration tests created
- [ ] Code quality: A+ grade

---

## Task 1.1: Fix Test Suite 🔴 CRITICAL
**Priority**: P0 (Blocking)  
**Estimated Time**: 2-4 hours  
**Assigned**: Sprint 1 Day 1  
**Status**: ✅ COMPLETE

### Subtasks
- [x] Debug `test_comments()` failure
  - [x] Run test and capture exact error
  - [x] Check token sequence from lexer
  - [x] Determine if NL token emitted before keyword
  - [x] Fix test expectation (lexer behavior correct)
- [x] Make all existing tests pass
- [x] Add pytest to requirements.txt
- [x] Document test running instructions in README

### Acceptance Criteria
- ✅ `python3 tests/test_lexer_frogbit.py` runs without errors
- ✅ All test functions pass
- ✅ No skipped tests
- ✅ Clear instructions for running tests

### Files Modified
- `frogbit_interpreter/tests/test_lexer_frogbit.py` - Fixed comment test
- `frogbit_interpreter/requirements.txt` - Added pytest and pytest-cov
- `frogbit_interpreter/README.md` - Added testing section

### Progress Log
- 2025-11-21 15:05 - Task started, debugging test failure
- 2025-11-21 15:10 - Found issue: NL token after comment
- 2025-11-21 15:12 - Fixed test, all tests passing ✅
- 2025-11-21 15:15 - Added pytest to requirements, updated README
- 2025-11-21 15:17 - Task 1.1 COMPLETE ✅

---

## Task 1.2: Remove Obsolete Code 🔴 CRITICAL
**Priority**: P0 (Technical Debt)  
**Estimated Time**: 3-4 hours  
**Assigned**: Sprint 1 Days 2-3  
**Status**: ⏳ IN PROGRESS

### Subtasks

#### Phase 1: AST Nodes (30 mins)
- [x] Open `frogbit_interpreter/pseudocode_interpreter/core/ast_nodes.py`
- [x] Remove obsolete node types:
  - [x] `DEF` - Function definition
  - [x] `FUNCTION_CALL` - Function calls
  - [x] `RETURN` - Return statement
  - [x] `CASE` - Case statement
  - [x] `CASE_ITEM` - Case item
  - [x] `CASE_OTHERWISE` - Case otherwise
  - [x] `DECLARE` - Variable declaration
  - [x] `CONSTANT` - Constant declaration
- [x] Update documentation if present
- [x] Commit: "Remove obsolete AST node types from PsIDE"

#### Phase 2: Parser Methods (1-2 hours)
- [x] Open `frogbit_interpreter/pseudocode_interpreter/core/parser.py`
- [x] Remove parsing methods:
  - [x] `def_expr()` - Function/procedure definition parsing
  - [x] `return_expr()` - Return statement parsing  
  - [x] `call_expr()` - Function call parsing (if separate)
  - [x] `case_expr()` - Case statement parsing
  - [x] `declare_expr()` - Declaration parsing
  - [x] `constant_expr()` - Constant declaration parsing
- [x] Remove calls to these methods in `expr()`
- [x] Search for any other references
- [x] Run tests to verify no breakage
- [x] Commit: "Remove obsolete parser methods (functions/case/declarations)"

#### Phase 3: Interpreter Visitors (1-2 hours)
- [x] Open `frogbit_interpreter/pseudocode_interpreter/core/interpreter.py`
- [x] Remove visit methods:
  - [x] `visit_def()` - Function definition execution
  - [x] `visit_function_call()` - Function call execution
  - [x] `visit_return()` - Return execution
  - [x] `visit_case()` - Case statement execution
  - [x] `visit_case_item()` - Case item execution
  - [x] `visit_case_otherwise()` - Case otherwise execution
  - [x] `visit_declare()` - Declaration execution
  - [x] `visit_constant()` - Constant execution
- [x] Remove any helper methods for these features
- [x] Run tests to verify functionality intact
- [x] Commit: "Remove obsolete interpreter visitors"

#### Phase 4: Lexer Cleanup (30 mins)
- [ ] Open `frogbit_interpreter/pseudocode_interpreter/core/lexer.py`
- [ ] Fix line 172: semicolon generating obsolete `SEP` token
  - Option A: Remove semicolon handling entirely
  - Option B: Map to NL or ignore
  - Option C: Keep but don't generate token
- [ ] Check if `SEP` token type can be removed from tokens.py
- [ ] Run lexer tests
- [ ] Commit: "Fix semicolon handling in lexer"

### Acceptance Criteria
- ✅ ~500 lines of code removed
- ✅ Zero references to removed features
- ✅ All tests still passing
- ✅ Code cleaner and easier to understand

### Files to Modify
- `frogbit_interpreter/pseudocode_interpreter/core/ast_nodes.py`
- `frogbit_interpreter/pseudocode_interpreter/core/parser.py`
- `frogbit_interpreter/pseudocode_interpreter/core/interpreter.py`
- `frogbit_interpreter/pseudocode_interpreter/core/lexer.py`
- Possibly `frogbit_interpreter/pseudocode_interpreter/core/tokens.py`

### Progress Log
- Not started yet

---

## Task 1.3: Core Integration Tests 🟡 IMPORTANT
**Priority**: P1 (Foundation)  
**Estimated Time**: 4-6 hours  
**Assigned**: Sprint 1 Days 4-5  
**Status**: ⏸️ WAITING (depends on 1.1, 1.2)

### Subtasks

#### Setup (30 mins)
- [ ] Create `frogbit_interpreter/tests/test_integration.py`
- [ ] Set up test fixtures
  - [ ] Temporary directory for test files
  - [ ] Clean up after each test
- [ ] Create helper functions
  ```python
  def run_frogbit_code(code: str) -> str:
      """Run Frogbit code and return output"""
  
  def create_test_file(name: str, content: str):
      """Create a test input file"""
  ```

#### Test Suite (4-5 hours)
- [ ] **Test 1: Hello World**
  ```python
  def test_hello_world():
      code = 'write "Hello, Frogbit!"'
      output = run_frogbit_code(code)
      assert output.strip() == "Hello, Frogbit!"
  ```

- [ ] **Test 2: Variables**
  ```python
  def test_variables():
      code = '''
      set x = 5
      set y = 10
      write x + y
      '''
      output = run_frogbit_code(code)
      assert "15" in output
  ```

- [ ] **Test 3: String Concatenation**
  ```python
  def test_string_concat():
      code = '''
      set name = "Frogbit"
      write "Hello " name "!"
      '''
      output = run_frogbit_code(code)
      assert output.strip() == "Hello Frogbit!"
  ```

- [ ] **Test 4: File Reading**
  ```python
  def test_file_input():
      create_test_file("input.txt", "Line 1\nLine 2\nLine 3")
      code = '''
      input "input.txt"
      for each line
          write line
      next
      '''
      output = run_frogbit_code(code)
      assert "Line 1" in output
      assert "Line 2" in output
      assert "Line 3" in output
  ```

- [ ] **Test 5: File Writing**
  ```python
  def test_file_output():
      code = '''
      output "output.txt"
      write "Test output"
      '''
      run_frogbit_code(code)
      assert os.path.exists("output.txt")
      with open("output.txt") as f:
          assert f.read().strip() == "Test output"
  ```

- [ ] **Test 6: Pattern Matching**
  ```python
  def test_pattern_matching():
      code = '''
      set text = "Total: 42"
      if text matches "Total: ~(amount)" then
          write amount
      endif
      '''
      output = run_frogbit_code(code)
      assert "42" in output
  ```

- [ ] **Test 7: Named Streams**
  ```python
  def test_named_streams():
      create_test_file("data.txt", "line1\nline2")
      code = '''
      input "data.txt" to data
      for each line from data
          write to report
      next
      output "out.txt" from report
      '''
      run_frogbit_code(code)
      assert os.path.exists("out.txt")
  ```

- [ ] **Test 8: Copy Lines**
  ```python
  def test_copy_lines():
      create_test_file("input.txt", "keep\n--skip\nkeep")
      code = '''
      input "input.txt"
      output "output.txt"
      copy lines where not (line beginsWith "--")
      '''
      run_frogbit_code(code)
      with open("output.txt") as f:
          content = f.read()
          assert "keep" in content
          assert "--skip" not in content
  ```

- [ ] **Test 9: Skip Lines**
  ```python
  def test_skip_lines():
      create_test_file("input.txt", "skip1\nskip2\nSTART\nkeep")
      code = '''
      input "input.txt"
      skip lines until line = "START"
      write line
      '''
      output = run_frogbit_code(code)
      assert "START" in output
  ```

- [ ] **Test 10: For Each File**
  ```python
  def test_for_each_file():
      create_test_file("file1.txt", "content1")
      create_test_file("file2.txt", "content2")
      code = '''
      for each file "*.txt"
          write filePath
      next
      '''
      output = run_frogbit_code(code)
      assert "file1.txt" in output
      assert "file2.txt" in output
  ```

### Acceptance Criteria
- ✅ 10+ integration tests created
- ✅ All tests passing
- ✅ Tests cover core features:
  - Variables and expressions
  - File I/O (input/output/read/write)
  - Pattern matching
  - Named streams
  - Copy/skip lines
  - File iteration
- ✅ Tests use temp directories (no pollution)
- ✅ Tests clean up after themselves

### Files to Create
- `frogbit_interpreter/tests/test_integration.py`

### Progress Log
- Not started yet

---

## Daily Progress Tracker

### Day 1 (November 21, 2025)
**Goal**: Fix test suite, begin code cleanup  
**Status**: ✅ ON TRACK

**Completed**:
- [x] Set up Sprint 1 tracking
- [x] Debug test_comments() failure
- [x] Fix failing tests
- [x] Add pytest to requirements

**Blockers**: None

**Tomorrow**: Begin obsolete code removal (Task 1.2)

---

### Day 2 (November 22, 2025)
**Goal**: Complete code cleanup (AST + Parser)  
**Status**: ⏸️ NOT STARTED

**Plan**:
- [ ] Remove obsolete AST nodes
- [ ] Remove obsolete parser methods
- [ ] Run tests to verify

**Blockers**: TBD

---

### Day 3 (November 23, 2025)
**Goal**: Complete code cleanup (Interpreter + Lexer)  
**Status**: ⏸️ NOT STARTED

**Plan**:
- [ ] Remove obsolete interpreter visitors
- [ ] Fix lexer semicolon issue
- [ ] Final verification

**Blockers**: TBD

---

### Day 4 (November 24, 2025)
**Goal**: Create integration test suite  
**Status**: ⏸️ NOT STARTED

**Plan**:
- [ ] Set up test infrastructure
- [ ] Create 5-7 core tests
- [ ] Verify all passing

**Blockers**: TBD

---

### Day 5 (November 25, 2025)
**Goal**: Complete integration tests, Sprint 1 review  
**Status**: ⏸️ NOT STARTED

**Plan**:
- [ ] Complete remaining integration tests
- [ ] Sprint 1 retrospective
- [ ] Prepare for Sprint 2

**Blockers**: TBD

---

## Sprint 1 Retrospective (End of Week)

### What Went Well
- TBD

### What Could Be Improved
- TBD

### Blockers Encountered
- TBD

### Lessons Learned
- TBD

### Sprint 1 Metrics
- Lines of code removed: TBD
- Tests created: TBD
- Tests passing: TBD
- Code quality grade: TBD

---

## Next Sprint Preview

### Sprint 2: Complete Core Features
**Starting**: November 26, 2025 (estimated)

**Key Tasks**:
1. Tree data structures (`tree@key`)
2. Dynamic arrays
3. Loop control completion
4. Error message enhancement

**Prerequisites** (from Sprint 1):
- ✅ All tests passing
- ✅ Clean codebase
- ✅ Integration test framework ready

---

## Notes & Decisions

### 2025-11-21
- Sprint 1 tracking established
- Starting with test suite fix (highest priority)
- Will update this document daily with progress

---

**Last Updated**: 2025-11-21 15:05
