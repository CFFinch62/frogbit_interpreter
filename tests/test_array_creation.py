"""
Test how to create arrays - try with list syntax
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pseudocode_interpreter.core import Lexer, Parser
from pseudocode_interpreter.core.interpreter import Interpreter

def test_array_creation():
    """Test array creation methods"""
    print("Testing Array Creation Methods")
    print("=" * 60)
    
    # Test 1: Create with list syntax
    print("\n1. Create array with list syntax:")
    code1 = '''
set arr = [0, 0, 0, 0, 0]
set arr[1] = "first"
set arr[2] = "second"
set arr[5] = "fifth"
output "out.txt"
write arr[1]
write arr[2]
write arr[5]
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
            output = f.read()
            print(output)
        os.remove("out.txt")
        print("✅ List syntax works!")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 2: Empty list
    print("\n2. Create with empty list:")
    code2 = '''
set arr = []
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
        print("✅ Empty list works!")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == '__main__':
    test_array_creation()
