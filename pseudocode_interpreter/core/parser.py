from typing import List
from .tokens import Token, TokenType
from .ast_nodes import Node, NodeType

# Parser class
class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.cursor_pos = 0
        self.current_token = self.tokens[0] if tokens else Token(TokenType.EOF)

    def error_with_line(self, message: str) -> str:
        """Generate error message with line number"""
        line_num = getattr(self.current_token, 'line_num', 'unknown')
        return f"{message} at line {line_num}"

    def advance(self):
        """Advance to the next token"""
        self.cursor_pos += 1
        if self.cursor_pos < len(self.tokens):
            self.current_token = self.tokens[self.cursor_pos]
        else:
            self.current_token = Token(TokenType.EOF)

    def devance(self):
        """Go back to the previous token"""
        self.cursor_pos -= 1
        if self.cursor_pos >= 0:
            self.current_token = self.tokens[self.cursor_pos]

    def peek(self, offset=1):
        """Peek at a future token without advancing"""
        pos = self.cursor_pos + offset
        if pos < len(self.tokens):
            return self.tokens[pos]
        return Token(TokenType.EOF)

    def parse(self):
        """Parse the tokens and return the AST"""
        if not self.tokens:
            return Node(NodeType.NULL)

        # Skip any leading separators/newlines
        self.sep_expr()

        statements = []

        # Parse multiple statements
        while self.current_token.type != TokenType.EOF:
            if self.current_token.type == TokenType.NL:
                self.sep_expr()
                continue

            statement = self.expr()
            statements.append(statement)
            self.sep_expr()  # Skip any separators after the statement

        # If we have multiple statements, wrap them in a block
        if len(statements) == 0:
            return Node(NodeType.NULL)
        elif len(statements) == 1:
            return statements[0]
        else:
            return Node(NodeType.BLOCK, nodes=statements)

    # REMOVED: declare_expr() - Frogbit has no type system
    # REMOVED: constant_expr() - Frogbit uses 'set' for all assignments

    def set_expr(self):
        """Handle SET assignments: set variable = value or set array[index] = value or set tree@key = value"""
        self.advance()  # Skip 'SET'

        if self.current_token.type != TokenType.IDENTIFIER:
            raise Exception("Expected identifier after SET")

        var_name = self.current_token.name
        self.advance()  # Skip identifier

        # Check if this is an array assignment
        if self.current_token.type == TokenType.LSQBRACKET:
            self.advance()  # Skip '['

           # Parse array indices (no postfix conditionals in indices)
            indices = []
            indices.append(self.expr(allow_postfix_conditional=False))

            while self.current_token.type == TokenType.COMMA:
                self.advance()  # Skip ','
                indices.append(self.expr(allow_postfix_conditional=False))

            if self.current_token.type != TokenType.RSQBRACKET:
                raise Exception("Expected ']' to close array access in SET")

            self.advance()  # Skip ']'

            if self.current_token.type != TokenType.EQ:
                raise Exception("Expected '=' after array indices in SET")

            self.advance()  # Skip '='

            # Parse value (no postfix conditionals in value)
            value_expr = self.expr(allow_postfix_conditional=False)
            return Node(NodeType.ARRAY_ASSIGN, name=var_name, nodes=indices + [value_expr])
        
        # Check if this is a tree assignment: set tree@key = value
        elif self.current_token.type == TokenType.AT:
            keys = []
            
            # Parse all @ separated keys
            while self.current_token.type == TokenType.AT:
                self.advance()  # Skip '@'
                
                if self.current_token.type != TokenType.IDENTIFIER:
                    raise Exception("Expected key name after '@' in tree assignment")
                
                keys.append(self.current_token.name)
                self.advance()  # Skip key name
            
            if self.current_token.type != TokenType.EQ:
                raise Exception("Expected '=' after tree key path in SET")
            
            self.advance()  # Skip '='
            
            # Parse value (no postfix conditionals in value)
            value_expr = self.expr(allow_postfix_conditional=False)
            
            # Create TREE_ASSIGN node
            # name = tree variable name
            # nodes = list of STRING nodes for keys + value expression
            key_nodes = [Node(NodeType.STRING, name=key) for key in keys]
            return Node(NodeType.TREE_ASSIGN, name=var_name, nodes=key_nodes + [value_expr])
        
        else:
            # Simple variable assignment
            if self.current_token.type != TokenType.EQ:
                raise Exception("Expected '=' after variable name in SET")

            self.advance()  # Skip '='

            # Parse value (no postfix conditionals in value)
            value_expr = self.expr(allow_postfix_conditional=False)
            return Node(NodeType.VAR_ASSIGN, name=var_name, nodes=[value_expr])

    def increment_expr(self):
        """Handle INCREMENT variable"""
        self.advance()  # Skip 'INCREMENT'

        if self.current_token.type != TokenType.IDENTIFIER:
            raise Exception("Expected identifier after INCREMENT")

        var_name = self.current_token.name
        self.advance()  # Skip identifier

        # INCREMENT x is equivalent to SET x = x + 1
        return Node(NodeType.VAR_ASSIGN, name=var_name, nodes=[
            Node(NodeType.ADD, nodes=[
                Node(NodeType.VAR_ACCESS, name=var_name),
                Node(NodeType.NUMBER, value=1)
            ])
        ])

    def decrement_expr(self):
        """Handle DECREMENT variable"""
        self.advance()  # Skip 'DECREMENT'

        if self.current_token.type != TokenType.IDENTIFIER:
            raise Exception("Expected identifier after DECREMENT")

        var_name = self.current_token.name
        self.advance()  # Skip identifier

        # DECREMENT x is equivalent to SET x = x - 1
        return Node(NodeType.VAR_ASSIGN, name=var_name, nodes=[
            Node(NodeType.SUBTRACT, nodes=[
                Node(NodeType.VAR_ACCESS, name=var_name),
                Node(NodeType.NUMBER, value=1)
            ])
        ])

    def again_expr(self):
        """Handle AGAIN (continue loop) - can be standalone or with postfix conditional"""
        self.advance()  # Skip 'AGAIN'

        # Check for postfix conditional: again if condition
        if (self.current_token.type == TokenType.KEYWORD and
            self.current_token.name in ['IF', 'UNLESS']):
            is_unless = (self.current_token.name == 'UNLESS')
            self.advance()  # Skip 'IF' or 'UNLESS'

            condition = self.comp_expr()

            # For UNLESS, negate the condition
            if is_unless:
                condition = Node(NodeType.NOT, nodes=[condition])

            # Create an IF node with AGAIN as the body
            return Node(NodeType.IF, nodes=[condition, Node(NodeType.AGAIN)])

        # Standalone AGAIN
        return Node(NodeType.AGAIN)

    def leave_expr(self):
        """Handle LEAVE (break loop) - can be standalone or with postfix conditional"""
        self.advance()  # Skip 'LEAVE'

        # Check for postfix conditional: leave if condition
        if (self.current_token.type == TokenType.KEYWORD and
            self.current_token.name in ['IF', 'UNLESS']):
            is_unless = (self.current_token.name == 'UNLESS')
            self.advance()  # Skip 'IF' or 'UNLESS'

            condition = self.comp_expr()

            # For UNLESS, negate the condition
            if is_unless:
                condition = Node(NodeType.NOT, nodes=[condition])

            # Create an IF node with LEAVE as the body
            return Node(NodeType.IF, nodes=[condition, Node(NodeType.LEAVE)])

        # Standalone LEAVE
        return Node(NodeType.LEAVE)

    def expr(self, allow_assignment=True, allow_postfix_conditional=True):
        """Parse expressions"""
        # REMOVED: Direct assignments (x = value) - Frogbit requires 'set' keyword
        # Assignments are now handled in the keyword section below

        # Handle keywords
        if self.current_token.type == TokenType.KEYWORD:
            keyword = self.current_token.name

            if keyword == 'IF':
                return self.if_expr()
            elif keyword == 'FOR':
                return self.for_expr()
            elif keyword == 'DO':
                return self.do_expr()
            elif keyword == 'WHILE':
                return self.while_expr()
            # REMOVED: FUNCTION and PROCEDURE - Frogbit has no user-defined functions
            elif keyword in ['PRINT', 'RND', 'RAND']:
                node = self.builtin_expr()
            elif keyword == 'INPUT':
                return self.input_expr()
            elif keyword == 'OUTPUT':
                # Ambiguity resolution:
                # OUTPUT "string" -> File Output (opens file named "string")
                # OUTPUT variable/number/expr -> PRINT alias
                
                next_token = self.peek(1)
                if next_token.type == TokenType.STRING:
                    return self.output_expr()
                else:
                    return self.builtin_expr()
            elif keyword == 'READ':
                return self.read_expr()
            elif keyword == 'WRITE':
                return self.write_expr()
            elif keyword == 'COPY':
                return self.copy_lines_expr()
            elif keyword == 'SKIP':
                return self.skip_lines_expr()
            elif keyword == 'INCLUDE':
                return self.include_expr()
            # REMOVED: CASE - Frogbit uses IF/ELSEIF instead
            elif keyword == 'REPEAT':
                return self.repeat_until_expr()
            # REMOVED: DECLARE and CONSTANT - Frogbit has no type system
            elif keyword == 'SET':
                node = self.set_expr()
            elif keyword == 'INCREMENT':
                node = self.increment_expr()
            elif keyword == 'DECREMENT':
                node = self.decrement_expr()
            elif keyword == 'AGAIN':
                return self.again_expr()
            elif keyword == 'LEAVE':
                return self.leave_expr()
            elif keyword == 'CHOOSE':
                return self.choose_expr()
            elif keyword == 'ERROR':
                node = self.error_expr()
            elif keyword == 'REFRESH':
                node = self.refresh_expr()
            elif keyword == 'GET':
                return self.get_input_expr()
            elif keyword == 'SHELL':
                return self.shell_execute_expr()
            elif keyword == 'SENDKEYS':
                return self.sendkeys_expr()
            # REMOVED: RETURN - Frogbit has no user-defined functions
            # REMOVED: CALL - Frogbit has no user-defined functions
            else:
                # Unknown keyword, treat as expression
                node = self.comp_expr()
        else:
            # Handle logical expressions
            node = self.comp_expr()

        # Check for postfix conditionals: statement if condition, statement unless condition
        # Only apply if allowed (not in recursive calls) AND there's no newline before the keyword
        # Postfix conditionals must be on the same line as the statement

        # If the current token is a newline, there's no postfix conditional
        if self.current_token.type == TokenType.NL:
            return node

        # Check if we have a postfix conditional
        if (allow_postfix_conditional and
            self.current_token.type == TokenType.KEYWORD and
            self.current_token.name in ['IF', 'UNLESS']):
            is_unless = (self.current_token.name == 'UNLESS')
            self.advance()  # Skip 'IF' or 'UNLESS'

            # Parse condition without allowing postfix conditionals (to avoid recursion)
            condition = self.expr(allow_assignment=False, allow_postfix_conditional=False)

            # For UNLESS, negate the condition
            if is_unless:
                condition = Node(NodeType.NOT, nodes=[condition])

            # Create an IF node with the statement as the body
            return Node(NodeType.IF, nodes=[condition, node])

        return node

    def comp_expr(self):
        """Handle comparison expressions"""
        if self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'NOT':
            self.advance()
            node = Node(NodeType.NOT, nodes=[self.comp_expr()])
            return node

        node = self.arith_expr()

        while (self.current_token.type in [TokenType.EQ, TokenType.NE, TokenType.LT,
                                          TokenType.GT, TokenType.LTE, TokenType.GTE] or
              (self.current_token.type == TokenType.KEYWORD and
               self.current_token.name in ['AND', 'OR', 'MATCHES'])):

            if self.current_token.type == TokenType.EQ:
                self.advance()
                node = Node(NodeType.EE, nodes=[node, self.arith_expr()])
            elif self.current_token.type == TokenType.NE:
                self.advance()
                node = Node(NodeType.NE, nodes=[node, self.arith_expr()])
            elif self.current_token.type == TokenType.LT:
                self.advance()
                node = Node(NodeType.LT, nodes=[node, self.arith_expr()])
            elif self.current_token.type == TokenType.GT:
                self.advance()
                node = Node(NodeType.GT, nodes=[node, self.arith_expr()])
            elif self.current_token.type == TokenType.LTE:
                self.advance()
                node = Node(NodeType.LTE, nodes=[node, self.arith_expr()])
            elif self.current_token.type == TokenType.GTE:
                self.advance()
                node = Node(NodeType.GTE, nodes=[node, self.arith_expr()])
            elif self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'MATCHES':
                self.advance()
                # Parse the pattern (should be a string literal or expression)
                pattern_node = self.arith_expr()
                node = Node(NodeType.MATCHES, nodes=[node, pattern_node])
            elif self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'AND':
                self.advance()
                node = Node(NodeType.AND, nodes=[node, self.comp_expr()])
            elif self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'OR':
                self.advance()
                node = Node(NodeType.OR, nodes=[node, self.comp_expr()])

        return node

    def arith_expr(self):
        """Handle arithmetic expressions: addition, subtraction, and string concatenation

        In Frogbit, string concatenation is implicit via whitespace:
        write "Hello " name "!" becomes CONCAT(CONCAT("Hello ", name), "!")
        """
        node = self.term()

        while True:
            # Explicit operators: +, -
            if self.current_token.type in [TokenType.PLUS, TokenType.MINUS]:
                if self.current_token.type == TokenType.PLUS:
                    self.advance()
                    node = Node(NodeType.ADD, nodes=[node, self.term()])
                elif self.current_token.type == TokenType.MINUS:
                    self.advance()
                    node = Node(NodeType.SUBTRACT, nodes=[node, self.term()])

            # Frogbit implicit concatenation: adjacent strings/identifiers/numbers
            # Check if next token can start a term (for space concatenation)
            elif self._can_start_concat():
                # This is implicit concatenation via whitespace
                node = Node(NodeType.CONCAT, nodes=[node, self.term()])
            else:
                break

        return node

    def _can_start_concat(self):
        """Check if current token can start a concatenation term

        Returns True if the current token is a STRING, NUMBER, or IDENTIFIER
        that could be part of a space-concatenated expression.

        We need to be careful not to consume tokens that belong to:
        - Comparison operators (=, <>, <, >, <=, >=)
        - Logical operators (AND, OR)
        - Statement terminators (THEN, ENDIF, NEXT, LOOP, etc.)
        - Delimiters (comma, closing parens/brackets)
        """
        token = self.current_token

        # Can concatenate strings and numbers directly
        if token.type in [TokenType.STRING, TokenType.NUMBER]:
            return True

        # Can concatenate identifiers, but not if they're keywords that end expressions
        if token.type == TokenType.IDENTIFIER:
            return True

        # Can concatenate if it's a keyword that can be used as a value
        # These keywords can also be used as variable names in legacy code
        if token.type == TokenType.KEYWORD and token.name in ['TRUE', 'FALSE', 'LINE', 'VALUE', 'VARIABLE', 'KEY', 'FILE', 'CHILDREN', 'WORD', 'FOUND']:
            return True

        # Opening parenthesis could start a sub-expression to concatenate
        if token.type == TokenType.LPAREN:
            return True

        return False

    def term(self):
        """Handle term expressions: multiplication, division, MOD, DIV, and REM"""
        node = self.factor()

        while (self.current_token.type in [TokenType.MULTIPLY, TokenType.DIVIDE] or
               (self.current_token.type == TokenType.KEYWORD and
                self.current_token.name in ['MOD', 'DIV', 'REM'])):
            if self.current_token.type == TokenType.MULTIPLY:
                self.advance()
                node = Node(NodeType.MULTIPLY, nodes=[node, self.factor()])
            elif self.current_token.type == TokenType.DIVIDE:
                self.advance()
                node = Node(NodeType.DIVIDE, nodes=[node, self.factor()])
            elif self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'MOD':
                self.advance()
                node = Node(NodeType.MODULO, nodes=[node, self.factor()])
            elif self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'DIV':
                self.advance()
                node = Node(NodeType.INT_DIVIDE, nodes=[node, self.factor()])
            elif self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'REM':
                self.advance()
                node = Node(NodeType.REMAINDER, nodes=[node, self.factor()])

        return node

    def factor(self):
        """Handle unary operators +/- followed by a power"""
        token = self.current_token

        if token.type == TokenType.PLUS:
            self.advance()
            return Node(NodeType.PLUS, nodes=[self.factor()])
        elif token.type == TokenType.MINUS:
            self.advance()
            return Node(NodeType.MINUS, nodes=[self.factor()])

        return self.power()

    def power(self):
        """Handle exponentiation: base ^ exponent, and method-style calls"""
        node = self.atom()

        # Check for method-style calls: obj method args
        # e.g., line beginsWith "prefix", str exceptLast n
        if self.current_token.type == TokenType.KEYWORD:
            method_name = self.current_token.name

            # String methods
            if method_name in ['BEGINSWITH', 'CONTAINS', 'EXCEPTLAST', 'EXCEPTFIRST',
                              'WITHALL', 'WITHFIRST', 'TRIM', 'LASTWORD', 'FIRSTWORD']:
                return self.method_call_expr(node, method_name)

            # File/path methods
            elif method_name in ['FILEEXISTS', 'DIRECTORYOF', 'NAMEOF', 'EXTENSIONOF']:
                return self.method_call_expr(node, method_name)

        # Check for exponentiation
        if self.current_token.type == TokenType.POW:
            self.advance()
            return Node(NodeType.POWER, nodes=[node, self.factor()])

        return node

    def atom(self):
        """Handle atomic expressions: numbers, variables, parentheses, lists, function calls"""
        token = self.current_token

        if token.type == TokenType.NUMBER:
            self.advance()
            return Node(NodeType.NUMBER, value=token.value)
        elif token.type == TokenType.STRING:
            self.advance()
            return Node(NodeType.STRING, name=token.name)
        elif token.type == TokenType.LSQBRACKET:
            return self.list_expr()
        elif token.type == TokenType.LPAREN:
            self.advance()
            expr = self.expr()

            if self.current_token.type != TokenType.RPAREN:
                raise Exception("Expected closing parenthesis")

            self.advance()
            return expr
        elif token.type == TokenType.IDENTIFIER:
            self.advance()

            # Check if this is a function call
            if self.current_token.type == TokenType.LPAREN:
                self.cursor_pos -= 1  # Go back to the identifier for function_call to handle
                self.current_token = self.tokens[self.cursor_pos]
                return self.function_call()

            # Check if this is array access
            elif self.current_token.type == TokenType.LSQBRACKET:
                var_name = token.name
                self.advance()  # Skip '['

                # Parse array indices
                indices = []
                indices.append(self.expr())

                while self.current_token.type == TokenType.COMMA:
                    self.advance()  # Skip ','
                    indices.append(self.expr())

                if self.current_token.type != TokenType.RSQBRACKET:
                    raise Exception("Expected ']' to close array access")

                self.advance()  # Skip ']'

                return Node(NodeType.ARRAY_ACCESS, name=var_name, nodes=indices)

            # Check if this is tree access: tree@key or tree@k1@k2@k3
            elif self.current_token.type == TokenType.AT:
                tree_name = token.name
                keys = []
                
                # Parse all @ separated keys
                while self.current_token.type == TokenType.AT:
                    self.advance()  # Skip '@'
                    
                    if self.current_token.type != TokenType.IDENTIFIER:
                        raise Exception("Expected key name after '@' in tree access")
                    
                    keys.append(self.current_token.name)
                    self.advance()  # Skip key name
                
                # Create TREE_ACCESS node
                # name = tree variable name
                # nodes = list of STRING nodes for keys
                key_nodes = [Node(NodeType.STRING, name=key) for key in keys]
                return Node(NodeType.TREE_ACCESS, name=tree_name, nodes=key_nodes)

            return Node(NodeType.VAR_ACCESS, name=token.name)
        elif token.type == TokenType.KEYWORD and token.name in ['TRUE', 'FALSE']:
            self.advance()
            return Node(NodeType.BOOLEAN, name=token.name)
        elif token.type == TokenType.KEYWORD and token.name in ['LINE', 'VALUE', 'VARIABLE', 'KEY', 'FILE', 'CHILDREN', 'WORD', 'FOUND']:
            # Special case: These keywords can also be used as variable names
            # When used in an expression context, treat them as variables
            # LINE - implicit variable in 'for each line'
            # VALUE, VARIABLE, KEY, FILE, CHILDREN, WORD - common variable names in legacy code
            # FOUND - implicit variable set by 'skip lines until'
            self.advance()
            return Node(NodeType.VAR_ACCESS, name=token.name.lower())

        elif token.type == TokenType.KEYWORD and token.name == 'SOMELEFT':
            # someLeft is a function that checks if a stream has more data
            # Syntax: someLeft input  or  someLeft streamName
            self.advance()  # Skip 'SOMELEFT'

            # Check if there's a stream name
            stream_name = None
            if self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'INPUT':
                stream_name = None  # Implicit input stream
                self.advance()
            elif self.current_token.type == TokenType.IDENTIFIER:
                stream_name = self.current_token.name
                self.advance()
            # If no stream name, assume implicit input

            return Node(NodeType.SOMELEFT, name=stream_name)

        elif token.type == TokenType.KEYWORD and token.name in ['TRIM', 'LASTWORD', 'FIRSTWORD']:
            # Prefix methods: trim line, lastWord txt
            method_name = token.name
            self.advance()

            # Parse the argument
            arg = self.atom()

            return Node(NodeType.METHOD_CALL, name=method_name, nodes=[arg])

        raise Exception(self.error_with_line(f"Invalid syntax: Unexpected token {token}"))

    def list_expr(self):
        """Handle list expressions: [expr, expr, ...]"""
        self.advance()  # Skip the left square bracket
        elements = []

        # Handle empty list
        if self.current_token.type == TokenType.RSQBRACKET:
            self.advance()
            return Node(NodeType.LIST, nodes=elements)

        # Parse list elements
        elements.append(self.expr())

        while self.current_token.type == TokenType.COMMA:
            self.advance()
            elements.append(self.expr())

        if self.current_token.type != TokenType.RSQBRACKET:
            raise Exception("Expected closing bracket for list")

        self.advance()  # Skip the right square bracket
        return Node(NodeType.LIST, nodes=elements)

    def function_call(self):
        """Handle function calls: func_name(arg1, arg2, ...)"""
        func_name = self.current_token.name
        self.advance()  # Skip the identifier
        self.advance()  # Skip the left parenthesis

        args = []

        # Handle no arguments
        if self.current_token.type == TokenType.RPAREN:
            self.advance()
            return Node(NodeType.FUNCTION_CALL, name=func_name, nodes=args)

        # Parse arguments
        args.append(self.expr())

        while self.current_token.type == TokenType.COMMA:
            self.advance()
            args.append(self.expr())

        if self.current_token.type != TokenType.RPAREN:
            raise Exception("Expected closing parenthesis for function call")

        self.advance()  # Skip the right parenthesis
        return Node(NodeType.FUNCTION_CALL, name=func_name, nodes=args)

    def method_call_expr(self, obj_node, method_name):
        """
        Handle method-style calls: obj method args

        Examples:
            line beginsWith "prefix"
            str exceptLast n
            str withAll "old" replacedBy "new"
        """
        self.advance()  # Skip the method keyword

        args = [obj_node]  # First argument is the object

        # Parse method-specific arguments
        if method_name in ['BEGINSWITH', 'CONTAINS']:
            # These take one string argument
            args.append(self.arith_expr())

        elif method_name in ['EXCEPTLAST', 'EXCEPTFIRST']:
            # These take one numeric argument
            args.append(self.arith_expr())

        elif method_name in ['WITHALL', 'WITHFIRST']:
            # These take two arguments: "old" replacedBy "new"
            args.append(self.arith_expr())  # old value

            # Expect 'replacedBy' keyword
            if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'REPLACEDBY':
                raise Exception(f"Expected 'replacedBy' after {method_name}")

            self.advance()  # Skip 'replacedBy'
            args.append(self.arith_expr())  # new value

        elif method_name in ['TRIM', 'LASTWORD', 'FIRSTWORD']:
            # These take no additional arguments (just the object)
            pass

        elif method_name in ['FILEEXISTS', 'DIRECTORYOF', 'NAMEOF', 'EXTENSIONOF']:
            # File/path methods take no additional arguments (just the path)
            pass

        return Node(NodeType.METHOD_CALL, name=method_name, nodes=args)

    def if_expr(self):
        """Handle if expressions: IF condition THEN expr (ELSEIF condition THEN expr)* (ELSE expr) ENDIF"""
        self.advance()  # Skip 'IF'
        first_condition = self.expr(allow_assignment=False)  # Don't allow assignments in conditions

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'THEN':
            raise Exception(self.error_with_line("Expected 'THEN' after IF condition"))

        self.advance()  # Skip 'THEN'

        # Parse the 'if' block
        first_block = self.block_expr(['ELSEIF', 'ELSIF', 'ELSE', 'ENDIF'])

        # Handle ELSEIF/ELSIF chains - build from the end backwards
        else_part = None

        # Collect all elseif clauses
        elseif_clauses = []
        while (self.current_token.type == TokenType.KEYWORD and
               self.current_token.name in ['ELSEIF', 'ELSIF']):
            self.advance()  # Skip 'ELSEIF' or 'ELSIF'

            # Parse elseif condition
            elseif_condition = self.expr(allow_assignment=False)

            if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'THEN':
                raise Exception(self.error_with_line("Expected 'THEN' after ELSEIF condition"))

            self.advance()  # Skip 'THEN'

            # Parse elseif block
            elseif_block = self.block_expr(['ELSEIF', 'ELSIF', 'ELSE', 'ENDIF'])

            elseif_clauses.append((elseif_condition, elseif_block))

        # Check if there's an 'else' block
        if self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'ELSE':
            self.advance()  # Skip 'ELSE'
            else_part = self.block_expr(['ENDIF'])

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'ENDIF':
            raise Exception(self.error_with_line("Expected 'ENDIF' to close IF statement"))

        self.advance()  # Skip 'ENDIF'

        # Build the nested if-else structure from the end backwards
        # Start with the final else block (or None)
        result = else_part

        # Process elseif clauses in reverse order
        for elseif_condition, elseif_block in reversed(elseif_clauses):
            if result is None:
                # No else part yet, just an IF
                result = Node(NodeType.IF, nodes=[elseif_condition, elseif_block])
            else:
                # Wrap in IF_ELSE
                result = Node(NodeType.IF_ELSE, nodes=[elseif_condition, elseif_block, result])

        # Finally, wrap with the first if condition
        if result is None:
            # No elseif or else
            return Node(NodeType.IF, nodes=[first_condition, first_block])
        else:
            # Has elseif or else
            return Node(NodeType.IF_ELSE, nodes=[first_condition, first_block, result])

    def for_expr(self):
        """
        Handle for loops:
        - FOR var = start TO end (STEP step) block NEXT var  (pseudocode style)
        - FOR EACH LINE [FROM streamName] block NEXT  (Frogbit style)
        - FOR EACH FILE "pattern" [IN directory] block NEXT  (Frogbit style)
        """
        self.advance()  # Skip 'FOR'

        # Check if this is "for each line" or "for each file"
        if self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'EACH':
            self.advance()  # Skip 'EACH'

            if self.current_token.type != TokenType.KEYWORD:
                raise Exception("Expected 'LINE' or 'FILE' after 'FOR EACH'")

            each_type = self.current_token.name

            if each_type == 'LINE':
                return self.for_each_line_expr()
            elif each_type == 'FILE':
                return self.for_each_file_expr()
            else:
                raise Exception(f"Expected 'LINE' or 'FILE' after 'FOR EACH', got '{each_type}'")

        # Otherwise, it's a traditional FOR loop: FOR var = start TO end
        if self.current_token.type != TokenType.IDENTIFIER:
            raise Exception("Expected variable name after FOR")

        var_name = self.current_token.name
        self.advance()  # Skip variable name

        if self.current_token.type != TokenType.EQ:
            raise Exception("Expected '=' after variable in FOR loop")

        self.advance()  # Skip '='
        start_value = self.expr()

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'TO':
            raise Exception("Expected 'TO' in FOR loop")

        self.advance()  # Skip 'TO'
        end_value = self.expr()

        # Check for optional STEP
        step_value = Node(NodeType.NUMBER, value=1.0)  # Default step is 1
        if self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'STEP':
            self.advance()  # Skip 'STEP'
            step_value = self.expr()

        # Parse loop body
        body = self.block_expr(['NEXT'])

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'NEXT':
            raise Exception("Expected 'NEXT' to close FOR loop")

        self.advance()  # Skip 'NEXT'

        if self.current_token.type != TokenType.IDENTIFIER or self.current_token.name != var_name:
            raise Exception(f"Expected variable name '{var_name}' after NEXT")

        self.advance()  # Skip variable name

        # Create for node: (var_name, start, end, step, body)
        return Node(NodeType.FOR, name=var_name, nodes=[start_value, end_value, step_value, body])

    def for_each_line_expr(self):
        """
        Handle: FOR EACH LINE [FROM streamName] block NEXT

        Syntax:
            for each line
                statements
            next

            for each line from data
                statements
            next
        """
        self.advance()  # Skip 'LINE'

        # Check for optional 'FROM streamName'
        stream_name = None
        if self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'FROM':
            self.advance()  # Skip 'FROM'

            if self.current_token.type != TokenType.IDENTIFIER:
                raise Exception("Expected stream name after 'FROM'")

            stream_name = self.current_token.name
            self.advance()  # Skip stream name

        # Parse loop body
        body = self.block_expr(['NEXT'])

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'NEXT':
            raise Exception("Expected 'NEXT' to close FOR EACH LINE loop")

        self.advance()  # Skip 'NEXT'

        # Create FOR_EACH_LINE node
        # name = stream_name (or None for implicit)
        # nodes[0] = body
        return Node(NodeType.FOR_EACH_LINE, name=stream_name, nodes=[body])

    def for_each_file_expr(self):
        """
        Handle: FOR EACH FILE "pattern" [IN directory] block NEXT

        Syntax:
            for each file "*.txt"
                statements
            next

            for each file "*.txt" in windowsDir
                statements
            next
        """
        self.advance()  # Skip 'FILE'

        # Expect a pattern string
        if self.current_token.type != TokenType.STRING:
            raise Exception("Expected file pattern string after 'FOR EACH FILE'")

        pattern = self.current_token.name
        self.advance()  # Skip pattern

        # Check for optional 'IN directory'
        directory = None
        if self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'IN':
            self.advance()  # Skip 'IN'

            # Directory can be a string or an identifier (variable)
            if self.current_token.type == TokenType.STRING:
                directory = Node(NodeType.STRING, name=self.current_token.name)
                self.advance()
            elif self.current_token.type == TokenType.IDENTIFIER:
                directory = Node(NodeType.VAR_ACCESS, name=self.current_token.name)
                self.advance()
            else:
                raise Exception("Expected directory path (string or variable) after 'IN'")

        # Parse loop body
        body = self.block_expr(['NEXT'])

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'NEXT':
            raise Exception("Expected 'NEXT' to close FOR EACH FILE loop")

        self.advance()  # Skip 'NEXT'

        # Create FOR_EACH_FILE node
        # nodes[0] = pattern (STRING node)
        # nodes[1] = directory (STRING or VAR_ACCESS node, or None)
        # nodes[2] = body
        pattern_node = Node(NodeType.STRING, name=pattern)
        return Node(NodeType.FOR_EACH_FILE, nodes=[pattern_node, directory, body])

    def do_expr(self):
        """
        Handle DO loops with various forms:
        - do ... loop                    (infinite loop, exit with LEAVE)
        - do while condition ... loop    (pre-test while loop)
        - do until condition ... loop    (pre-test until loop)
        - do ... loop while condition    (post-test while loop)
        - do ... loop until condition    (post-test until loop)
        """
        self.advance()  # Skip 'DO'

        # Check for pre-test condition (WHILE or UNTIL)
        pre_condition = None
        pre_condition_type = None

        if self.current_token.type == TokenType.KEYWORD and self.current_token.name in ['WHILE', 'UNTIL']:
            pre_condition_type = self.current_token.name
            self.advance()  # Skip WHILE/UNTIL
            pre_condition = self.expr(allow_assignment=False)

        # Parse loop body
        body = self.block_expr(['LOOP'])

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'LOOP':
            raise Exception("Expected 'LOOP' to close DO loop")

        self.advance()  # Skip 'LOOP'

        # Check for post-test condition (WHILE or UNTIL)
        post_condition = None
        post_condition_type = None

        if self.current_token.type == TokenType.KEYWORD and self.current_token.name in ['WHILE', 'UNTIL']:
            post_condition_type = self.current_token.name
            self.advance()  # Skip WHILE/UNTIL
            post_condition = self.expr(allow_assignment=False)

        # Create appropriate node based on condition type
        if pre_condition:
            if pre_condition_type == 'WHILE':
                # do while condition ... loop -> WHILE loop
                return Node(NodeType.WHILE, nodes=[pre_condition, body])
            else:  # UNTIL
                # do until condition ... loop -> REPEAT_UNTIL with negated condition
                # Actually, DO UNTIL is different from REPEAT UNTIL
                # DO UNTIL checks condition before first iteration
                # We need a new node type or negate the condition for WHILE
                return Node(NodeType.DO_UNTIL, nodes=[pre_condition, body])
        elif post_condition:
            if post_condition_type == 'WHILE':
                # do ... loop while condition -> post-test while (like REPEAT UNTIL with negated condition)
                return Node(NodeType.DO_LOOP_WHILE, nodes=[body, post_condition])
            else:  # UNTIL
                # do ... loop until condition -> REPEAT_UNTIL
                return Node(NodeType.REPEAT_UNTIL, nodes=[body, post_condition])
        else:
            # do ... loop -> infinite loop (exit with LEAVE)
            return Node(NodeType.DO_LOOP, nodes=[body])

    def while_expr(self):
        """Handle while loops: WHILE condition DO block ENDWHILE"""
        self.advance()  # Skip 'WHILE'
        condition = self.expr(allow_assignment=False)  # Don't allow assignments in conditions

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'DO':
            raise Exception("Expected 'DO' after WHILE condition")

        self.advance()  # Skip 'DO'

        # Parse loop body
        body = self.block_expr(['ENDWHILE'])

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'ENDWHILE':
            raise Exception("Expected 'ENDWHILE' to close WHILE loop")

        self.advance()  # Skip 'ENDWHILE'

        return Node(NodeType.WHILE, nodes=[condition, body])

    # REMOVED: def_expr() - Frogbit has no user-defined functions

    def builtin_expr(self):
        """Handle built-in functions: PRINT/OUTPUT/INPUT/read expr"""
        func_type = self.current_token.name
        self.advance()  # Skip function name

        # Parse arguments
        args = []

        # Handle no arguments case for PRINT and OUTPUT
        if func_type in ['PRINT', 'OUTPUT'] and (
            self.current_token.type == TokenType.EOF or
            self.current_token.type == TokenType.NL or
            (self.current_token.type == TokenType.KEYWORD and
             self.current_token.name in ['ELSE', 'ENDIF', 'NEXT', 'ENDWHILE'])
        ):
            return Node(NodeType.PRINT, nodes=[])

        # Handle INPUT specifically - it should take an identifier or array access
        if func_type == 'INPUT':
            if self.current_token.type != TokenType.IDENTIFIER:
                raise Exception("INPUT requires an identifier")

            var_name = self.current_token.name
            self.advance()  # Skip identifier

            # Check if this is array access
            if self.current_token.type == TokenType.LSQBRACKET:
                self.advance()  # Skip '['

                # Parse array indices
                indices = []
                indices.append(self.expr())

                while self.current_token.type == TokenType.COMMA:
                    self.advance()  # Skip ','
                    indices.append(self.expr())

                if self.current_token.type != TokenType.RSQBRACKET:
                    raise Exception("Expected ']' to close array access in INPUT statement")

                self.advance()  # Skip ']'

                # Create INPUT node with array access information
                return Node(NodeType.INPUT, name=var_name, nodes=indices)
            else:
                # Simple variable INPUT
                return Node(NodeType.INPUT, name=var_name)

        # Handle RND and RAND functions
        if func_type in ['RND', 'RAND']:
            # Check for opening parenthesis
            if self.current_token.type != TokenType.LPAREN:
                raise Exception(f"Expected '(' after {func_type}")

            self.advance()  # Skip '('

            # Parse arguments
            if func_type == 'RND':
                # RND() takes no arguments
                if self.current_token.type != TokenType.RPAREN:
                    raise Exception("RND() takes no arguments")
            else:  # RAND
                # RAND(x) takes one argument
                if self.current_token.type == TokenType.RPAREN:
                    raise Exception("RAND() requires one argument")
                args.append(self.expr(allow_assignment=False))

            # Handle additional arguments (should be none for both)
            while self.current_token.type == TokenType.COMMA:
                self.advance()  # Skip ','
                args.append(self.expr(allow_assignment=False))

            if self.current_token.type != TokenType.RPAREN:
                raise Exception(f"Expected ')' after {func_type} arguments")

            self.advance()  # Skip ')'

            return Node(NodeType.FUNCTION_CALL, name=func_type, nodes=args)

        # For PRINT and OUTPUT, we need expressions
        # Disable assignment parsing in PRINT/OUTPUT expressions to allow comparisons
        args.append(self.expr(allow_assignment=False))

        while self.current_token.type == TokenType.COMMA:
            self.advance()  # Skip ','
            args.append(self.expr(allow_assignment=False))

        if func_type in ['PRINT', 'OUTPUT']:
            return Node(NodeType.PRINT, nodes=args)

    def input_expr(self):
        """
        Handle INPUT command: input "filename.txt" [to streamName]

        Syntax:
            input "file.txt"           # Open for reading (implicit stream)
            input "file.txt" to data   # Open to named stream
            input chosenFile           # Use variable containing filename
        """
        self.advance()  # Skip 'INPUT'

        # Parse filename expression (can be string literal or variable)
        filename_expr = self.arith_expr()

        # Check for 'to streamName'
        stream_name = None
        if (self.current_token.type == TokenType.KEYWORD and
            self.current_token.name == 'TO'):
            self.advance()  # Skip 'TO'

            if self.current_token.type != TokenType.IDENTIFIER:
                raise Exception("Expected stream name after 'TO'")

            stream_name = self.current_token.name
            self.advance()  # Skip stream name

        # Create FILE_INPUT node
        # nodes[0] = filename expression (can be STRING node or IDENTIFIER node)
        # name = stream_name (or None for implicit)
        return Node(NodeType.FILE_INPUT,
                   name=stream_name,
                   nodes=[filename_expr])

    def output_expr(self):
        """
        Handle OUTPUT command: output "filename.txt" [from streamName] [append]

        Syntax:
            output "file.txt"              # Write implicit stream to file
            output "file.txt" from report  # Write named stream to file
            output "file.txt" append       # Append mode
            output chosenFile              # Use variable containing filename
        """
        self.advance()  # Skip 'OUTPUT'

        # Parse filename expression (can be string literal or variable)
        filename_expr = self.arith_expr()

        # Check for 'from streamName'
        stream_name = None
        if (self.current_token.type == TokenType.KEYWORD and
            self.current_token.name == 'FROM'):
            self.advance()  # Skip 'FROM'

            if self.current_token.type != TokenType.IDENTIFIER:
                raise Exception("Expected stream name after 'FROM'")

            stream_name = self.current_token.name
            self.advance()  # Skip stream name

        # Check for 'append'
        append = False
        if (self.current_token.type == TokenType.KEYWORD and
            self.current_token.name == 'APPEND'):
            append = True
            self.advance()  # Skip 'APPEND'

        # Create FILE_OUTPUT node
        # nodes[0] = filename expression (can be STRING node or IDENTIFIER node)
        # name = stream_name (or None for implicit)
        # value = append flag
        return Node(NodeType.FILE_OUTPUT,
                   name=stream_name,
                   value=append,
                   nodes=[filename_expr])

    def read_expr(self):
        """
        Handle READ command: read [from streamName]

        Syntax:
            read              # Read next line from implicit input into 'line'
            read from data    # Read from named stream into 'line'
        """
        self.advance()  # Skip 'READ'

        # Check for 'from streamName'
        stream_name = None
        if (self.current_token.type == TokenType.KEYWORD and
            self.current_token.name == 'FROM'):
            self.advance()  # Skip 'FROM'

            if self.current_token.type != TokenType.IDENTIFIER:
                raise Exception("Expected stream name after 'FROM'")

            stream_name = self.current_token.name
            self.advance()  # Skip stream name

        # Create FILE_READ node
        # name = stream_name (or None for implicit)
        return Node(NodeType.FILE_READ, name=stream_name)

    def write_expr(self):
        """
        Handle WRITE command: write [value] [to streamName]

        Syntax:
            write                    # Write current 'line' to implicit output
            write "text"             # Write literal text
            write var1 var2 var3     # Concatenate and write
            write to report          # Write current 'line' to named stream
            write value to report    # Write value to named stream
        """
        self.advance()  # Skip 'WRITE'

        # Check if this is just "write to streamName" (no value)
        if (self.current_token.type == TokenType.KEYWORD and
            self.current_token.name == 'TO'):
            # write to streamName - write current 'line' variable
            self.advance()  # Skip 'TO'

            if self.current_token.type != TokenType.IDENTIFIER:
                raise Exception("Expected stream name after 'TO'")

            stream_name = self.current_token.name
            self.advance()  # Skip stream name

            # Create FILE_WRITE node with no value (will use 'line' variable)
            return Node(NodeType.FILE_WRITE, name=stream_name, nodes=[])

        # Check if this is just "write" with no arguments
        # Keywords that start a new statement (not arguments to write)
        # NOTE: 'LINE' is excluded because it can be used as a variable in expressions
        statement_keywords = [
            'ENDIF', 'ELSE', 'ELSEIF', 'NEXT', 'LOOP', 'UNTIL',  # Control flow
            'READ', 'WRITE', 'INPUT', 'OUTPUT',  # File I/O
            'IF', 'UNLESS', 'DO', 'FOR', 'WHILE',  # Loop/conditional starts
            'SET', 'INCREMENT', 'DECREMENT',  # Assignments
            'AGAIN', 'LEAVE'  # Loop control
        ]
        if (self.current_token.type == TokenType.EOF or
            self.current_token.type == TokenType.NL or
            (self.current_token.type == TokenType.KEYWORD and
             self.current_token.name in statement_keywords and
             self.current_token.name != 'LINE')):  # LINE can be used as a variable
            # write - write current 'line' variable to implicit output
            return Node(NodeType.FILE_WRITE, name=None, nodes=[])

        # Parse the value expression
        value_expr = self.expr(allow_assignment=False, allow_postfix_conditional=False)

        # Check for 'to streamName'
        stream_name = None
        if (self.current_token.type == TokenType.KEYWORD and
            self.current_token.name == 'TO'):
            self.advance()  # Skip 'TO'

            if self.current_token.type != TokenType.IDENTIFIER:
                raise Exception("Expected stream name after 'TO'")

            stream_name = self.current_token.name
            self.advance()  # Skip stream name

        # Create FILE_WRITE node
        # nodes[0] = value expression (or empty for current 'line')
        # name = stream_name (or None for implicit)
        return Node(NodeType.FILE_WRITE, name=stream_name, nodes=[value_expr])

    def error_expr(self):
        """
        Handle ERROR command: error "message" [if condition]

        Syntax:
            error "message"
            error "message" if condition

        Note: Postfix conditionals are handled by wrapping the ERROR node in an IF node
        """
        self.advance()  # Skip 'ERROR'

        # Parse the error message expression (string concatenation allowed)
        message_expr = self.arith_expr()

        # Create ERROR node
        return Node(NodeType.ERROR, nodes=[message_expr])

    def refresh_expr(self):
        """
        Handle REFRESH command: refresh

        Syntax:
            refresh

        REFRESH updates the UI during long-running operations.
        In the modern implementation, this is a no-op (UI updates automatically).
        """
        self.advance()  # Skip 'REFRESH'

        # Create REFRESH node (no arguments)
        return Node(NodeType.REFRESH)

    def copy_lines_expr(self):
        """
        Handle COPY LINES command: copy lines [from stream] [to stream] where/until condition

        Syntax:
            copy lines where condition                    # Implicit input/output
            copy lines from data where condition          # Named input, implicit output
            copy lines to report where condition          # Implicit input, named output
            copy lines from data to report where condition # Named input/output
            copy lines until condition                    # Copy until condition is true
        """
        self.advance()  # Skip 'COPY'

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'LINES':
            raise Exception("Expected 'LINES' after 'COPY'")

        self.advance()  # Skip 'LINES'

        # Check for optional 'FROM streamName'
        from_stream = None
        if self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'FROM':
            self.advance()  # Skip 'FROM'

            if self.current_token.type != TokenType.IDENTIFIER:
                raise Exception("Expected stream name after 'FROM'")

            from_stream = self.current_token.name
            self.advance()  # Skip stream name

        # Check for optional 'TO streamName'
        to_stream = None
        if self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'TO':
            self.advance()  # Skip 'TO'

            if self.current_token.type != TokenType.IDENTIFIER:
                raise Exception("Expected stream name after 'TO'")

            to_stream = self.current_token.name
            self.advance()  # Skip stream name

        # Expect WHERE or UNTIL
        if self.current_token.type != TokenType.KEYWORD or self.current_token.name not in ['WHERE', 'UNTIL']:
            raise Exception("Expected 'WHERE' or 'UNTIL' after 'COPY LINES'")

        condition_type = self.current_token.name  # 'WHERE' or 'UNTIL'
        self.advance()  # Skip WHERE/UNTIL

        # Parse the condition
        condition = self.expr(allow_assignment=False, allow_postfix_conditional=False)

        # Create COPY_LINES node
        # nodes[0] = from_stream (STRING node or None)
        # nodes[1] = to_stream (STRING node or None)
        # nodes[2] = condition
        # nodes[3] = condition_type (STRING node: 'WHERE' or 'UNTIL')
        from_node = Node(NodeType.STRING, name=from_stream) if from_stream else None
        to_node = Node(NodeType.STRING, name=to_stream) if to_stream else None
        condition_type_node = Node(NodeType.STRING, name=condition_type)

        return Node(NodeType.COPY_LINES, nodes=[from_node, to_node, condition, condition_type_node])

    def skip_lines_expr(self):
        """
        Handle SKIP LINES command: skip lines [from stream] until condition

        Syntax:
            skip lines until condition           # Skip from implicit input
            skip lines from data until condition # Skip from named stream

        Skips lines until the condition is true, then stops.
        Sets the 'found' variable to 1 if a matching line was found, 0 otherwise.
        """
        self.advance()  # Skip 'SKIP'

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'LINES':
            raise Exception("Expected 'LINES' after 'SKIP'")

        self.advance()  # Skip 'LINES'

        # Check for optional 'FROM streamName'
        from_stream = None
        if self.current_token.type == TokenType.KEYWORD and self.current_token.name == 'FROM':
            self.advance()  # Skip 'FROM'

            if self.current_token.type != TokenType.IDENTIFIER:
                raise Exception("Expected stream name after 'FROM'")

            from_stream = self.current_token.name
            self.advance()  # Skip stream name

        # Expect UNTIL
        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'UNTIL':
            raise Exception("Expected 'UNTIL' after 'SKIP LINES'")

        self.advance()  # Skip 'UNTIL'

        # Parse the condition
        condition = self.expr(allow_assignment=False, allow_postfix_conditional=False)

        # Create SKIP_LINES node
        # nodes[0] = from_stream (STRING node or None)
        # nodes[1] = condition
        from_node = Node(NodeType.STRING, name=from_stream) if from_stream else None

        return Node(NodeType.SKIP_LINES, nodes=[from_node, condition])

    def include_expr(self):
        """Handle include statements: INCLUDE "filename" """
        self.advance()  # Skip 'INCLUDE'
        if self.current_token.type != TokenType.STRING:
            raise Exception("Expected string literal after INCLUDE")

        filename = self.current_token.name
        self.advance()  # Skip string literal

        return Node(NodeType.INCLUDE, name=filename)

    # REMOVED: return_expr() - Frogbit has no user-defined functions
    # REMOVED: call_expr() - Frogbit has no user-defined functions

    def block_expr(self, terminators):
        """Parse a block of code until one of the terminator keywords is reached"""
        # Skip any separators
        self.sep_expr()

        statements = []

        while (self.current_token.type != TokenType.EOF and
               not (self.current_token.type == TokenType.KEYWORD and
                   self.current_token.name in terminators)):

            statements.append(self.expr())
            self.sep_expr()  # Skip any separators between statements

        return Node(NodeType.BLOCK, nodes=statements)

    def sep_expr(self):
        """Skip any separator tokens (newlines)"""
        count = 0
        while self.current_token.type == TokenType.NL:
            count += 1
            self.advance()

        return count

    # REMOVED: case_expr() - Frogbit uses IF/ELSEIF instead of CASE statements

    def repeat_until_expr(self):
        """Handle REPEAT-UNTIL loops: REPEAT statements UNTIL condition"""
        self.advance()  # Skip 'REPEAT'

        # Parse the loop body
        body = self.block_expr(['UNTIL'])

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'UNTIL':
            raise Exception("Expected 'UNTIL' after REPEAT block")

        self.advance()  # Skip 'UNTIL'

        # Parse the condition (disable assignment parsing to allow comparisons)
        condition = self.expr(allow_assignment=False)

        return Node(NodeType.REPEAT_UNTIL, nodes=[body, condition])        # Parse the condition (disable assignment parsing to allow comparisons)
        condition = self.expr(allow_assignment=False)

        return Node(NodeType.REPEAT_UNTIL, nodes=[body, condition])

    def choose_expr(self):
        """Handle CHOOSE commands: choose input/output/button/list"""
        self.advance()  # Skip 'CHOOSE'

        if self.current_token.type != TokenType.KEYWORD:
            raise Exception("Expected keyword after CHOOSE (INPUT/OUTPUT/BUTTON/LIST)")

        choose_type = self.current_token.name

        if choose_type == 'INPUT':
            return self.choose_input_expr()
        elif choose_type == 'OUTPUT':
            return self.choose_output_expr()
        elif choose_type == 'BUTTON':
            return self.choose_button_expr()
        elif choose_type == 'LIST':
            return self.choose_list_expr()
        else:
            raise Exception(f"Unexpected CHOOSE type: {choose_type}")

    def choose_input_expr(self):
        """Parse: choose input "pattern" [title "..."]"""
        self.advance()  # Skip 'INPUT'

        # Parse file pattern (should be a string)
        pattern = self.expr(allow_postfix_conditional=False)

        # Parse optional title
        title = None
        if (self.current_token.type == TokenType.KEYWORD and
            self.current_token.name == 'TITLE'):
            self.advance()  # Skip 'TITLE'
            title = self.expr(allow_postfix_conditional=False)

        return Node(NodeType.CHOOSE_INPUT, nodes=[pattern] + ([title] if title else []))

    def choose_output_expr(self):
        """Parse: choose output [defaultExt "..."] [title "..."]"""
        self.advance()  # Skip 'OUTPUT'

        # Parse optional defaultExt
        default_ext = None
        if (self.current_token.type == TokenType.KEYWORD and
            self.current_token.name == 'DEFAULTEXT'):
            self.advance()  # Skip 'DEFAULTEXT'
            default_ext = self.expr(allow_postfix_conditional=False)

        # Parse optional title
        title = None
        if (self.current_token.type == TokenType.KEYWORD and
            self.current_token.name == 'TITLE'):
            self.advance()  # Skip 'TITLE'
            title = self.expr(allow_postfix_conditional=False)

        # Nodes: [defaultExt (or None), title (or None)]
        nodes = []
        if default_ext:
            nodes.append(default_ext)
        if title:
            nodes.append(title)

        return Node(NodeType.CHOOSE_OUTPUT, nodes=nodes, name='hasExt' if default_ext else 'noExt')

    def choose_button_expr(self):
        """Parse: choose button "btn1" or "btn2" [or "btn3"...] [title "..."]"""
        self.advance()  # Skip 'BUTTON'

        # Parse button names separated by 'or'
        # Use arith_expr instead of expr to avoid OR being parsed as logical operator
        buttons = []
        buttons.append(self.arith_expr())  # Parse first button name

        while (self.current_token.type == TokenType.KEYWORD and
               self.current_token.name == 'OR'):
            self.advance()  # Skip 'OR'
            buttons.append(self.arith_expr())  # Parse next button name

        # Parse optional title
        title = None
        if (self.current_token.type == TokenType.KEYWORD and
            self.current_token.name == 'TITLE'):
            self.advance()  # Skip 'TITLE'
            title = self.arith_expr()

        # Nodes: [button1, button2, ..., title (optional)]
        return Node(NodeType.CHOOSE_BUTTON, nodes=buttons + ([title] if title else []))

    def choose_list_expr(self):
        """Parse: choose list item from <variable> [title "..."]"""
        self.advance()  # Skip 'LIST'

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'ITEM':
            raise Exception("Expected 'ITEM' after 'CHOOSE LIST'")
        self.advance()  # Skip 'ITEM'

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'FROM':
            raise Exception("Expected 'FROM' after 'CHOOSE LIST ITEM'")
        self.advance()  # Skip 'FROM'

        # Parse variable name containing the list
        if self.current_token.type != TokenType.IDENTIFIER:
            raise Exception("Expected variable name after 'FROM'")
        var_name = self.current_token.name
        self.advance()

        # Parse optional title
        title = None
        if (self.current_token.type == TokenType.KEYWORD and
            self.current_token.name == 'TITLE'):
            self.advance()  # Skip 'TITLE'
            title = self.expr(allow_postfix_conditional=False)

        # name = variable name, nodes = [title (optional)]
        return Node(NodeType.CHOOSE_LIST, name=var_name, nodes=[title] if title else [])

    def get_input_expr(self):
        """Parse: get input line prompt "..." into <variable>"""
        self.advance()  # Skip 'GET'

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'INPUT':
            raise Exception("Expected 'INPUT' after 'GET'")
        self.advance()  # Skip 'INPUT'

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'LINE':
            raise Exception("Expected 'LINE' after 'GET INPUT'")
        self.advance()  # Skip 'LINE'

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'PROMPT':
            raise Exception("Expected 'PROMPT' after 'GET INPUT LINE'")
        self.advance()  # Skip 'PROMPT'

        # Parse prompt string
        prompt = self.expr(allow_postfix_conditional=False)

        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'INTO':
            raise Exception("Expected 'INTO' after prompt in GET INPUT LINE")
        self.advance()  # Skip 'INTO'

        if self.current_token.type != TokenType.IDENTIFIER:
            raise Exception("Expected variable name after 'INTO'")

        var_name = self.current_token.name
        self.advance()

        # name = variable name, nodes = [prompt]
        return Node(NodeType.GET_INPUT_LINE, name=var_name, nodes=[prompt])

    def shell_execute_expr(self):
        """Parse: shell execute "command" [with "args"] [wait/nowait]"""
        self.advance()  # Skip 'SHELL'
        
        if self.current_token.type != TokenType.KEYWORD or self.current_token.name != 'EXECUTE':
            raise Exception("Expected 'EXECUTE' after 'SHELL'")
        self.advance()  # Skip 'EXECUTE'
        
        # Parse command (string or expression)
        command = self.arith_expr()
        
        # Parse optional 'with "args"'
        args = None
        if (self.current_token.type == TokenType.KEYWORD and
            self.current_token.name == 'WITH'):
            self.advance()  # Skip 'WITH'
            args = self.arith_expr()
        
        # Parse optional wait/nowait
        wait = True  # Default is to wait
        if (self.current_token.type == TokenType.KEYWORD):
            if self.current_token.name == 'WAIT':
                self.advance()
                wait = True
            elif self.current_token.name == 'NOWAIT':
                self.advance()
                wait = False
        
        # nodes: [command, args (optional)]
        # name: 'wait' or 'nowait'
        nodes = [command]
        if args:
            nodes.append(args)
        
        return Node(NodeType.SHELL_EXECUTE, name='wait' if wait else 'nowait', nodes=nodes)
    
    def sendkeys_expr(self):
        """Parse: sendkeys "text" or sendkeys variable"""
        self.advance()  # Skip 'SENDKEYS'
        
        # Parse the text/variable to send
        keys = self.arith_expr()
        
        return Node(NodeType.SENDKEYS, nodes=[keys])
