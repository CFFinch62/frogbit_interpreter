"""
Quick test for tree functionality
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pseudocode_interpreter.core import Lexer, Parser
from pseudocode_interpreter.core.interpreter import Interpreter

def test_tree():
    """Test tree data structures"""
    code = '''
set config@host = "localhost"
set config@port = 8080
set db@connection@host = "dbserver"
set db@connection@port = 5432
set db@connection@user = "admin"

output "out.txt"
write config@host
write config@port
write db@connection@host
write db@connection@user
'''
    
    # Run code
    lexer = Lexer(code)
    tokens = lexer.generate_tokens()
    parser = Parser(tokens)
    ast = parser.parse()
    interpreter = Interpreter()
    interpreter.visit(ast)
    interpreter.stream_manager.close_all()
    
    # Read output
    with open("out.txt", "r") as f:
        output = f.read()
    
    print("Output:")
    print(output)
    
    # Verify
    assert "localhost" in output
    assert "8080" in output
    assert "dbserver" in output
    assert "admin" in output
    
    print("✅ Tree test passed!")
    
    # Cleanup
    os.remove("out.txt")

if __name__ == '__main__':
    test_tree()
