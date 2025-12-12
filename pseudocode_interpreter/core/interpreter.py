import sys
import os
import random
from PyQt6.QtWidgets import QDialog
from .ast_nodes import Node, NodeType
from .values import Variable, Number, String, List, Function, SymbolTable
from .streams import StreamManager

# Control flow exceptions for loop control
class ContinueLoop(Exception):
    """Raised by AGAIN to continue/restart loop"""
    pass

class BreakLoop(Exception):
    """Raised by LEAVE to break out of loop"""
    pass

# Interpreter class
class Interpreter:
    def __init__(self, symbol_table=None):
        self.global_symbol_table = symbol_table or SymbolTable()
        self.current_symbol_table = self.global_symbol_table
        self.return_value = None
        self.output_text = ""
        self.cwd = ""
        self.recursion_depth = 0
        self.max_recursion_depth = 1000

        # Frogbit file I/O system
        self.stream_manager = StreamManager()

        # Initialize global variables
        self._init_globals()

        # Callback for GUI updates (called on every node visit)
        self.step_callback = None

    def set_project_directory(self, project_dir: str):
        """
        Set the project directory for file I/O operations

        This sets the data directory to project_dir/data for resolving
        relative file paths in INPUT/OUTPUT commands.

        Args:
            project_dir: Path to the project root directory
        """
        import os
        self.cwd = project_dir
        data_dir = os.path.join(project_dir, "data")

        # Create data directory if it doesn't exist
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)

        self.stream_manager.base_dir = project_dir
        self.stream_manager.set_data_directory(data_dir)

    def _init_globals(self):
        """Initialize global variables like TRUE, FALSE, OS, etc."""
        self.global_symbol_table.set("TRUE", Variable(1.0))
        self.global_symbol_table.set("FALSE", Variable(0.0))

        # Set OS: 0=Windows, 1=Mac, 2=Linux, 3=Unix, 4=Posix
        if sys.platform.startswith('win'):
            self.global_symbol_table.set("OS", Variable(0.0))
        elif sys.platform.startswith('darwin'):
            self.global_symbol_table.set("OS", Variable(1.0))
        elif sys.platform.startswith('linux'):
            self.global_symbol_table.set("OS", Variable(2.0))
        elif sys.platform.startswith(('freebsd', 'netbsd', 'openbsd')):
            self.global_symbol_table.set("OS", Variable(3.0))
        elif os.name == 'posix':
            self.global_symbol_table.set("OS", Variable(4.0))

        # Frogbit implicit variables (initialized to empty strings)
        self.global_symbol_table.set("line", Variable(""))       # Current line in 'for each line'
        self.global_symbol_table.set("filePath", Variable(""))   # Current file in 'for each file'
        self.global_symbol_table.set("found", Variable(0.0))     # Result of skip/copy lines (0=false, 1=true)

    def interpret(self, node):
        """Interpret an AST node and return the result"""
        self.output_text = ""
        try:
            result = self.visit(node)
            return result
        finally:
            # Close all file streams when program finishes
            self.stream_manager.close_all()



    def visit(self, node):
        """Visit a node and call the appropriate method based on node type"""
        # Call step callback if set
        if self.step_callback:
            self.step_callback()
            
        method_name = f'visit_{node.type.name.lower()}'
        method = getattr(self, method_name, self.no_visit_method)
        return method(node)

    def no_visit_method(self, node):
        """Called when there's no method for the node type"""
        raise Exception(f"No visit_{node.type.name.lower()} method defined")

    def visit_null(self, node):
        """Visit a null node, which represents nothing"""
        return Variable()

    def visit_number(self, node):
        """Visit a number node"""
        return Variable(node.value)

    def visit_string(self, node):
        """Visit a string node"""
        return Variable(node.name)

    def visit_boolean(self, node):
        """Visit a boolean node"""
        # Store boolean values as numbers but display them as TRUE/FALSE
        value = 1.0 if node.name == 'TRUE' else 0.0
        var = Variable(value)
        # Add a special flag to indicate this is a boolean
        var.is_boolean = True
        var.boolean_name = node.name
        return var

    def visit_list(self, node):
        """Visit a list node"""
        elements = []
        for element_node in node.nodes:
            elements.append(self.visit(element_node))

        return Variable(elements)

    def visit_var_access(self, node):
        """Visit a variable access node"""
        var_name = node.name

        if not self.current_symbol_table.has(var_name):
            raise Exception(f"Variable '{var_name}' not defined")

        return self.current_symbol_table.get(var_name)

    def visit_var_assign(self, node):
        """Visit a variable assignment node"""
        var_name = node.name
        value = self.visit(node.nodes[0])

        self.current_symbol_table.set(var_name, value)
        return value

    def visit_add(self, node):
        """Visit an addition node"""
        left = self.visit(node.nodes[0])
        right = self.visit(node.nodes[1])
        
        # Ensure both operands are Variable instances
        if not isinstance(left, Variable):
            left = Variable(left)
        if not isinstance(right, Variable):
            right = Variable(right)

        # Handle different type combinations
        if left.type == "number" and right.type == "number":
            # For numeric addition, make sure we extract the numeric values properly
            # This is critical for recursive function results
            left_value = left.value.value if hasattr(left.value, 'value') else 0
            right_value = right.value.value if hasattr(right.value, 'value') else 0
            return Variable(left_value + right_value)
        elif left.type == "string" and right.type == "string":
            return Variable(left.value.value + right.value.value)
        elif left.type == "list" and right.type == "list":
            return Variable(left.value.values + right.value.values)
        else:
            # Convert to string for mixed types
            return Variable(str(left) + str(right))

    def visit_subtract(self, node):
        """Visit a subtraction node"""
        left = self.visit(node.nodes[0])
        right = self.visit(node.nodes[1])

        if left.type != "number" or right.type != "number":
            raise Exception("Cannot subtract non-number values")

        return Variable(left.value.value - right.value.value)

    def visit_concat(self, node):
        """Visit a string concatenation node (&)"""
        left = self.visit(node.nodes[0])
        right = self.visit(node.nodes[1])

        # Ensure both operands are Variable instances
        if not isinstance(left, Variable):
            left = Variable(left)
        if not isinstance(right, Variable):
            right = Variable(right)

        # Convert both operands to strings and concatenate
        left_str = str(left)
        right_str = str(right)

        return Variable(left_str + right_str)

    def visit_multiply(self, node):
        """Visit a multiplication node"""
        left = self.visit(node.nodes[0])
        right = self.visit(node.nodes[1])

        # Handle different type combinations
        if left.type == "number" and right.type == "number":
            return Variable(left.value.value * right.value.value)
        elif left.type == "string" and right.type == "number":
            # Repeat string
            return Variable(left.value.value * int(right.value.value))
        elif left.type == "number" and right.type == "string":
            # Repeat string
            return Variable(right.value.value * int(left.value.value))
        elif left.type == "list" and right.type == "number":
            # Repeat list
            return Variable(left.value.values * int(right.value.value))
        else:
            raise Exception("Invalid operands for multiplication")

    def visit_divide(self, node):
        """Visit a division node"""
        left = self.visit(node.nodes[0])
        right = self.visit(node.nodes[1])

        if left.type != "number" or right.type != "number":
            raise Exception("Cannot divide non-number values")

        if right.value.value == 0:
            raise Exception("Division by zero")

        return Variable(left.value.value / right.value.value)

    def visit_power(self, node):
        """Visit a power node"""
        left = self.visit(node.nodes[0])
        right = self.visit(node.nodes[1])

        if left.type != "number" or right.type != "number":
            raise Exception("Cannot perform power operation on non-number values")

        return Variable(left.value.value ** right.value.value)

    def visit_modulo(self, node):
        """Visit a modulo node"""
        left = self.visit(node.nodes[0])
        right = self.visit(node.nodes[1])

        if left.type != "number" or right.type != "number":
            raise Exception("Cannot perform modulo operation on non-number values")

        if right.value.value == 0:
            raise Exception("Modulo by zero")

        return Variable(left.value.value % right.value.value)

    def visit_int_divide(self, node):
        """Visit an integer division node"""
        left = self.visit(node.nodes[0])
        right = self.visit(node.nodes[1])

        if left.type != "number" or right.type != "number":
            raise Exception("Cannot perform integer division on non-number values")

        if right.value.value == 0:
            raise Exception("Division by zero")

        return Variable(int(left.value.value // right.value.value))

    def visit_remainder(self, node):
        """Visit a remainder node (REM operation)"""
        left = self.visit(node.nodes[0])
        right = self.visit(node.nodes[1])

        if left.type != "number" or right.type != "number":
            raise Exception("Cannot perform remainder operation on non-number values")

        if right.value.value == 0:
            raise Exception("Remainder by zero")

        return Variable(left.value.value % right.value.value)

    def visit_plus(self, node):
        """Visit a unary plus node"""
        value = self.visit(node.nodes[0])

        if value.type != "number":
            raise Exception("Cannot apply unary plus to non-number value")

        return value  # No change needed for unary plus

    def visit_minus(self, node):
        """Visit a unary minus node"""
        value = self.visit(node.nodes[0])

        if value.type != "number":
            raise Exception("Cannot apply unary minus to non-number value")

        return Variable(-value.value.value)

    def visit_ee(self, node):
        """Visit an equals equals node"""
        left = self.visit(node.nodes[0])
        right = self.visit(node.nodes[1])
        
        # Ensure both are Variable instances
        if not isinstance(left, Variable):
            left = Variable(left)
        if not isinstance(right, Variable):
            right = Variable(right)
        
        # Special case for equality comparison
        if left.type == "number" and right.type == "number":
            # Extract the actual numeric values for comparison
            left_value = left.value.value if hasattr(left.value, 'value') else 0
            right_value = right.value.value if hasattr(right.value, 'value') else 0
            is_equal = left_value == right_value
        elif left.type == "string" and right.type == "string":
            left_value = left.value.value if hasattr(left.value, 'value') else ""
            right_value = right.value.value if hasattr(right.value, 'value') else ""
            is_equal = left_value == right_value
        else:
            # Different types are never equal
            is_equal = False

        result = Variable(1.0 if is_equal else 0.0)
        result.is_boolean = True
        result.boolean_name = "TRUE" if is_equal else "FALSE"
        return result

    def visit_ne(self, node):
        """Visit a not equals node"""
        left = self.visit(node.nodes[0])
        right = self.visit(node.nodes[1])
        
        # Ensure both are Variable instances
        if not isinstance(left, Variable):
            left = Variable(left)
        if not isinstance(right, Variable):
            right = Variable(right)
        
        # Special case for inequality comparison
        if left.type == "number" and right.type == "number":
            left_value = left.value.value if hasattr(left.value, 'value') else 0
            right_value = right.value.value if hasattr(right.value, 'value') else 0
            is_not_equal = left_value != right_value
        elif left.type == "string" and right.type == "string":
            left_value = left.value.value if hasattr(left.value, 'value') else ""
            right_value = right.value.value if hasattr(right.value, 'value') else ""
            is_not_equal = left_value != right_value
        else:
            # Different types are always not equal
            is_not_equal = True

        result = Variable(1.0 if is_not_equal else 0.0)
        result.is_boolean = True
        result.boolean_name = "TRUE" if is_not_equal else "FALSE"
        return result

    def visit_lt(self, node):
        """Visit a less than node"""
        left = self.visit(node.nodes[0])
        right = self.visit(node.nodes[1])
        
        # Ensure both are Variable instances
        if not isinstance(left, Variable):
            left = Variable(left)
        if not isinstance(right, Variable):
            right = Variable(right)

        # Handle different type combinations with proper value extraction
        if left.type == "number" and right.type == "number":
            # Extract the actual numeric values for comparison
            left_value = left.value.value if hasattr(left.value, 'value') else 0
            right_value = right.value.value if hasattr(right.value, 'value') else 0
            is_less_than = left_value < right_value
        elif left.type == "string" and right.type == "string":
            left_value = left.value.value if hasattr(left.value, 'value') else ""
            right_value = right.value.value if hasattr(right.value, 'value') else ""
            is_less_than = left_value < right_value
        else:
            raise Exception("Cannot compare different types")

        result = Variable(1.0 if is_less_than else 0.0)
        result.is_boolean = True
        result.boolean_name = "TRUE" if is_less_than else "FALSE"
        return result

    def visit_gt(self, node):
        """Visit a greater than node"""
        left = self.visit(node.nodes[0])
        right = self.visit(node.nodes[1])
        
        # Ensure both are Variable instances
        if not isinstance(left, Variable):
            left = Variable(left)
        if not isinstance(right, Variable):
            right = Variable(right)

        # Handle different type combinations with proper value extraction
        if left.type == "number" and right.type == "number":
            # Extract the actual numeric values for comparison
            left_value = left.value.value if hasattr(left.value, 'value') else 0
            right_value = right.value.value if hasattr(right.value, 'value') else 0
            is_greater_than = left_value > right_value
        elif left.type == "string" and right.type == "string":
            left_value = left.value.value if hasattr(left.value, 'value') else ""
            right_value = right.value.value if hasattr(right.value, 'value') else ""
            is_greater_than = left_value > right_value
        else:
            raise Exception("Cannot compare different types")

        result = Variable(1.0 if is_greater_than else 0.0)
        result.is_boolean = True
        result.boolean_name = "TRUE" if is_greater_than else "FALSE"
        return result

    def visit_lte(self, node):
        """Visit a less than or equal node"""
        left = self.visit(node.nodes[0])
        right = self.visit(node.nodes[1])
        
        # Ensure both are Variable instances
        if not isinstance(left, Variable):
            left = Variable(left)
        if not isinstance(right, Variable):
            right = Variable(right)

        # Handle different type combinations with proper value extraction
        if left.type == "number" and right.type == "number":
            # Extract the actual numeric values for comparison
            left_value = left.value.value if hasattr(left.value, 'value') else 0
            right_value = right.value.value if hasattr(right.value, 'value') else 0
            is_less_than_or_equal = left_value <= right_value
        elif left.type == "string" and right.type == "string":
            left_value = left.value.value if hasattr(left.value, 'value') else ""
            right_value = right.value.value if hasattr(right.value, 'value') else ""
            is_less_than_or_equal = left_value <= right_value
        else:
            raise Exception("Cannot compare different types")

        result = Variable(1.0 if is_less_than_or_equal else 0.0)
        result.is_boolean = True
        result.boolean_name = "TRUE" if is_less_than_or_equal else "FALSE"
        return result

    def visit_gte(self, node):
        """Visit a greater than or equal node"""
        left = self.visit(node.nodes[0])
        right = self.visit(node.nodes[1])
        
        # Ensure both are Variable instances
        if not isinstance(left, Variable):
            left = Variable(left)
        if not isinstance(right, Variable):
            right = Variable(right)

        # Handle different type combinations with proper value extraction
        if left.type == "number" and right.type == "number":
            # Extract the actual numeric values for comparison
            left_value = left.value.value if hasattr(left.value, 'value') else 0
            right_value = right.value.value if hasattr(right.value, 'value') else 0
            is_greater_than_or_equal = left_value >= right_value
        elif left.type == "string" and right.type == "string":
            left_value = left.value.value if hasattr(left.value, 'value') else ""
            right_value = right.value.value if hasattr(right.value, 'value') else ""
            is_greater_than_or_equal = left_value >= right_value
        else:
            raise Exception("Cannot compare different types")

        result = Variable(1.0 if is_greater_than_or_equal else 0.0)
        result.is_boolean = True
        result.boolean_name = "TRUE" if is_greater_than_or_equal else "FALSE"
        return result

    def visit_matches(self, node):
        """
        Visit a MATCHES node

        Syntax: text matches "pattern"

        Performs pattern matching with Frogbit's ~(varname) capture syntax.
        If the match succeeds, captured variables are automatically created in the current scope.
        Returns 1 (true) if match succeeds, 0 (false) otherwise.
        """
        from .pattern_matcher import PatternMatcher

        # Get the text to match (left side)
        text_var = self.visit(node.nodes[0])

        # Ensure it's a Variable
        if not isinstance(text_var, Variable):
            text_var = Variable(text_var)

        # Extract the text string
        if text_var.type == "string":
            text = text_var.value.value if hasattr(text_var.value, 'value') else str(text_var.value)
        else:
            text = str(text_var.value)

        # Get the pattern (right side)
        pattern_var = self.visit(node.nodes[1])

        # Ensure it's a Variable
        if not isinstance(pattern_var, Variable):
            pattern_var = Variable(pattern_var)

        # Extract the pattern string
        if pattern_var.type == "string":
            pattern = pattern_var.value.value if hasattr(pattern_var.value, 'value') else str(pattern_var.value)
        else:
            pattern = str(pattern_var.value)

        # Perform the match
        captures = PatternMatcher.match(text, pattern)

        if captures is not None:
            # Match succeeded - create captured variables in current scope
            for var_name, var_value in captures.items():
                self.current_symbol_table.set(var_name, Variable(var_value))

            # Return true
            result = Variable(1.0)
            result.is_boolean = True
            result.boolean_name = "TRUE"
            return result
        else:
            # Match failed - return false
            result = Variable(0.0)
            result.is_boolean = True
            result.boolean_name = "FALSE"
            return result

    def visit_method_call(self, node):
        """
        Visit a METHOD_CALL node

        Handles method-style syntax like:
            line beginsWith "prefix"
            str exceptLast n
            str withAll "old" replacedBy "new"
        """
        method_name = node.name

        # Get the object (first argument)
        obj_var = self.visit(node.nodes[0])

        # Ensure it's a Variable
        if not isinstance(obj_var, Variable):
            obj_var = Variable(obj_var)

        # Extract the string value
        if obj_var.type == "string":
            obj_str = obj_var.value.value if hasattr(obj_var.value, 'value') else str(obj_var.value)
        else:
            obj_str = str(obj_var.value)

        # String methods
        if method_name == 'BEGINSWITH':
            # Check if string starts with prefix
            prefix_var = self.visit(node.nodes[1])
            prefix = self._variable_to_string(prefix_var)

            result = Variable(1.0 if obj_str.startswith(prefix) else 0.0)
            result.is_boolean = True
            result.boolean_name = "TRUE" if obj_str.startswith(prefix) else "FALSE"
            return result

        elif method_name == 'CONTAINS':
            # Check if string contains substring
            substring_var = self.visit(node.nodes[1])
            substring = self._variable_to_string(substring_var)

            result = Variable(1.0 if substring in obj_str else 0.0)
            result.is_boolean = True
            result.boolean_name = "TRUE" if substring in obj_str else "FALSE"
            return result

        elif method_name == 'EXCEPTLAST':
            # Return all but last n characters
            n_var = self.visit(node.nodes[1])
            n = int(n_var.value.value if hasattr(n_var.value, 'value') else n_var.value)

            if n <= 0:
                return Variable(obj_str)
            else:
                return Variable(obj_str[:-n] if n < len(obj_str) else "")

        elif method_name == 'EXCEPTFIRST':
            # Return all but first n characters
            n_var = self.visit(node.nodes[1])
            n = int(n_var.value.value if hasattr(n_var.value, 'value') else n_var.value)

            if n <= 0:
                return Variable(obj_str)
            else:
                return Variable(obj_str[n:])

        elif method_name == 'WITHALL':
            # Replace all occurrences of old with new
            old_var = self.visit(node.nodes[1])
            new_var = self.visit(node.nodes[2])

            old_str = self._variable_to_string(old_var)
            new_str = self._variable_to_string(new_var)

            result_str = obj_str.replace(old_str, new_str)
            return Variable(result_str)

        elif method_name == 'WITHFIRST':
            # Replace first occurrence of old with new
            old_var = self.visit(node.nodes[1])
            new_var = self.visit(node.nodes[2])

            old_str = self._variable_to_string(old_var)
            new_str = self._variable_to_string(new_var)

            result_str = obj_str.replace(old_str, new_str, 1)
            return Variable(result_str)

        elif method_name == 'TRIM':
            # Remove leading and trailing whitespace
            return Variable(obj_str.strip())

        elif method_name == 'LASTWORD':
            # Get the last word
            words = obj_str.split()
            return Variable(words[-1] if words else "")

        elif method_name == 'FIRSTWORD':
            # Get the first word
            words = obj_str.split()
            return Variable(words[0] if words else "")

        # File/path methods
        elif method_name == 'FILEEXISTS':
            # Check if file exists
            import os
            result = Variable(1.0 if os.path.exists(obj_str) else 0.0)
            result.is_boolean = True
            result.boolean_name = "TRUE" if os.path.exists(obj_str) else "FALSE"
            return result

        elif method_name == 'DIRECTORYOF':
            # Get directory part of path
            import os
            return Variable(os.path.dirname(obj_str))

        elif method_name == 'NAMEOF':
            # Get filename part of path
            import os
            return Variable(os.path.basename(obj_str))

        elif method_name == 'EXTENSIONOF':
            # Get extension of path
            import os
            _, ext = os.path.splitext(obj_str)
            return Variable(ext)

        else:
            raise Exception(f"Unknown method: {method_name}")

    def visit_and(self, node):
        """Visit an AND node"""
        left = self.visit(node.nodes[0])

        # Short circuit evaluation
        if left.type == "number" and left.value.value == 0:
            result = Variable(0.0)
            result.is_boolean = True
            result.boolean_name = "FALSE"
            return result

        right = self.visit(node.nodes[1])

        if left.type != "number" or right.type != "number":
            raise Exception("AND operation requires number operands")

        result = Variable(1.0 if left.value.value != 0 and right.value.value != 0 else 0.0)
        result.is_boolean = True
        result.boolean_name = "TRUE" if result.value.value == 1.0 else "FALSE"
        return result

    def visit_or(self, node):
        """Visit an OR node"""
        left = self.visit(node.nodes[0])

        # Short circuit evaluation
        if left.type == "number" and left.value.value != 0:
            result = Variable(1.0)
            result.is_boolean = True
            result.boolean_name = "TRUE"
            return result

        right = self.visit(node.nodes[1])

        if left.type != "number" or right.type != "number":
            raise Exception("OR operation requires number operands")

        result = Variable(1.0 if left.value.value != 0 or right.value.value != 0 else 0.0)
        result.is_boolean = True
        result.boolean_name = "TRUE" if result.value.value == 1.0 else "FALSE"
        return result

    def visit_not(self, node):
        """Visit a NOT node"""
        value = self.visit(node.nodes[0])

        if value.type != "number":
            raise Exception("NOT operation requires a number operand")

        result = Variable(1.0 if value.value.value == 0 else 0.0)
        result.is_boolean = True
        result.boolean_name = "TRUE" if result.value.value == 1.0 else "FALSE"
        return result

    def visit_if(self, node):
        """Visit an IF node"""
        condition = self.visit(node.nodes[0])

        if condition.type != "number":
            raise Exception("IF condition must evaluate to a number")

        if condition.value.value != 0:
            return self.visit(node.nodes[1])  # Execute the if block

        return Variable()  # Return nothing if condition is false

    def visit_if_else(self, node):
        """Visit an IF-ELSE node"""
        condition = self.visit(node.nodes[0])

        if condition.type != "number":
            raise Exception("IF condition must evaluate to a number")

        if condition.value.value != 0:
            return self.visit(node.nodes[1])  # Execute the if block
        else:
            return self.visit(node.nodes[2])  # Execute the else block

    def visit_for(self, node):
        """Visit a FOR loop node"""
        var_name = node.name
        start_val = self.visit(node.nodes[0])
        end_val = self.visit(node.nodes[1])
        step_val = self.visit(node.nodes[2])
        body = node.nodes[3]

        if start_val.type != "number" or end_val.type != "number" or step_val.type != "number":
            raise Exception("FOR loop values must be numbers")

        self.current_symbol_table.set(var_name, start_val)
        last_value = Variable()

        # Different loop behavior based on step direction
        if step_val.value.value >= 0:
            while self.current_symbol_table.get(var_name).value.value <= end_val.value.value:
                try:
                    last_value = self.visit(body)
                except ContinueLoop:
                    # AGAIN: continue to next iteration
                    pass
                except BreakLoop:
                    # LEAVE: exit loop
                    break

                # Check if a return was requested
                if self.return_value is not None:
                    return self.return_value

                # Increment counter
                current_val = self.current_symbol_table.get(var_name).value.value
                self.current_symbol_table.set(var_name,
                                            Variable(current_val + step_val.value.value))
        else:
            while self.current_symbol_table.get(var_name).value.value >= end_val.value.value:
                try:
                    last_value = self.visit(body)
                except ContinueLoop:
                    # AGAIN: continue to next iteration
                    pass
                except BreakLoop:
                    # LEAVE: exit loop
                    break

                # Check if a return was requested
                if self.return_value is not None:
                    return self.return_value

                # Decrement counter
                current_val = self.current_symbol_table.get(var_name).value.value
                self.current_symbol_table.set(var_name,
                                            Variable(current_val + step_val.value.value))

        return last_value

    def visit_for_each_line(self, node):
        """
        Visit a FOR EACH LINE loop node

        Syntax: for each line [from streamName]

        Reads lines from a stream and executes the body for each line,
        automatically setting the 'line' variable.
        """
        stream_name = node.name  # None for implicit, or stream name
        body = node.nodes[0]

        last_value = Variable()

        # Loop while there are more lines in the stream
        while self.stream_manager.has_more_lines(stream_name):
            # Read the next line and set the 'line' variable
            line_text = self.stream_manager.read_line(stream_name)

            if line_text is None:
                break  # End of file

            # Set the 'line' implicit variable
            self.current_symbol_table.set("line", Variable(line_text))

            # Execute the loop body
            try:
                last_value = self.visit(body)
            except ContinueLoop:
                # AGAIN: continue to next iteration
                continue
            except BreakLoop:
                # LEAVE: exit loop
                break

            # Check if a return was requested
            if self.return_value is not None:
                return self.return_value

        return last_value

    def visit_for_each_file(self, node):
        """
        Visit a FOR EACH FILE loop node

        Syntax: for each file "pattern" [in directory]

        Iterates over files matching a pattern, automatically setting
        the 'filePath' variable.
        """
        import glob
        import os

        # Get the pattern
        pattern_node = node.nodes[0]
        pattern = self.visit(pattern_node)
        if pattern.type != "string":
            raise Exception("File pattern must be a string")
        pattern_str = str(pattern.value)

        # Get the directory (if specified)
        directory_node = node.nodes[1]
        if directory_node:
            directory = self.visit(directory_node)
            if directory.type != "string":
                raise Exception("Directory must be a string")
            directory_str = str(directory.value)
        else:
            directory_str = "."  # Current directory

        # Combine directory and pattern
        full_pattern = os.path.join(directory_str, pattern_str)

        # Get matching files
        matching_files = glob.glob(full_pattern)

        body = node.nodes[2]
        last_value = Variable()

        # Loop over each matching file
        for file_path in matching_files:
            # Set the 'filePath' implicit variable
            self.current_symbol_table.set("filePath", Variable(file_path))

            # Execute the loop body
            try:
                last_value = self.visit(body)
            except ContinueLoop:
                # AGAIN: continue to next iteration
                continue
            except BreakLoop:
                # LEAVE: exit loop
                break

            # Check if a return was requested
            if self.return_value is not None:
                return self.return_value

        return last_value

    def visit_copy_lines(self, node):
        """
        Visit a COPY LINES node

        Syntax: copy lines [from stream] [to stream] where/until condition

        Copies lines from input stream to output stream while/until condition is met.
        """
        # Extract parameters
        from_node = node.nodes[0] if len(node.nodes) > 0 else None
        to_node = node.nodes[1] if len(node.nodes) > 1 else None
        condition = node.nodes[2] if len(node.nodes) > 2 else None
        condition_type_node = node.nodes[3] if len(node.nodes) > 3 else None

        from_stream = from_node.name if from_node and from_node.name else None
        to_stream = to_node.name if to_node and to_node.name else None
        condition_type = condition_type_node.name if condition_type_node else 'WHERE'

        # Loop through lines
        while self.stream_manager.has_more_lines(from_stream):
            # Read the next line
            line_text = self.stream_manager.read_line(from_stream)

            if line_text is None:
                break  # End of file

            # Set the 'line' implicit variable
            self.current_symbol_table.set("line", Variable(line_text))

            # Evaluate the condition
            cond_value = self.visit(condition)

            if cond_value.type != "number":
                raise Exception("COPY LINES condition must evaluate to a number")

            # Extract the actual numeric value
            num_value = cond_value.value.value if hasattr(cond_value.value, 'value') else cond_value.value
            is_true = num_value != 0

            if condition_type == 'WHERE':
                # Copy if condition is true
                if is_true:
                    self.stream_manager.write_line(line_text, to_stream)
            elif condition_type == 'UNTIL':
                # Copy until condition is true, then stop
                if is_true:
                    break
                self.stream_manager.write_line(line_text, to_stream)

        return Variable()

    def visit_skip_lines(self, node):
        """
        Visit a SKIP LINES node

        Syntax: skip lines [from stream] until condition

        Skips lines until the condition is true, then stops.
        Sets the 'found' variable to 1 if a matching line was found, 0 otherwise.
        """
        # Extract parameters
        from_node = node.nodes[0] if len(node.nodes) > 0 else None
        condition = node.nodes[1] if len(node.nodes) > 1 else None

        from_stream = from_node.name if from_node and from_node.name else None

        found = False

        # Loop through lines
        while self.stream_manager.has_more_lines(from_stream):
            # Read the next line
            line_text = self.stream_manager.read_line(from_stream)

            if line_text is None:
                break  # End of file

            # Set the 'line' implicit variable
            self.current_symbol_table.set("line", Variable(line_text))

            # Evaluate the condition
            cond_value = self.visit(condition)

            if cond_value.type != "number":
                raise Exception("SKIP LINES condition must evaluate to a number")

            # Extract the actual numeric value
            num_value = cond_value.value.value if hasattr(cond_value.value, 'value') else cond_value.value
            is_true = num_value != 0

            # Stop when condition is true
            if is_true:
                found = True
                break

        # Set the 'found' implicit variable
        self.current_symbol_table.set("found", Variable(1 if found else 0))

        return Variable()

    def visit_while(self, node):
        """Visit a WHILE loop node"""
        condition = node.nodes[0]
        body = node.nodes[1]
        last_value = Variable()

        while True:
            cond_value = self.visit(condition)

            if cond_value.type != "number":
                raise Exception("WHILE condition must evaluate to a number")

            if cond_value.value.value == 0:
                break

            try:
                last_value = self.visit(body)
            except ContinueLoop:
                # AGAIN: continue to next iteration
                continue
            except BreakLoop:
                # LEAVE: exit loop
                break

            # Check if a return was requested
            if self.return_value is not None:
                return self.return_value

        return last_value

    def visit_do_loop(self, node):
        """Visit a DO...LOOP node (infinite loop, exit with LEAVE)"""
        body = node.nodes[0]
        last_value = Variable()

        while True:
            try:
                last_value = self.visit(body)
            except ContinueLoop:
                # AGAIN: continue to next iteration
                continue
            except BreakLoop:
                # LEAVE: exit the loop
                break

            # Check if a return was requested
            if self.return_value is not None:
                return self.return_value

        return last_value

    def visit_do_until(self, node):
        """Visit a DO UNTIL...LOOP node (pre-test until loop)"""
        condition = node.nodes[0]
        body = node.nodes[1]
        last_value = Variable()

        while True:
            # Check condition first (pre-test)
            cond_value = self.visit(condition)

            if cond_value.type != "number":
                raise Exception("DO UNTIL condition must evaluate to a number")

            # Exit if condition is true (opposite of WHILE)
            if cond_value.value.value != 0:
                break

            try:
                last_value = self.visit(body)
            except ContinueLoop:
                # AGAIN: continue to next iteration
                continue
            except BreakLoop:
                # LEAVE: exit the loop
                break

            # Check if a return was requested
            if self.return_value is not None:
                return self.return_value

        return last_value

    def visit_do_loop_while(self, node):
        """Visit a DO...LOOP WHILE node (post-test while loop)"""
        body = node.nodes[0]
        condition = node.nodes[1]
        last_value = Variable()

        while True:
            # Execute body first (post-test)
            try:
                last_value = self.visit(body)
            except ContinueLoop:
                # AGAIN: continue to next iteration
                pass
            except BreakLoop:
                # LEAVE: exit the loop
                break

            # Check if a return was requested
            if self.return_value is not None:
                return self.return_value

            # Check condition after body
            cond_value = self.visit(condition)

            if cond_value.type != "number":
                raise Exception("DO LOOP WHILE condition must evaluate to a number")

            # Exit if condition is false
            if cond_value.value.value == 0:
                break

        return last_value

    def visit_block(self, node):
        """Visit a block of code"""
        last_value = Variable()

        for statement in node.nodes:
            last_value = self.visit(statement)

            # Check if a return was requested
            if self.return_value is not None:
                return self.return_value

        return last_value

    # REMOVED: visit_def() - Frogbit has no user-defined functions

    # REMOVED: visit_function_call() - Frogbit has no user-defined functions
    # Built-in functions are still supported via handle_builtin_function()

    def handle_builtin_function(self, func_name, node):
        """Handle built-in functions like sizeof, toNum, min, max"""
        # Evaluate function arguments
        arg_values = []
        if node.nodes:
            for arg_node in node.nodes:
                arg_values.append(self.visit(arg_node))

        if func_name == 'sizeof':
            if len(arg_values) != 1:
                raise Exception(f"sizeof() expects 1 argument, got {len(arg_values)}")

            arg = arg_values[0]
            if arg.type == "string":
                return Variable(len(str(arg.value)))
            elif arg.type == "list":
                return Variable(len(arg.value.values))
            else:
                raise Exception(f"sizeof() not supported for type {arg.type}")

        elif func_name == 'LENGTH':
            if len(arg_values) != 1:
                raise Exception(f"LENGTH() expects 1 argument, got {len(arg_values)}")

            arg = arg_values[0]
            if arg.type == "string":
                return Variable(len(str(arg.value)))
            else:
                raise Exception(f"LENGTH() only supports strings, got {arg.type}")

        elif func_name == 'MID':
            if len(arg_values) != 3:
                raise Exception(f"MID() expects 3 arguments, got {len(arg_values)}")

            string_arg = arg_values[0]
            start_arg = arg_values[1]
            length_arg = arg_values[2]

            if string_arg.type != "string":
                raise Exception(f"MID() first argument must be a string, got {string_arg.type}")
            if start_arg.type != "number":
                raise Exception(f"MID() second argument must be a number, got {start_arg.type}")
            if length_arg.type != "number":
                raise Exception(f"MID() third argument must be a number, got {length_arg.type}")

            string_val = str(string_arg.value)
            start_pos = int(start_arg.value.value) - 1  # Convert to 0-based indexing
            length = int(length_arg.value.value)

            # Bounds checking
            if start_pos < 0:
                start_pos = 0
            if start_pos >= len(string_val):
                return Variable("")

            end_pos = start_pos + length
            if end_pos > len(string_val):
                end_pos = len(string_val)

            result = string_val[start_pos:end_pos]
            return Variable(result)

        elif func_name == 'LCASE':
            if len(arg_values) != 1:
                raise Exception(f"LCASE() expects 1 argument, got {len(arg_values)}")

            arg = arg_values[0]
            if arg.type == "string":
                char_val = str(arg.value)
                return Variable(char_val.lower())
            else:
                raise Exception(f"LCASE() only supports strings/characters, got {arg.type}")

        elif func_name == 'UCASE':
            if len(arg_values) != 1:
                raise Exception(f"UCASE() expects 1 argument, got {len(arg_values)}")

            arg = arg_values[0]
            if arg.type == "string":
                char_val = str(arg.value)
                return Variable(char_val.upper())
            else:
                raise Exception(f"UCASE() only supports strings/characters, got {arg.type}")

        elif func_name == 'VAL':
            if len(arg_values) != 1:
                raise Exception(f"VAL() expects 1 argument, got {len(arg_values)}")

            arg = arg_values[0]
            if arg.type == "string":
                string_val = str(arg.value).strip()
                try:
                    # Try to convert to number - preserve INTEGER vs REAL distinction
                    if '.' in string_val or 'e' in string_val.lower() or 'E' in string_val:
                        # Contains decimal point or scientific notation -> REAL
                        return Variable(float(string_val))
                    else:
                        # No decimal point -> INTEGER
                        return Variable(int(string_val))
                except ValueError:
                    raise Exception(f"VAL() cannot convert '{string_val}' to a number")
            else:
                raise Exception(f"VAL() only supports strings, got {arg.type}")

        elif func_name == 'STR':
            if len(arg_values) != 1:
                raise Exception(f"STR() expects 1 argument, got {len(arg_values)}")

            arg = arg_values[0]
            if arg.type == "number":
                # Convert number to string, preserving INTEGER vs REAL format
                num_val = arg.value.value
                if isinstance(num_val, int):
                    # INTEGER -> string without decimal point
                    return Variable(str(num_val))
                elif isinstance(num_val, float) and num_val.is_integer():
                    # Float that represents an integer -> show as integer
                    return Variable(str(int(num_val)))
                else:
                    # REAL -> string with decimal representation
                    return Variable(str(num_val))
            else:
                raise Exception(f"STR() only supports numbers, got {arg.type}")

        elif func_name == 'RND':
            if len(arg_values) != 0:
                raise Exception(f"RND() expects 0 arguments, got {len(arg_values)}")

            # Return a random REAL number between 0.0 and 1.0
            return Variable(random.random())

        elif func_name == 'RAND':
            if len(arg_values) != 1:
                raise Exception(f"RAND() expects 1 argument, got {len(arg_values)}")

            arg = arg_values[0]
            if arg.type == "number":
                max_val = int(arg.value.value)
                if max_val <= 0:
                    raise Exception(f"RAND() argument must be positive, got {max_val}")

                # Return a random INTEGER between 0 and max_val-1
                return Variable(random.randint(0, max_val - 1))
            else:
                raise Exception(f"RAND() only supports numbers, got {arg.type}")

        elif func_name == 'toNum':
            if len(arg_values) != 1:
                raise Exception(f"toNum() expects 1 argument, got {len(arg_values)}")

            arg = arg_values[0]
            try:
                if arg.type == "string":
                    # Try to convert string to number
                    num_str = str(arg.value)
                    if '.' in num_str:
                        return Variable(float(num_str))
                    else:
                        return Variable(int(num_str))
                elif arg.type == "number":
                    return arg  # Already a number
                else:
                    raise Exception(f"Cannot convert {arg.type} to number")
            except ValueError:
                raise Exception(f"Cannot convert '{arg.value}' to number")

        elif func_name == 'min':
            if len(arg_values) != 1:
                raise Exception(f"min() expects 1 argument (list), got {len(arg_values)}")

            arg = arg_values[0]
            if arg.type != "list":
                raise Exception(f"min() expects a list, got {arg.type}")

            values = arg.value.values
            if not values:
                raise Exception("min() called on empty list")

            min_val = values[0]
            for val in values[1:]:
                if val.type == "number" and min_val.type == "number":
                    if val.value.value < min_val.value.value:
                        min_val = val
                else:
                    raise Exception("min() requires all list elements to be numbers")

            return min_val

        elif func_name == 'max':
            if len(arg_values) != 1:
                raise Exception(f"max() expects 1 argument (list), got {len(arg_values)}")

            arg = arg_values[0]
            if arg.type != "list":
                raise Exception(f"max() expects a list, got {arg.type}")

            values = arg.value.values
            if not values:
                raise Exception("max() called on empty list")

            max_val = values[0]
            for val in values[1:]:
                if val.type == "number" and max_val.type == "number":
                    if val.value.value > max_val.value.value:
                        max_val = val
                else:
                    raise Exception("max() requires all list elements to be numbers")

            return max_val

        elif func_name == 'append':
            if len(arg_values) != 2:
                raise Exception(f"append() expects 2 arguments (list, item), got {len(arg_values)}")

            list_arg = arg_values[0]
            item_arg = arg_values[1]

            if list_arg.type != "list":
                raise Exception(f"append() expects a list as first argument, got {list_arg.type}")

            # Add the item to the list
            list_arg.value.values.append(item_arg)

            # Return the modified list
            return list_arg

        else:
            raise Exception(f"Unknown built-in function: {func_name}")

    def visit_print(self, node):
        """Visit a PRINT node"""
        values = []

        for arg_node in node.nodes:
            value = self.visit(arg_node)
            values.append(str(value))

        output = " ".join(values)
        self.output_text += output + "\n"
        return Variable()

    def visit_input(self, node):
        """Visit an INPUT node"""
        # This will be overridden by the GUI component
        # Default implementation for testing
        var_name = node.name

        # Check if this is array access
        if hasattr(node, 'nodes') and node.nodes:
            # This is array access: INPUT arr[index]
            result = input(f"Enter value for {var_name}[...]: ")

            # INPUT always returns string data - it's the programmer's responsibility
            # to convert to other types using conversion functions if needed
            value = Variable(result)

            # Handle array assignment
            if not self.current_symbol_table.has(var_name):
                raise Exception(f"Array '{var_name}' not defined")

            array_var = self.current_symbol_table.get(var_name)

            if array_var.type != "list":
                raise Exception(f"'{var_name}' is not an array")

            # Get the array data
            array_data = array_var.value.values

            # Calculate the index
            if len(node.nodes) == 1:
                # One-dimensional array
                index_val = self.visit(node.nodes[0])
                if index_val.type != "number":
                    raise Exception("Array index must be a number")

                user_index = int(index_val.value.value)

                # Handle array bounds if available
                if hasattr(array_var, 'array_start') and hasattr(array_var, 'array_end'):
                    array_start = array_var.array_start
                    array_end = array_var.array_end

                    if user_index < array_start or user_index > array_end:
                        raise Exception(f"Array index {user_index} out of bounds (valid range: {array_start}:{array_end})")

                    # Convert to 0-based indexing
                    index = user_index - array_start
                else:
                    # Fallback to old behavior (1-based indexing)
                    index = user_index - 1

                    if index < 0 or index >= len(array_data):
                        raise Exception(f"Array index {user_index} out of bounds")

                # Assign the input value to the array element
                array_data[index] = value

            elif len(node.nodes) == 2:
                # Two-dimensional array
                row_val = self.visit(node.nodes[0])
                col_val = self.visit(node.nodes[1])

                if row_val.type != "number" or col_val.type != "number":
                    raise Exception("Array indices must be numbers")

                row = int(row_val.value.value) - 1  # Convert to 0-based indexing
                col = int(col_val.value.value) - 1

                if row < 0 or row >= len(array_data):
                    raise Exception(f"Array row index {row + 1} out of bounds")

                if not isinstance(array_data[row], Variable) or array_data[row].type != "list":
                    raise Exception("Invalid 2D array structure")

                row_data = array_data[row].value.values

                if col < 0 or col >= len(row_data):
                    raise Exception(f"Array column index {col + 1} out of bounds")

                # Assign the input value to the array element
                row_data[col] = value

            else:
                raise Exception("Arrays with more than 2 dimensions not supported")

            return value
        else:
            # Simple variable INPUT
            result = input(f"Enter value for {var_name}: ")

            # INPUT always returns string data - it's the programmer's responsibility
            # to convert to other types using conversion functions if needed
            value = Variable(result)

            # Store the input value in the variable
            self.current_symbol_table.set(var_name, value)

            return value



    def visit_include(self, node):
        """Visit an INCLUDE node"""
        from .lexer import Lexer
        from .parser import Parser

        filename = node.name
        file_content = None
        error_message = ""

        # Paths to try in order:
        # 1. Absolute path if provided
        # 2. Relative to current working directory

        # Check if the path is absolute
        if os.path.isabs(filename):
            try:
                with open(filename, 'r') as file:
                    file_content = file.read()
            except Exception as e:
                error_message = f"Error reading file '{filename}': {str(e)}"
        else:
            # Try relative to current directory
            try:
                local_path = os.path.join(self.cwd, filename)
                with open(local_path, 'r') as file:
                    file_content = file.read()
            except Exception as local_error:
                error_message = f"Could not find '{filename}' in current directory: {str(local_error)}"

        if file_content is None:
            raise Exception(error_message)

        # Tokenize the included file
        lexer = Lexer(file_content)
        tokens = lexer.generate_tokens()

        # Parse the tokens
        parser = Parser(tokens)
        included_ast = parser.parse()

        # Execute the included code
        return self.visit(included_ast)

    # REMOVED: visit_return() - Frogbit has no user-defined functions

    # REMOVED: visit_case(), visit_case_item(), visit_case_otherwise()
    # Frogbit uses IF/ELSEIF/ELSE instead of CASE statements

    def visit_repeat_until(self, node):
        """Visit a REPEAT-UNTIL loop node"""
        body = node.nodes[0]
        condition = node.nodes[1]
        last_value = Variable()

        while True:
            # First execute the body
            try:
                last_value = self.visit(body)
            except ContinueLoop:
                # AGAIN was called - continue to next iteration
                pass
            except BreakLoop:
                # LEAVE was called - exit the loop
                break

            # Check if a return was requested
            if self.return_value is not None:
                return self.return_value

            # Then check the condition
            cond_value = self.visit(condition)

            if cond_value.type != "number":
                raise Exception("UNTIL condition must evaluate to a number")

            # If condition is true, exit the loop
            if cond_value.value.value != 0:
                break

        return last_value

    # REMOVED: visit_declare() and visit_constant()
    # Frogbit has no type system - all variables are dynamically typed

    def visit_array_access(self, node):
        """Visit an array access node"""
        var_name = node.name

        if not self.current_symbol_table.has(var_name):
            raise Exception(f"Array '{var_name}' not defined")

        array_var = self.current_symbol_table.get(var_name)

        # Support both arrays (lists) and string indexing
        if array_var.type == "string":
            # Handle string indexing
            if len(node.nodes) != 1:
                raise Exception("String indexing only supports one dimension")

            index_val = self.visit(node.nodes[0])
            if index_val.type != "number":
                raise Exception("String index must be a number")

            index = int(index_val.value.value) - 1  # Convert to 0-based indexing
            string_value = str(array_var.value)

            if index < 0 or index >= len(string_value):
                raise Exception(f"String index {index + 1} out of bounds")

            return Variable(string_value[index])

        elif array_var.type != "list":
            raise Exception(f"'{var_name}' is not an array or string")

        # Get the array data
        array_data = array_var.value.values

        # Calculate the index
        if len(node.nodes) == 1:
            # One-dimensional array
            index_val = self.visit(node.nodes[0])
            if index_val.type != "number":
                raise Exception("Array index must be a number")

            user_index = int(index_val.value.value)

            # Handle array bounds if available
            if hasattr(array_var, 'array_start') and hasattr(array_var, 'array_end'):
                array_start = array_var.array_start
                array_end = array_var.array_end

                if user_index < array_start or user_index > array_end:
                    raise Exception(f"Array index {user_index} out of bounds (valid range: {array_start}:{array_end})")

                # Convert to 0-based indexing
                index = user_index - array_start
            else:
                # Fallback to old behavior (1-based indexing)
                index = user_index - 1
                if index < 0 or index >= len(array_data):
                    raise Exception(f"Array index {user_index} out of bounds")

            return array_data[index]

        elif len(node.nodes) == 2:
            # Two-dimensional array
            row_val = self.visit(node.nodes[0])
            col_val = self.visit(node.nodes[1])

            if row_val.type != "number" or col_val.type != "number":
                raise Exception("Array indices must be numbers")

            row = int(row_val.value.value) - 1  # Convert to 0-based indexing
            col = int(col_val.value.value) - 1

            if row < 0 or row >= len(array_data):
                raise Exception(f"Array row index {row + 1} out of bounds")

            if not isinstance(array_data[row], Variable) or array_data[row].type != "list":
                raise Exception("Invalid 2D array structure")

            row_data = array_data[row].value.values

            if col < 0 or col >= len(row_data):
                raise Exception(f"Array column index {col + 1} out of bounds")

            return row_data[col]

        else:
            raise Exception("Arrays with more than 2 dimensions not supported")

    def visit_array_assign(self, node):
        """Visit an array assignment node"""
        var_name = node.name

        # Auto-create array if it doesn't exist (like trees do)
        if not self.current_symbol_table.has(var_name):
            # Create an empty array
            from .values import List
            self.current_symbol_table.set(var_name, Variable(List()))

        array_var = self.current_symbol_table.get(var_name)

        if array_var.type != "list":
            raise Exception(f"'{var_name}' is not an array")

        # Get the array data
        array_data = array_var.value.values

        # Get the value to assign (last node)
        value = self.visit(node.nodes[-1])

        # Calculate the index
        if len(node.nodes) == 2:  # 1 index + 1 value
            # One-dimensional array
            index_val = self.visit(node.nodes[0])
            if index_val.type != "number":
                raise Exception("Array index must be a number")

            user_index = int(index_val.value.value)

            # Handle array bounds if available
            if hasattr(array_var, 'array_start') and hasattr(array_var, 'array_end'):
                array_start = array_var.array_start
                array_end = array_var.array_end

                if user_index < array_start or user_index > array_end:
                    raise Exception(f"Array index {user_index} out of bounds (valid range: {array_start}:{array_end})")

                # Convert to 0-based indexing
                index = user_index - array_start
            else:
                # Fallback to old behavior (1-based indexing)
                index = user_index - 1

                # Expand array if necessary
                while index >= len(array_data):
                    array_data.append(Variable(0))

                if index < 0:
                    raise Exception(f"Array index {user_index} out of bounds")

            array_data[index] = value

        elif len(node.nodes) == 3:  # 2 indices + 1 value
            # Two-dimensional array
            row_val = self.visit(node.nodes[0])
            col_val = self.visit(node.nodes[1])

            if row_val.type != "number" or col_val.type != "number":
                raise Exception("Array indices must be numbers")

            row = int(row_val.value.value) - 1  # Convert to 0-based indexing
            col = int(col_val.value.value) - 1

            # Expand array if necessary
            while row >= len(array_data):
                array_data.append(Variable([]))

            if row < 0:
                raise Exception(f"Array row index {row + 1} out of bounds")

            # Ensure the row is a list
            if array_data[row].type != "list":
                array_data[row] = Variable([])

            row_data = array_data[row].value.values

            # Expand row if necessary
            while col >= len(row_data):
                row_data.append(Variable(0))

            if col < 0:
                raise Exception(f"Array column index {col + 1} out of bounds")

            row_data[col] = value

        else:
            raise Exception("Arrays with more than 2 dimensions not supported")

    def visit_tree_access(self, node):
        """
        Visit a tree access node: tree@key or tree@k1@k2@k3
        
        Returns the value at the key path, or empty string if not found
        """
        tree_name = node.name
        
        # Get the tree variable (or create if doesn't exist)
        if not self.current_symbol_table.has(tree_name):
            # Auto-create tree on first access
            from .values import Tree
            self.current_symbol_table.set(tree_name, Variable(Tree()))
        
        tree_var = self.current_symbol_table.get(tree_name)
        
        # Ensure it's a tree
        if tree_var.type != "tree":
            raise Exception(f"'{tree_name}' is not a tree")
        
        # Extract key path from nodes (they're STRING nodes)
        key_path = [key_node.name for key_node in node.nodes]
        
        # Get value from tree
        value = tree_var.value.get(key_path)
        
        # If not found, return empty string
        if value is None:
            return Variable("")
        
        # Value is stored as raw Python value, wrap in Variable
        return Variable(value)
    
    def visit_tree_assign(self, node):
        """
        Visit a tree assignment node: set tree@key = value
        
        Auto-creates the tree if it doesn't exist
        Auto-creates intermediate nodes as needed
        """
        tree_name = node.name
        
        # Get the tree variable (or create if doesn't exist)
        if not self.current_symbol_table.has(tree_name):
            # Auto-create tree
            from .values import Tree
            self.current_symbol_table.set(tree_name, Variable(Tree()))
        
        tree_var = self.current_symbol_table.get(tree_name)
        
        # Ensure it's a tree (or convert it)
        if tree_var.type != "tree":
            # Convert to tree
            from .values import Tree
            tree_var = Variable(Tree())
            self.current_symbol_table.set(tree_name, tree_var)
        
        # Extract key path from nodes (all but last are STRING nodes for keys)
        key_path = [key_node.name for key_node in node.nodes[:-1]]
        
        # Get the value to assign (last node)
        value = self.visit(node.nodes[-1])
        
        # Convert Variable to raw Python value for storage
        if value.type == "string":
            raw_value = value.value.value
        elif value.type == "number":
            raw_value = value.value.value
        elif value.type == "list":
            # Store list as-is for now
            raw_value = value.value
        else:
            raw_value = str(value)
        
        # Set value in tree
        tree_var.value.set(key_path, raw_value)
        
        return value

    def visit_again(self, node):
        """
        Visit an AGAIN node (continue loop)
        Raises ContinueLoop exception to restart current loop iteration
        """
        raise ContinueLoop()
    
    def visit_leave(self, node):
        """
        Visit a LEAVE node (break loop)
        Raises BreakLoop exception to exit current loop
        """
        raise BreakLoop()

    def _variable_to_string(self, var):
        """Helper method to convert a Variable to a string"""
        if not isinstance(var, Variable):
            var = Variable(var)

        if var.type == "string":
            return var.value.value if hasattr(var.value, 'value') else str(var.value)
        else:
            return str(var.value)

        return value

    # Frogbit File I/O visitor methods

    def visit_file_input(self, node):
        """
        Handle INPUT command: input "filename.txt" [to streamName]

        Opens a file for reading. If stream_name is provided, creates a named stream.
        Otherwise, uses the implicit input stream.
        """
        # Get the filename from the first child node
        filename_node = node.nodes[0]
        filename = self.visit(filename_node)

        # Extract string value from Variable
        if filename.type == "string":
            filename_str = str(filename.value)
        elif hasattr(filename.value, 'value'):
            # Variable containing a String object
            filename_str = str(filename.value.value)
        else:
            # Try to convert to string
            filename_str = str(filename.value)

        stream_name = node.name  # None for implicit, or stream name

        # Open the input stream
        self.stream_manager.open_input(filename_str, stream_name)

        return Variable()

    def visit_file_output(self, node):
        """
        Handle OUTPUT command: output "filename.txt" [from streamName] [append]

        If stream_name is provided, writes that named stream to the file.
        Otherwise, writes the implicit output stream to the file.
        """
        # Get the filename from the first child node
        filename_node = node.nodes[0]
        filename = self.visit(filename_node)

        # Extract string value from Variable
        if filename.type == "string":
            filename_str = str(filename.value)
        elif hasattr(filename.value, 'value'):
            # Variable containing a String object
            filename_str = str(filename.value.value)
        else:
            # Try to convert to string
            filename_str = str(filename.value)

        stream_name = node.name  # None for implicit, or stream name
        append = node.value if hasattr(node, 'value') and node.value else False

        if stream_name:
            # Write named stream to file
            self.stream_manager.write_stream_to_file(stream_name, filename_str, append)
        else:
            # Open implicit output stream
            self.stream_manager.open_output(filename_str, None, append)

        return Variable()

    def visit_file_read(self, node):
        """
        Handle READ command: read [from streamName]

        Reads the next line from a stream and stores it in the 'line' variable.
        """
        stream_name = node.name  # None for implicit, or stream name

        # Read the next line
        line_text = self.stream_manager.read_line(stream_name)

        if line_text is None:
            # End of file - set line to empty string
            line_text = ""

        # Store in the 'line' implicit variable
        self.current_symbol_table.set("line", Variable(line_text))

        return Variable()

    def visit_file_write(self, node):
        """
        Handle WRITE command: write [value] [to streamName]

        Writes a line to a stream. If no value is provided, writes the current 'line' variable.
        """
        stream_name = node.name  # None for implicit, or stream name

        # Determine what to write
        if node.nodes:
            # Write the provided value
            value = self.visit(node.nodes[0])
            text = self._variable_to_string(value)
        else:
            # Write the current 'line' variable
            if not self.current_symbol_table.has("line"):
                raise Exception("Variable 'line' not defined")
            line_var = self.current_symbol_table.get("line")
            text = self._variable_to_string(line_var)

        # Write to the stream
        self.stream_manager.write_line(text, stream_name)

        return Variable()

    def _variable_to_string(self, var):
        """Convert a Variable to a string for output"""
        if not isinstance(var, Variable):
            return str(var) if var is not None else ""

        # Handle None value
        if var.value is None:
            return ""

        if var.type == "string":
            return var.value.value if hasattr(var.value, 'value') else str(var.value)
        elif var.type == "number":
            num_val = var.value.value if hasattr(var.value, 'value') else var.value
            # Format numbers nicely (remove .0 for integers)
            if isinstance(num_val, float) and num_val.is_integer():
                return str(int(num_val))
            return str(num_val)
        elif var.type == "list":
            # Convert list to string representation
            if hasattr(var.value, 'values'):
                items = [self._variable_to_string(item) for item in var.value.values]
                return '[' + ', '.join(items) + ']'
            return str(var.value)
        else:
            return str(var.value) if var.value is not None else ""
    def visit_choose_input(self, node):
        """Handle choose input dialog"""
        from .dialogs import choose_input_file
        from .values import String
        
        # Evaluate pattern
        pattern_node = node.nodes[0]
        pattern = self.visit(pattern_node)
        pattern_str = pattern.value.value if hasattr(pattern.value, 'value') else str(pattern.value)
        
        # Evaluate optional title
        title = "Select File"
        if len(node.nodes) > 1:
            title_node = node.nodes[1]
            title_val = self.visit(title_node)
            title = title_val.value.value if hasattr(title_val.value, 'value') else str(title_val.value)
        
        # Show dialog
        filename = choose_input_file(pattern_str, title)
        
        # Set chosenFile variable
        self.current_symbol_table.set('chosenFile', Variable(String(filename)))
        
        return Variable()

    def visit_choose_output(self, node):
        """Handle choose output dialog"""
        from .dialogs import choose_output_file
        from .values import String
        
        # Parse optional defaultExt and title from nodes
        default_ext = ""
        title = "Save File"
        
        # Check if defaultExt was provided (indicated by node.name)
        if node.name == 'hasExt' and len(node.nodes) > 0:
            ext_node = node.nodes[0]
            ext_val = self.visit(ext_node)
            default_ext = ext_val.value.value if hasattr(ext_val.value, 'value') else str(ext_val.value)
            
            # Check for title (would be second node if ext exists)
            if len(node.nodes) > 1:
                title_node = node.nodes[1]
                title_val = self.visit(title_node)
                title = title_val.value.value if hasattr(title_val.value, 'value') else str(title_val.value)
        elif len(node.nodes) > 0:
            # Only title, no ext
            title_node = node.nodes[0]
            title_val = self.visit(title_node)
            title = title_val.value.value if hasattr(title_val.value, 'value') else str(title_val.value)
        
        # Show dialog
        filename = choose_output_file(default_ext, title)
        
        # Set chosenFile variable
        self.current_symbol_table.set('chosenFile', Variable(String(filename)))
        
        return Variable()

    def visit_choose_button(self, node):
        """Handle choose button dialog"""
        from .dialogs import choose_button
        from .values import String
        
        # Extract button labels (all nodes except possibly last one which is title)
        button_nodes = node.nodes
        title = "Choose"
        
        # Check if last node is title (would need better detection, but for now assume
        # buttons are first N-1 nodes if there are more than 2 nodes total)
        # This is simplified - in practice we'd check during parsing
        buttons = []
        for i, btn_node in enumerate(button_nodes):
            btn_val = self.visit(btn_node)
            btn_str = btn_val.value.value if hasattr(btn_val.value, 'value') else str(btn_val.value)
            
            # Last node might be title if it looks like one
            # For now, assume all are buttons except we check context
            buttons.append(btn_str)
        
        # Show dialog
        chosen = choose_button(buttons, title)
        
        # Set chosenButton variable
        self.current_symbol_table.set('chosenButton', Variable(String(chosen)))
        
        return Variable()

    def visit_choose_list(self, node):
        """Handle choose list item dialog"""
        from .dialogs import choose_list_item
        from .values import String
        
        # Get the list variable name
        list_var_name = node.name
        
        if not self.current_symbol_table.has(list_var_name):
            raise Exception(f"Variable '{list_var_name}' not defined for CHOOSE LIST")
        
        list_var = self.current_symbol_table.get(list_var_name)
        
        if list_var.type != "list":
            raise Exception(f"Variable '{list_var_name}' is not a list")
        
        # Extract list values
        items = []
        for item_var in list_var.value.values:
            item_str = self._variable_to_string(item_var)
            items.append(item_str)
        
        # Evaluate optional title
        title = "Select Item"
        if len(node.nodes) > 0:
            title_node = node.nodes[0]
            title_val = self.visit(title_node)
            title = title_val.value.value if hasattr(title_val.value, 'value') else str(title_val.value)
        
        # Show dialog
        chosen = choose_list_item(items, title)
        
        # Set chosenItem variable
        self.current_symbol_table.set('chosenItem', Variable(String(chosen)))
        
        return Variable()

    def visit_get_input_line(self, node):
        """Handle get input line dialog"""
        from .dialogs import get_input_line
        from .values import String
        
        # Get the target variable name
        var_name = node.name
        
        # Evaluate prompt
        prompt_node = node.nodes[0]
        prompt = self.visit(prompt_node)
        prompt_str = prompt.value.value if hasattr(prompt.value, 'value') else str(prompt.value)
        
        # Show dialog
        result = get_input_line(prompt_str)
        
        # Set the target variable
        self.current_symbol_table.set(var_name, Variable(String(result)))
        
        return Variable()

    def visit_shell_execute(self, node):
        """Handle shell execute command"""
        import subprocess
        from .values import String

        # Get command
        command_node = node.nodes[0]
        command = self.visit(command_node)
        command_str = command.value.value if hasattr(command.value, 'value') else str(command.value)

        # Get optional args
        args_list = []
        if len(node.nodes) > 1:
            args_node = node.nodes[1]
            args = self.visit(args_node)
            args_str = args.value.value if hasattr(args.value, 'value') else str(args.value)
            # Split args by spaces (simple approach)
            args_list = args_str.split()

        # Determine wait mode
        wait = (node.name == 'wait')

        # Build command list
        cmd_list = [command_str] + args_list

        # Determine working directory - use data directory if set
        cwd = None
        if self.stream_manager.data_dir:
            cwd = self.stream_manager.data_dir

        try:
            if wait:
                # Execute and wait for completion
                result = subprocess.run(cmd_list, capture_output=True, text=True, cwd=cwd)

                # Display stdout if there is any
                if result.stdout:
                    print(result.stdout, end='')

                # Display stderr if there is any
                if result.stderr:
                    print(result.stderr, end='', file=sys.stderr)

                # Check return code
                if result.returncode != 0:
                    print(f"[Command exited with code {result.returncode}]", file=sys.stderr)
            else:
                # Execute without waiting (background)
                subprocess.Popen(cmd_list, cwd=cwd)
        except Exception as e:
            raise Exception(f"Failed to execute command '{command_str}': {str(e)}")

        return Variable()
    
    def visit_sendkeys(self, node):
        """Handle sendkeys command (basic implementation)"""
        from .values import String

        # Get the keys to send
        keys_node = node.nodes[0]
        keys = self.visit(keys_node)
        keys_str = keys.value.value if hasattr(keys.value, 'value') else str(keys.value)

        # Basic implementation: just print what would be sent
        # Full implementation would require platform-specific libraries
        # like pyautogui or pynput for cross-platform support
        # or win32api for Windows-specific automation

        # For now, document this limitation
        print(f"[SENDKEYS (limited): would send '{keys_str}']")

        # Could implement basic pyautogui if available:
        # try:
        #     import pyautogui
        #     pyautogui.write(keys_str)
        # except ImportError:
        #     print(f"[SENDKEYS requires pyautogui]")

        return Variable()

    def visit_error(self, node):
        """Handle ERROR command - display error message and halt execution"""
        from .values import String

        # Get the error message
        message_node = node.nodes[0]
        message = self.visit(message_node)
        message_str = message.value.value if hasattr(message.value, 'value') else str(message.value)

        # Raise an exception with the error message
        raise Exception(message_str)

    def visit_refresh(self, node):
        """Handle REFRESH command - update UI during long operations

        In the legacy Frogbit IDE, REFRESH would update the UI to show current
        progress during long-running operations. In the modern implementation,
        the UI updates automatically, so this is a no-op.
        """
        # No-op in modern implementation
        return Variable()

    def visit_someleft(self, node):
        """Handle someLeft function - check if stream has more data

        Returns 1 (true) if the stream has more lines to read, 0 (false) otherwise.
        """
        from .values import Number

        stream_name = node.name  # None for implicit input, or stream name

        # Check if stream has more lines
        has_more = self.stream_manager.has_more_lines(stream_name)

        # Return 1 for true, 0 for false
        return Variable(type="number", value=Number(1 if has_more else 0))
