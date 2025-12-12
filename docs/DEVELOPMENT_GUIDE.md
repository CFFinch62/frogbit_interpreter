# Frogbit Development Guide

This guide explains how to work on the Frogbit interpreter implementation.

## Project Structure

```
Frogbit/
├── frogbit_interpreter/          # Main implementation (forked from PsIDE)
│   ├── frogbit.py                # Entry point
│   ├── pseudocode_interpreter/   # Core interpreter (being adapted)
│   │   ├── core/                 # Lexer, Parser, Interpreter
│   │   ├── gui/                  # IDE interface
│   │   └── utils/                # Utilities
│   ├── examples/                 # Original Frogbit examples
│   └── docs/                     # Documentation
├── PsIDE/                        # Original PsIDE (reference, keep intact!)
├── frogbit_info/                 # Original Frogbit materials
├── DESIGN.md                     # Language specification
├── PSIDE_ANALYSIS_FOR_FROGBIT.md # Implementation strategy
├── IMPLEMENTATION_ROADMAP.md     # Task tracking
└── SYNTAX_COMPARISON.md          # PsIDE vs Frogbit syntax

```

## Development Workflow

### 1. Setup Development Environment

```bash
cd frogbit_interpreter
pip install -r requirements.txt
```

### 2. Run the IDE (Current State)

```bash
python3 frogbit.py
```

Note: Currently runs PsIDE interface. We'll gradually adapt it to Frogbit.

### 3. Test Core Components

```bash
# Test lexer
python3 -c "
from pseudocode_interpreter.core import Lexer
code = 'x = 5'
lexer = Lexer(code)
tokens = lexer.generate_tokens()
print(tokens)
"

# Test parser
python3 -c "
from pseudocode_interpreter.core import Lexer, Parser
code = 'x = 5'
lexer = Lexer(code)
tokens = lexer.generate_tokens()
parser = Parser(tokens)
ast = parser.parse()
print(ast)
"

# Test interpreter
python3 -c "
from pseudocode_interpreter.core import Lexer, Parser, Interpreter
code = 'x = 5\nPRINT x'
lexer = Lexer(code)
tokens = lexer.generate_tokens()
parser = Parser(tokens)
ast = parser.parse()
interpreter = Interpreter()
interpreter.interpret(ast)
print(interpreter.output_text)
"
```

## Key Files to Modify

### Phase 1: Core Language (Weeks 1-2)

**File: `pseudocode_interpreter/core/tokens.py`**
- Add Frogbit-specific token types
- Remove pseudocode-specific tokens

**File: `pseudocode_interpreter/core/lexer.py`**
- Update keyword list for Frogbit
- Implement space-based string concatenation
- Add pattern matching token recognition
- Make keywords case-insensitive

**File: `pseudocode_interpreter/core/parser.py`**
- Remove type system parsing
- Add postfix conditional parsing
- Remove function/procedure parsing
- Add `set` keyword requirement for assignments

**File: `pseudocode_interpreter/core/interpreter.py`**
- Remove type checking
- Remove function call handling
- Add implicit variable management

### Phase 2: File I/O (Weeks 3-4)

**New File: `pseudocode_interpreter/core/streams.py`**
```python
class Stream:
    """Represents a named file stream in Frogbit"""
    pass

class StreamManager:
    """Manages all open streams"""
    pass
```

**File: `pseudocode_interpreter/core/interpreter.py`**
- Add stream management
- Implement `input`, `output`, `read`, `write` commands
- Add implicit variables: `line`, `filePath`, `found`

### Phase 3: Pattern Matching (Weeks 5-6)

**New File: `pseudocode_interpreter/core/pattern_matcher.py`**
```python
def parse_frogbit_pattern(pattern: str) -> str:
    """Convert Frogbit pattern to Python regex"""
    pass

def match_pattern(text: str, pattern: str) -> dict:
    """Match text and return captured variables"""
    pass
```

**File: `pseudocode_interpreter/core/parser.py`**
- Add `matches` operator parsing
- Add method-style syntax parsing

### Phase 4: IDE (Weeks 9-10)

**File: `pseudocode_interpreter/gui/highlighter.py`**
- Update keyword highlighting for Frogbit
- Add pattern capture highlighting
- Remove pseudocode-specific highlighting

**New File: `pseudocode_interpreter/gui/stream_viewer.py`**
- Create panel to show active streams

**New File: `pseudocode_interpreter/gui/pattern_tester.py`**
- Create pattern testing tool

## Testing Strategy

### Unit Tests

Create tests for each component:

```python
# test_lexer.py
def test_space_concatenation():
    code = '"Hello " name "!"'
    lexer = Lexer(code)
    tokens = lexer.generate_tokens()
    # Assert correct tokens generated

def test_pattern_syntax():
    code = 'if line matches "Total: ~(amt)" then'
    lexer = Lexer(code)
    tokens = lexer.generate_tokens()
    # Assert pattern tokens correct
```

### Integration Tests

Test complete programs:

```python
# test_integration.py
def test_simple_file_processing():
    code = '''
    input "test.txt"
    for each line
        write line
    next
    '''
    # Run and verify output
```

### Example Tests

Run all original Frogbit examples:

```bash
for file in examples/**/*.fb; do
    echo "Testing $file"
    python3 frogbit.py "$file"
done
```

## Debugging Tips

### 1. Print Token Stream

```python
from pseudocode_interpreter.core import Lexer

code = "your frogbit code here"
lexer = Lexer(code)
tokens = lexer.generate_tokens()
for token in tokens:
    print(f"{token.type}: {token.name if hasattr(token, 'name') else token.value}")
```

### 2. Print AST

```python
from pseudocode_interpreter.core import Lexer, Parser

code = "your frogbit code here"
lexer = Lexer(code)
tokens = lexer.generate_tokens()
parser = Parser(tokens)
ast = parser.parse()
print_ast(ast)  # You'll need to implement this helper
```

### 3. Step Through Interpreter

```python
from pseudocode_interpreter.core import Lexer, Parser, Interpreter

code = "your frogbit code here"
lexer = Lexer(code)
tokens = lexer.generate_tokens()
parser = Parser(tokens)
ast = parser.parse()
interpreter = Interpreter()

# Add breakpoints or print statements in interpreter.py
result = interpreter.interpret(ast)
```

## Git Workflow

### Branching Strategy

- `main` - Stable releases
- `develop` - Active development
- `feature/task-X.Y` - Individual tasks from roadmap

### Commit Messages

Use clear, descriptive messages:

```
feat: Add space-based string concatenation to lexer

- Detect adjacent string literals and identifiers
- Create implicit concatenation tokens
- Add tests for concatenation

Implements Task 1.2 from roadmap
```

## Reference Materials

While developing, refer to:

1. **DESIGN.md** - Complete language specification
2. **ACTUAL_SYNTAX_ANALYSIS.md** - Real syntax from examples
3. **SYNTAX_COMPARISON.md** - PsIDE vs Frogbit differences
4. **PSIDE_ANALYSIS_FOR_FROGBIT.md** - Adaptation strategy
5. **frogbit_info/examples/** - Original working examples
6. **PsIDE/** - Original PsIDE code (don't modify!)

## Next Steps

Ready to start coding? Begin with:

1. **Read** IMPLEMENTATION_ROADMAP.md
2. **Start** with Task 1.1: Update token types
3. **Test** each change incrementally
4. **Commit** frequently
5. **Update** roadmap as you complete tasks

Good luck! 🐸

