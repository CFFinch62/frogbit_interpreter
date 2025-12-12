<p align="center">
  <img src="frogbit_icon.png" alt="Frogbit Icon" width="128" height="128">
</p>

# Frogbit - Modern Text Processing Language and IDE

A modern reimplementation of **Frogbit V1.01** (August 8, 1997) by Axiomatic Software.

## About

Frogbit is a domain-specific language for text file manipulation, data extraction, and automation.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python frogbit.py
```

## Development Status

🚧 Work in progress - adapting PsIDE to support Frogbit syntax.

See [../PSIDE_ANALYSIS_FOR_FROGBIT.md](../PSIDE_ANALYSIS_FOR_FROGBIT.md) for implementation details.

## Testing

Run the test suite:

```bash
# Run all tests
python3 tests/test_lexer_frogbit.py

# Or with pytest (recommended)
pytest tests/ -v

# With coverage
pytest tests/ --cov=pseudocode_interpreter --cov-report=html
```

Current test status: ✅ All tests passing

