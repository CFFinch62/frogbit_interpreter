"""
Test current array behavior to understand what works and what needs enhancement
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pseudocode_interpreter.core import Lexer, Parser
from pseudocode_interpreter.core.interpreter import Interpreter

def test_current_arrays():
    """Test current array implementation"""
    print("Testing Current Array Behavior")
    print("=" * 60)
    
    # Test 1: Basic array creation and access
    print("\n1. Basic array creation:")
    code1 = '''
set arr[1] = "first"
set arr[2] = "second"
set arr[3] = "third"
output "out.txt"
write arr[1]
write arr[2]
write arr[3]
'''
    try:
        lexer = Lexer(code1)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        interpreter.stream_manager.close_all()
        
        with open("out.txt", "r") as f:
            print(f.read())
        os.remove("out.txt")
        print("✅ Basic arrays work!")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 2: Out-of-order assignment (sparse arrays)
    print("\n2. Out-of-order assignment (arr[5] before arr[4]):")
    code2 = '''
set arr[1] = "first"
set arr[5] = "fifth"
output "out.txt"
write arr[1]
write arr[5]
'''
    try:
        lexer = Lexer(code2)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        interpreter.stream_manager.close_all()
        
        with open("out.txt", "r") as f:
            output = f.read()
            print(output)
        os.remove("out.txt")
        print("✅ Sparse arrays work!")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 3: Accessing uninitialized elements
    print("\n3. Reading uninitialized array elements:")
    code3 = '''
set arr[1] = "first"
set arr[5] = "fifth"
output "out.txt"
write arr[1]
write arr[2]
write arr[3]
write arr[5]
'''
    try:
        lexer = Lexer(code3)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        interpreter.stream_manager.close_all()
        
        with open("out.txt", "r") as f:
            output = f.read()
            print(output)
        os.remove("out.txt")
        print("✅ Can read uninitialized elements!")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 4: Array without prior declaration
    print("\n4. Array without declaration (auto-creation):")
    code4 = '''
set myarr[1] = 100
set myarr[2] = 200
output "out.txt"
write myarr[1]
write myarr[2]
'''
    try:
        lexer = Lexer(code4)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        interpreter.stream_manager.close_all()
        
        with open("out.txt", "r") as f:
            output = f.read()
            print(output)
        os.remove("out.txt")
        print("✅ Auto-creation works!")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "=" * 60)
    print("Array Investigation Complete!")

if __name__ == '__main__':
    test_current_arrays()
