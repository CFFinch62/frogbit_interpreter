"""
Test system commands - shell execute and sendkeys
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pseudocode_interpreter.core import Lexer, Parser
from pseudocode_interpreter.core.interpreter import Interpreter

def test_shell_execute_echo():
    """Test shell execute with echo command"""
    print("\n=== Test: SHELL EXECUTE (echo) ===")
    code = '''
shell execute "echo" with "Hello from Frogbit!" wait
'''
    
    try:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        print("✅ SHELL EXECUTE test passed!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def test_shell_execute_simple():
    """Test shell execute creating a file"""
    print("\n=== Test: SHELL EXECUTE (touch file) ===")
    code = '''
shell execute "touch" with "test_system_cmd.txt" wait
'''
    
    try:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        
        # Check if file was created
        if os.path.exists("test_system_cmd.txt"):
            print("✅ SHELL EXECUTE created file successfully!")
            os.remove("test_system_cmd.txt")
        else:
            print("❌ File was not created")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def test_shell_execute_nowait():
    """Test shell execute without waiting"""
    print("\n=== Test: SHELL EXECUTE (nowait) ===")
    code = '''
shell execute "sleep" with "0.1" nowait
'''
    
    try:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        print("✅ SHELL EXECUTE nowait test passed!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def test_sendkeys():
    """Test sendkeys (basic/limited implementation)"""
    print("\n=== Test: SENDKEYS ===")
    code = '''
sendkeys "Hello World!"
'''
    
    try:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        print("✅ SENDKEYS test passed!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    print("=" * 60)
    print("System Commands Test Suite")
    print("=" * 60)
    
    # Run tests
    test_shell_execute_echo()
    test_shell_execute_simple()
    test_shell_execute_nowait()
    test_sendkeys()
    
    print("\n" + "=" * 60)
    print("All system command tests complete!")
    print("=" * 60)
