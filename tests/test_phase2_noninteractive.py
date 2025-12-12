"""
Non-interactive tests for Phase 2 features
Tests parser and interpreter without requiring user interaction
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pseudocode_interpreter.core import Lexer, Parser
from pseudocode_interpreter.core.interpreter import Interpreter

def test_shell_execute_parsing():
    """Test shell execute command parsing"""
    print("\n=== Test: Shell Execute Parsing ===")
    
    test_cases = [
        'shell execute "echo" with "test" wait',
        'shell execute "ls" nowait',
        'shell execute "pwd" wait',
    ]
    
    for code in test_cases:
        try:
            lexer = Lexer(code)
            tokens = lexer.generate_tokens()
            parser = Parser(tokens)
            ast = parser.parse()
            print(f"✅ Parsed: {code}")
        except Exception as e:
            print(f"❌ Failed to parse: {code}")
            print(f"   Error: {e}")
            return False
    
    print("✅ Shell execute parsing tests passed!")
    return True

def test_shell_execute_execution():
    """Test shell execute command execution"""
    print("\n=== Test: Shell Execute Execution ===")
    
    # Test basic echo command
    code = '''
shell execute "echo" with "Hello" wait
'''
    
    try:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        print("✅ Shell execute execution test passed!")
        return True
    except Exception as e:
        print(f"❌ Execution failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_sendkeys_parsing():
    """Test sendkeys parsing"""
    print("\n=== Test: Sendkeys Parsing ===")
    
    test_cases = [
        'sendkeys "test"',
        'sendkeys someVar',
    ]
    
    for code in test_cases:
        try:
            lexer = Lexer(code)
            tokens = lexer.generate_tokens()
            parser = Parser(tokens)
            ast = parser.parse()
            print(f"✅ Parsed: {code}")
        except Exception as e:
            print(f"❌ Failed to parse: {code}")
            print(f"   Error: {e}")
            return False
    
    print("✅ Sendkeys parsing tests passed!")
    return True

def test_dialog_parsing():
    """Test dialog command parsing (without execution)"""
    print("\n=== Test: Dialog Command Parsing ===")
    
    test_cases = [
        'choose input "*.txt" title "Select File"',
        'choose output defaultExt ".csv" title "Save"',
        'choose button "Yes" or "No" title "Confirm"',
        'get input line prompt "Name:" into userName',
    ]
    
    for code in test_cases:
        try:
            lexer = Lexer(code)
            tokens = lexer.generate_tokens()
            parser = Parser(tokens)
            ast = parser.parse()
            print(f"✅ Parsed: {code}")
        except Exception as e:
            print(f"❌ Failed to parse: {code}")
            print(f"   Error: {e}")
            return False
    
    print("✅ Dialog parsing tests passed!")
    return True

def test_comprehensive_script():
    """Test a comprehensive script with all Phase 2 features"""
    print("\n=== Test: Comprehensive Script ===")
    
    code = '''
output "test_phase2.txt"

// Shell execute
shell execute "echo" with "Test" wait

// Sendkeys  
sendkeys "automation test"

write "Phase 2 test complete"
'''
    
    try:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        interpreter.stream_manager.close_all()
        
        # Check output
        if os.path.exists("test_phase2.txt"):
            with open("test_phase2.txt", "r") as f:
                output = f.read()
                if "Phase 2 test complete" in output:
                    print("✅ Comprehensive script test passed!")
                    os.remove("test_phase2.txt")
                    return True
        
        print("❌ Output file not created correctly")
        return False
        
    except Exception as e:
        print(f"❌ Execution failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("Phase 2 Non-Interactive Test Suite")
    print("=" * 60)
    print("Tests parsing and execution without dialogs")
    print()
    
    results = []
    results.append(test_shell_execute_parsing())
    results.append(test_shell_execute_execution())
    results.append(test_sendkeys_parsing())
    results.append(test_dialog_parsing())
    results.append(test_comprehensive_script())
    
    print("\n" + "=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Results: {passed}/{total} test suites passed")
    print("=" * 60)
    
    if passed == total:
        print("✅ ALL TESTS PASSED!")
    else:
        print(f"❌ {total - passed} test suite(s) failed")
