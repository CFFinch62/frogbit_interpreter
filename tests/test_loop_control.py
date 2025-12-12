"""
Comprehensive test for loop control (AGAIN and LEAVE) keywords
Tests all loop types with both control flow keywords
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pseudocode_interpreter.core import Lexer, Parser
from pseudocode_interpreter.core.interpreter import Interpreter

def run_test(name, code, assertions):
    """Helper to run a test and check assertions"""
    print(f"\n{name}:")
    try:
        lexer = Lexer(code)
        tokens = lexer.generate_tokens()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.visit(ast)
        interpreter.stream_manager.close_all()
        
        # Read output
        output = ""
        if os.path.exists("test_out.txt"):
            with open("test_out.txt", "r") as f:
                output = f.read()
            os.remove("test_out.txt")
        
        print(output if output else "(no output)")
        
        # Check assertions
        for assertion, message in assertions:
            assert assertion(output), message
        
        print(f"✅ {name} PASSED!")
        return True
    except Exception as e:
        print(f"❌ {name} FAILED: {e}")
        import traceback
        traceback.print_exc()
        # Clean up
        if os.path.exists("test_out.txt"):
            os.remove("test_out.txt")
        return False

def test_loop_control():
    """Test AGAIN and LEAVE in all loop types"""
    print("=" * 60)
    print("Testing Loop Control (AGAIN and LEAVE)")
    print("=" * 60)
    
    passed = 0
    total = 0
    
    # Test 1: LEAVE in FOR loop
    total += 1
    code1 = '''
output "test_out.txt"
for i = 1 to 10
    write i
    leave if i = 5
next i
'''
    if run_test("Test 1: LEAVE in FOR loop", code1, [
        (lambda out: "1" in out and "5" in out and "10" not in out,
         "Should output 1-5, not 1-10")
    ]):
        passed += 1
    
    # Test 2: AGAIN in FOR loop (skip even numbers)
    total += 1
    code2 = '''
output "test_out.txt"
for i = 1 to 6
    again if i = 2 or i = 4 or i = 6
    write i
next i
'''
    if run_test("Test 2: AGAIN in FOR loop", code2, [
        (lambda out: "1" in out and "3" in out and "5" in out,
         "Should output odd numbers (1, 3, 5)"),
        (lambda out: "2" not in out and "4" not in out and "6" not in out,
         "Should NOT output even numbers (2, 4, 6)")
    ]):
        passed += 1
    
    # Test 3: LEAVE in WHILE loop
    total += 1
    code3 = '''
set x = 0
output "test_out.txt"
while x < 100 do
    set x = x + 1
    write x
    leave if x = 5
endwhile
'''
    if run_test("Test 3: LEAVE in WHILE loop", code3, [
        (lambda out: "5" in out and "100" not in out,
         "Should output 1-5, not full 100")
    ]):
        passed += 1
    
    # Test 4: AGAIN in WHILE loop
    total += 1
    code4 = '''
set x = 0
output "test_out.txt"
while x < 5 do
    set x = x + 1
    again if x = 3
    write x
endwhile
'''
    if run_test("Test 4: AGAIN in WHILE loop", code4, [
        (lambda out: "1" in out and "2" in out and "4" in out and "5" in out,
         "Should output 1, 2, 4, 5"),
        (lambda out: "3" not in out,
         "Should NOT output 3 (was skipped)")
    ]):
        passed += 1
    
    # Test 5: LEAVE in REPEAT UNTIL loop
    total += 1
    code5 = '''
set count = 0
output "test_out.txt"
repeat
    set count = count + 1
    write count
    leave if count = 3
until count = 10
'''
    if run_test("Test 5: LEAVE in REPEAT UNTIL loop", code5, [
        (lambda out: "1" in out and "2" in out and "3" in out,
         "Should output 1, 2, 3"),
        (lambda out: "10" not in out,
         "Should NOT reach 10 (left early)")
    ]):
        passed += 1
    
    # Test 6: AGAIN in REPEAT UNTIL loop
    total += 1
    code6 = '''
set count = 0
output "test_out.txt"
repeat
    set count = count + 1
    again if count = 2
    write count
until count = 4
'''
    if run_test("Test 6: AGAIN in REPEAT UNTIL loop", code6, [
        (lambda out: "1" in out and "3" in out and "4" in out,
         "Should output 1, 3, 4"),
        (lambda out: "2" not in out,
         "Should NOT output 2 (was skipped)")
    ]):
        passed += 1
    
    # Test 7: LEAVE in FOR EACH LINE
    total += 1
    # Create test input file
    with open("test_input.txt", "w") as f:
        f.write("line1\nline2\nline3\nline4\nline5\n")
    
    code7 = '''
input "test_input.txt"
output "test_out.txt"
for each line
    write line
    leave if line = "line3"
next
'''
    if run_test("Test 7: LEAVE in FOR EACH LINE", code7, [
        (lambda out: "line1" in out and "line3" in out,
         "Should output line1-line3"),
        (lambda out: "line5" not in out,
         "Should NOT output line5 (exited early)")
    ]):
        passed += 1
    
    os.remove("test_input.txt")
    
    # Test 8: AGAIN in FOR EACH LINE
    total += 1
    with open("test_input.txt", "w") as f:
        f.write("keep\nskip\nkeep\nskip\nkeep\n")
    
    code8 = '''
input "test_input.txt"
output "test_out.txt"
for each line
    again if line = "skip"
    write line
next
'''
    if run_test("Test 8: AGAIN in FOR EACH LINE", code8, [
        (lambda out: out.count("keep") == 3,
         "Should output 'keep' 3 times"),
        (lambda out: "skip" not in out,
         "Should NOT output 'skip'")
    ]):
        passed += 1
    
    os.remove("test_input.txt")
    
    # Summary
    print("\n" + "=" * 60)
    print(f"Results: {passed}/{total} tests passed")
    print("=" * 60)
    
    if passed == total:
        print("✅ ALL TESTS PASSED!")
        return True
    else:
        print(f"❌ {total - passed} test(s) failed")
        return False

if __name__ == '__main__':
    success = test_loop_control()
    sys.exit(0 if success else 1)
