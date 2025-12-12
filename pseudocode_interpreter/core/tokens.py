from enum import Enum, auto

# Token Types for Frogbit Language
class TokenType(Enum):
    # Literals
    NUMBER = auto()
    STRING = auto()
    IDENTIFIER = auto()

    # Operators
    PLUS = auto()
    MINUS = auto()
    MULTIPLY = auto()
    DIVIDE = auto()
    POW = auto()

    # Comparison operators (Frogbit uses = for equality, <> for not-equal)
    EQ = auto()       # = (assignment and equality)
    NE = auto()       # <> (not equals)
    LT = auto()       # <
    GT = auto()       # >
    LTE = auto()      # <=
    GTE = auto()      # >=

    # Delimiters
    LPAREN = auto()
    RPAREN = auto()
    LSQBRACKET = auto()  # [ for arrays
    RSQBRACKET = auto()  # ] for arrays
    COMMA = auto()
    COLON = auto()       # : for case statements
    AT = auto()          # @ for tree access
    TILDE = auto()       # ~ for pattern captures
    PIPE = auto()        # | for delimited text

    # Special
    NL = auto()          # Newline
    EOF = auto()         # End of file
    KEYWORD = auto()     # Reserved words

# Token class
class Token:
    def __init__(self, type_: TokenType, value=None, name=None, line_num=1):
        self.type = type_
        self.value = value
        self.name = name
        self.line_num = line_num

    def __repr__(self):
        if self.value is not None:
            return f"{self.type.name}:{self.value}"
        elif self.name is not None:
            return f"{self.type.name}:{self.name}"
        else:
            return f"{self.type.name}"