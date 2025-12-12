from typing import List
from .tokens import Token, TokenType

# Lexer class
class Lexer:
    # Frogbit language keywords (case-insensitive)
    KEYWORDS = [
        # Control flow
        'IF', 'THEN', 'ELSE', 'ELSEIF', 'ELSIF', 'ENDIF', 'UNLESS',
        'DO', 'LOOP', 'WHILE', 'ENDWHILE', 'UNTIL', 'REPEAT', 'FOR', 'EACH', 'NEXT', 'IN',  
        'AGAIN', 'LEAVE', 'LINE',  # LINE is both a keyword (for each line) and implicit variable

        # File I/O
        'INPUT', 'OUTPUT', 'READ', 'WRITE', 'COPY', 'SKIP',
        'FROM', 'TO', 'WHERE', 'LINES', 'APPEND',

        # Pattern matching
        'MATCHES',

        # String methods (method-style syntax)
        'BEGINSWITH', 'CONTAINS', 'EXCEPTLAST', 'EXCEPTFIRST',
        'WITHALL', 'WITHFIRST', 'REPLACEDBY',
        'TRIM', 'LASTWORD', 'FIRSTWORD',

        # File/path methods
        'FILEEXISTS', 'DIRECTORYOF', 'NAMEOF', 'EXTENSIONOF',

        # Stream functions
        'SOMELEFT', 'FOUND',

        # Variables
        'SET', 'INCREMENT', 'DECREMENT', 'DELETE',

        # User interaction
        'CHOOSE', 'GET', 'BUTTON', 'LIST', 'ITEM', 'MENU', 'PROMPT',
        'TITLE', 'DEFAULTEXT', 'ATMOUSEPOINTER', 'TRAPCANCEL',

        # System commands
        'SHELL', 'EXECUTE', 'SENDKEYS', 'FOREGROUND', 'WAIT',
        'NOWAIT', 'MINIMISED', 'WITH',

        # Control commands
        'ERROR', 'PAUSE', 'STATUS', 'REFRESH', 'RESET',

        # Logical operators
        'AND', 'OR', 'NOT',

        # Built-in values
        'TRUE', 'FALSE',

        # Other keywords
        'OF', 'BY', 'INTO', 'KEY', 'FILE', 'CHILDREN', 'VALUE',
        'WORD'
    ]

    def __init__(self, code: str):
        self.code = code
        self.cursor_pos = 0
        self.current_char = self.code[0] if len(self.code) > 0 else None
        self.line_num = 1

    def advance(self):
        """Advance the cursor position and set the current character"""
        if self.current_char == '\n':
            self.line_num += 1
        self.cursor_pos += 1
        if self.cursor_pos < len(self.code):
            self.current_char = self.code[self.cursor_pos]
        else:
            self.current_char = None

    def generate_tokens(self) -> List[Token]:
        """Convert code string into a list of tokens"""
        tokens = []

        while self.current_char is not None:
            if self.current_char == '\n':
                tokens.append(Token(TokenType.NL, line_num=self.line_num))
                self.advance()
            elif self.current_char.isspace():
                self.advance()
            elif self.current_char.isdigit() or self.current_char == '.':
                tokens.append(self.generate_number())
            elif self.current_char.isalpha():
                tokens.append(self.generate_word())
            elif self.current_char == '"' or self.current_char == "'":
                tokens.append(self.generate_string())
            elif self.current_char == '+':
                tokens.append(Token(TokenType.PLUS, line_num=self.line_num))
                self.advance()
            elif self.current_char == '-':
                tokens.append(Token(TokenType.MINUS, line_num=self.line_num))
                self.advance()
            elif self.current_char == '*':
                tokens.append(Token(TokenType.MULTIPLY, line_num=self.line_num))
                self.advance()
            elif self.current_char == '/':
                # Check for '//' comment
                self.advance()
                if self.current_char == '/':
                    # Skip the entire comment line
                    while self.current_char is not None and self.current_char != '\n':
                        self.advance()
                else:
                    # It's a division operator
                    tokens.append(Token(TokenType.DIVIDE, line_num=self.line_num))
            elif self.current_char == '^':
                tokens.append(Token(TokenType.POW, line_num=self.line_num))
                self.advance()
            elif self.current_char == '(':
                tokens.append(Token(TokenType.LPAREN, line_num=self.line_num))
                self.advance()
            elif self.current_char == ')':
                tokens.append(Token(TokenType.RPAREN, line_num=self.line_num))
                self.advance()
            elif self.current_char == '[':
                tokens.append(Token(TokenType.LSQBRACKET, line_num=self.line_num))
                self.advance()
            elif self.current_char == ']':
                tokens.append(Token(TokenType.RSQBRACKET, line_num=self.line_num))
                self.advance()
            elif self.current_char == ':':
                tokens.append(Token(TokenType.COLON, line_num=self.line_num))
                self.advance()
            elif self.current_char == '@':
                tokens.append(Token(TokenType.AT, line_num=self.line_num))
                self.advance()
            elif self.current_char == '~':
                tokens.append(Token(TokenType.TILDE, line_num=self.line_num))
                self.advance()
            elif self.current_char == '|':
                tokens.append(Token(TokenType.PIPE, line_num=self.line_num))
                self.advance()
            elif self.current_char == '=':
                # Frogbit uses single '=' for both assignment and equality
                tokens.append(Token(TokenType.EQ, line_num=self.line_num))
                self.advance()
            elif self.current_char == '<':
                line_num = self.line_num  # Store line number before advancing
                self.advance()
                # Check for '<=' or '<-' or '<>'
                if self.current_char == '=':
                    tokens.append(Token(TokenType.LTE, line_num=line_num))
                    self.advance()
                elif self.current_char == '-':
                    tokens.append(Token(TokenType.EQ, line_num=line_num))  # Treat '<-' as assignment
                    self.advance()
                elif self.current_char == '>':
                    tokens.append(Token(TokenType.NE, line_num=line_num))  # '<>' is not equal
                    self.advance()
                else:
                    tokens.append(Token(TokenType.LT, line_num=line_num))
            elif self.current_char == '>':
                # Check for '>='
                line_num = self.line_num  # Store line number before advancing
                self.advance()
                if self.current_char == '=':
                    tokens.append(Token(TokenType.GTE, line_num=line_num))
                    self.advance()
                else:
                    tokens.append(Token(TokenType.GT, line_num=line_num))
            elif self.current_char == '!':
                # Check for '!='
                line_num = self.line_num  # Store line number before advancing
                self.advance()
                if self.current_char == '=':
                    tokens.append(Token(TokenType.NE, line_num=line_num))
                    self.advance()
                else:
                    raise Exception(f"Invalid character after '!' at line {line_num}")
            elif self.current_char == ',':
                tokens.append(Token(TokenType.COMMA, line_num=self.line_num))
                self.advance()
            # REMOVED: Semicolon handling - Frogbit uses newlines as statement separators
            else:
                raise Exception(f"Illegal character '{self.current_char}' at line {self.line_num}")

        return tokens

    def generate_number(self) -> Token:
        """Generate a number token from consecutive digits and decimal point"""
        num_str = ""
        decimal_point_count = 0
        line_num = self.line_num  # Store line number at start of token

        while self.current_char is not None and (self.current_char.isdigit() or self.current_char == '.'):
            if self.current_char == '.':
                decimal_point_count += 1
                if decimal_point_count > 1:
                    break

            num_str += self.current_char
            self.advance()

        if num_str.startswith('.'):
            num_str = '0' + num_str
        if num_str.endswith('.'):
            num_str += '0'

        return Token(TokenType.NUMBER, float(num_str), line_num=line_num)

    def generate_word(self) -> Token:
        """Generate an identifier or keyword token from consecutive letters"""
        word = ""
        line_num = self.line_num  # Store line number at start of token

        while self.current_char is not None and (self.current_char.isalnum() or self.current_char == '_'):
            word += self.current_char
            self.advance()

        # Frogbit keywords are case-insensitive
        if word.upper() in self.KEYWORDS:
            return Token(TokenType.KEYWORD, name=word.upper(), line_num=line_num)
        else:
            return Token(TokenType.IDENTIFIER, name=word, line_num=line_num)

    def generate_string(self) -> Token:
        """Generate a string token from text between quotes"""
        string = ""
        quote_char = self.current_char
        line_num = self.line_num  # Store line number at start of token
        self.advance()  # Skip the opening quote

        # Handle escape characters and collect the string
        while self.current_char is not None and self.current_char != quote_char:
            if self.current_char == '\\':
                self.advance()
                if self.current_char == 'n':
                    string += '\n'
                elif self.current_char == 't':
                    string += '\t'
                elif self.current_char == '\\':
                    string += '\\'
                elif self.current_char == quote_char:
                    string += quote_char
                else:
                    string += '\\' + self.current_char
            else:
                string += self.current_char
            self.advance()

        # Skip the closing quote
        self.advance()

        return Token(TokenType.STRING, name=string, line_num=line_num)