import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pseudocode_interpreter.core import Lexer, Parser
from pseudocode_interpreter.core.interpreter import Interpreter

code = '''
output "test_out.txt"
for i = 1 to 3
    again if i = 2
    write i
next i
'''

lexer = Lexer(code)
tokens = lexer.generate_tokens()
parser = Parser(tokens)
ast = parser.parse()
interpreter = Interpreter()
interpreter.visit(ast)
interpreter.stream_manager.close_all()

with open("test_out.txt", "r") as f:
    print("Output:", f.read())
os.remove("test_out.txt")
