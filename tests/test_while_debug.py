import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pseudocode_interpreter.core import Lexer, Parser

code = '''
set x = 0
while x < 5 do
    set x = x + 1
    leave if x = 3
endwhile
'''

print("Parsing code...")
lexer = Lexer(code)
tokens = lexer.generate_tokens()
print("\nTokens:")
for i, tok in enumerate(tokens):
    print(f"{i}: {tok}")

parser = Parser(tokens)
try:
    ast = parser.parse()
    print("\n✅ Parse successful!")
    print(f"AST: {ast}")
except Exception as e:
    print(f"\n❌ Parse failed: {e}")
    import traceback
    traceback.print_exc()
