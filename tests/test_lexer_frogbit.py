#!/usr/bin/env python3
"""
Test suite for Frogbit lexer
Tests that the lexer correctly tokenizes Frogbit syntax
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from pseudocode_interpreter.core import Lexer
from pseudocode_interpreter.core.tokens import TokenType


def test_comments():
    """Test that // comments are handled correctly"""
    code = "// This is a comment\nset x = 5"
    lexer = Lexer(code)
    tokens = lexer.generate_tokens()
    # Comment is skipped, but newline token is generated after comment
    # So tokens[0] is NL, tokens[1] is the SET keyword
    assert tokens[0].type == TokenType.NL
    assert tokens[1].type == TokenType.KEYWORD
    assert tokens[1].name == "SET"
    print("✅ Comments test passed")


def test_keywords():
    """Test Frogbit-specific keywords"""
    keywords = [
        "set", "matches", "input", "output", "read", "write",
        "copy", "skip", "unless", "again", "leave", "each",
        "choose", "shell", "sendkeys", "wait"
    ]
    
    for keyword in keywords:
        lexer = Lexer(keyword)
        tokens = lexer.generate_tokens()
        assert tokens[0].type == TokenType.KEYWORD
        assert tokens[0].name == keyword.upper()
    
    print(f"✅ Keywords test passed ({len(keywords)} keywords)")


def test_operators():
    """Test Frogbit operators"""
    test_cases = [
        ("x = 5", TokenType.EQ),
        ("x <> y", TokenType.NE),
        ("x < y", TokenType.LT),
        ("x > y", TokenType.GT),
        ("x <= y", TokenType.LTE),
        ("x >= y", TokenType.GTE),
    ]
    
    for code, expected_op in test_cases:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        # Second token should be the operator
        assert tokens[1].type == expected_op
    
    print("✅ Operators test passed")


def test_special_chars():
    """Test Frogbit special characters"""
    test_cases = [
        ("tree@key", TokenType.AT),
        ("~(name)", TokenType.TILDE),
        ("a|b", TokenType.PIPE),
    ]
    
    for code, expected_type in test_cases:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        # Find the special character token
        found = any(t.type == expected_type for t in tokens)
        assert found, f"Expected {expected_type} in {code}"
    
    print("✅ Special characters test passed")


def test_string_literals():
    """Test string literal tokenization"""
    test_cases = [
        '"Hello World"',
        "'Single quotes'",
        '"Pattern: ~(name)"',
    ]
    
    for code in test_cases:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        assert tokens[0].type == TokenType.STRING
    
    print("✅ String literals test passed")


def test_complete_statement():
    """Test a complete Frogbit statement"""
    code = '''
    // Process file
    input "data.txt" to data
    for each line from data
        if line matches "Total: ~(amount)" then
            write amount
        endif
    next
    '''
    
    lexer = Lexer(code)
    tokens = lexer.generate_tokens()
    
    # Check that we got tokens
    assert len(tokens) > 0
    
    # Check for key keywords
    keyword_names = [t.name for t in tokens if t.type == TokenType.KEYWORD]
    assert "INPUT" in keyword_names
    assert "FOR" in keyword_names
    assert "EACH" in keyword_names
    assert "IF" in keyword_names
    assert "MATCHES" in keyword_names
    assert "WRITE" in keyword_names
    
    print("✅ Complete statement test passed")


def test_case_insensitivity():
    """Test that keywords are case-insensitive"""
    test_cases = [
        "SET x = 5",
        "set x = 5",
        "Set x = 5",
        "sEt x = 5",
    ]
    
    for code in test_cases:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        assert tokens[0].type == TokenType.KEYWORD
        assert tokens[0].name == "SET"
    
    print("✅ Case insensitivity test passed")


def run_all_tests():
    """Run all lexer tests"""
    print("Running Frogbit Lexer Tests\n" + "="*50 + "\n")
    
    test_comments()
    test_keywords()
    test_operators()
    test_special_chars()
    test_string_literals()
    test_complete_statement()
    test_case_insensitivity()
    
    print("\n" + "="*50)
    print("✅ All lexer tests passed!")


def test_space_concatenation():
    """Test space-based string concatenation (parser feature)"""
    from pseudocode_interpreter.core import Parser

    test_cases = [
        ('"Hello " name "!"', 'String-Var-String'),
        ('"Count: " count', 'String-Var'),
        ('year "," month', 'Var-String-Var'),
        ('"Total: " 5', 'String-Number'),
        ('a b c', 'Three vars'),
    ]

    for code, description in test_cases:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        # Should create CONCAT nodes
        assert ast.type.name == 'CONCAT', f"Expected CONCAT for {description}, got {ast.type.name}"

    print("✅ Space concatenation test passed")


if __name__ == "__main__":
    run_all_tests()
    test_space_concatenation()

