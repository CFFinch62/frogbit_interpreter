from enum import Enum, auto

# Node Types
class NodeType(Enum):
    NULL = auto()
    NUMBER = auto()
    ADD = auto()
    SUBTRACT = auto()
    DIVIDE = auto()
    MULTIPLY = auto()
    POWER = auto()
    CONCAT = auto()   # String concatenation (&)
    PLUS = auto()     # Unary plus
    MINUS = auto()    # Unary minus
    VAR_ASSIGN = auto()
    VAR_ACCESS = auto()
    AND = auto()
    OR = auto()
    NOT = auto()
    GT = auto()
    LT = auto()
    GTE = auto()
    LTE = auto()
    EE = auto()
    NE = auto()
    IF = auto()
    IF_ELSE = auto()
    FOR = auto()
    WHILE = auto()
    DO_LOOP = auto()        # do ... loop (infinite)
    DO_UNTIL = auto()       # do until condition ... loop (pre-test)
    DO_LOOP_WHILE = auto()  # do ... loop while condition (post-test)
    PRINT = auto()
    INPUT = auto()
    STRING = auto()
    LIST = auto()
    BLOCK = auto()
    INCLUDE = auto()
    REPEAT_UNTIL = auto()
    MODULO = auto()
    INT_DIVIDE = auto()
    REMAINDER = auto()
    BOOLEAN = auto()
    ARRAY_ACCESS = auto()
    ARRAY_ASSIGN = auto()
    AGAIN = auto()      # Continue loop (Frogbit)
    LEAVE = auto()      # Break loop (Frogbit)
    MATCHES = auto()    # Pattern matching (Frogbit)
    FILE_INPUT = auto() # Open file for reading (Frogbit)
    FILE_OUTPUT = auto()# Open file for writing (Frogbit)
    FILE_READ = auto()  # Read line from stream (Frogbit)
    FILE_WRITE = auto() # Write line to stream (Frogbit)
    FOR_EACH_LINE = auto() # For each line loop (Frogbit)
    FOR_EACH_FILE = auto() # For each file loop (Frogbit)
    COPY_LINES = auto() # Copy lines with condition (Frogbit)
    SKIP_LINES = auto() # Skip lines until condition (Frogbit)
    SOMELEFT = auto()   # Check if stream has more data (Frogbit)
    METHOD_CALL = auto() # Method-style call (Frogbit): obj method args
    TREE_ACCESS = auto() # Tree access (Frogbit): tree@key or tree@k1@k2
    TREE_ASSIGN = auto() # Tree assignment (Frogbit): set tree@key = value
    # Dialog commands (Frogbit)
    CHOOSE_INPUT = auto()  # choose input "pattern" [title "..."]
    CHOOSE_OUTPUT = auto() # choose output [defaultExt "..."] [title "..."]
    CHOOSE_BUTTON = auto() # choose button "btn1" or "btn2" [title "..."]
    CHOOSE_LIST = auto()   # choose list item from var [title "..."]
    GET_INPUT_LINE = auto() # get input line prompt "..." into var
    # System commands (Frogbit)
    SHELL_EXECUTE = auto()  # shell execute "command" [with "args"] [wait/nowait]
    SENDKEYS = auto()       # sendkeys "text"
    ERROR = auto()          # error "message" [if condition]
    REFRESH = auto()        # refresh - update UI during long operations

# Node class
class Node:
    def __init__(self, type_: NodeType, value=None, name=None, nodes=None):
        self.type = type_
        self.value = value
        self.name = name
        self.nodes = nodes or []

    def __repr__(self):
        result = f"{self.type.name}"

        if self.value is not None:
            result += f":{self.value}"
        if self.name is not None:
            result += f":{self.name}"

        if self.nodes:
            result += f"[{', '.join(str(node) for node in self.nodes)}]"

        return result