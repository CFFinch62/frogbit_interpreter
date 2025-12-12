"""
Test dialog commands - manual interactive test
Run this to verify dialog functionality
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pseudocode_interpreter.core import Lexer, Parser
from pseudocode_interpreter.core.interpreter import Interpreter

def test_get_input_line():
    """Test get input line dialog"""
    print("\n=== Test: GET INPUT LINE ===")
    code = '''
get input line prompt "Enter your name:" into userName
output "test_result.txt"
write "Hello, " userName "!"
'''
    
    try:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        interpreter.stream_manager.close_all()
        
        with open("test_result.txt", "r") as f:
            output = f.read()
            print(f"Output: {output}")
        
        os.remove("test_result.txt")
        print("✅ GET INPUT LINE test passed!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def test_choose_input():
    """Test choose input file dialog"""
    print("\n=== Test: CHOOSE INPUT ===")
    code = '''
choose input "*.txt" title "Select a text file"
output "test_result.txt"
write "You selected: " chosenFile
'''
    
    try:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        interpreter.stream_manager.close_all()
        
        with open("test_result.txt", "r") as f:
            output = f.read()
            print(f"Output: {output}")
        
        os.remove("test_result.txt")
        print("✅ CHOOSE INPUT test passed!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def test_choose_output():
    """Test choose output file dialog"""
    print("\n=== Test: CHOOSE OUTPUT ===")
    code = '''
choose output defaultExt ".csv" title "Save results"
output "test_result.txt"
write "Saving to: " chosenFile
'''
    
    try:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        interpreter.stream_manager.close_all()
        
        with open("test_result.txt", "r") as f:
            output = f.read()
            print(f"Output: {output}") 
        
        os.remove("test_result.txt")
        print("✅ CHOOSE OUTPUT test passed!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def test_choose_button():
    """Test choose button dialog"""
    print("\n=== Test: CHOOSE BUTTON ===")
    code = '''
choose button "Yes" or "No" title "Continue?"
output "test_result.txt"
write "You chose: " chosenButton
'''
    
    try:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        interpreter.stream_manager.close_all()
        
        with open("test_result.txt", "r") as f:
            output = f.read()
            print(f"Output: {output}")
        
        os.remove("test_result.txt")
        print("✅ CHOOSE BUTTON test passed!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def test_choose_list():
    """Test choose list dialog"""
    print("\n=== Test: CHOOSE LIST ===")
    code = '''
set cities = ["New York", "London", "Tokyo"]
choose list item from cities title "Select a city"
output "test_result.txt"
write "You selected: " chosenItem
'''
    
    try:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        interpreter.stream_manager.close_all()
        
        with open("test_result.txt", "r") as f:
            output = f.read()
            print(f"Output: {output}")
        
        os.remove("test_result.txt")
        print("✅ CHOOSE LIST test passed!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    print("=" * 60)
    print("Dialog Commands Test Suite")
    print("=" * 60)
    print("\nNote: This is an interactive test - dialogs will appear.")
    print("You can cancel any dialog to test that behavior.\n")
    
    # Run tests
    test_get_input_line()
    test_choose_input()
    test_choose_output()
    test_choose_button()
    test_choose_list()
    
    print("\n" + "=" * 60)
    print("All dialog tests complete!")
    print("=" * 60)
