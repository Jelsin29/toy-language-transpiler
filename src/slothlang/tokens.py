"""Token types and Token dataclass for the SlothLang lexer.

Token types represent every kind of lexical unit the lexer can produce.
Each Token carries its type, value, and source position so error messages
can point to exactly where something went wrong.
"""

from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    """All token types the lexer can emit.

    Single-character operators get their own type because there is no
    ambiguity — '=' is always assignment, '+' is always addition, etc.
    """

    # Literals
    INTEGER = auto()
    IDENTIFIER = auto()

    # Operators
    ASSIGN = auto()  # =
    PLUS = auto()  # +
    MINUS = auto()  # -
    STAR = auto()  # *
    SLASH = auto()  # /

    # Grouping
    LPAREN = auto()  # (
    RPAREN = auto()  # )

    # Sentinel
    EOF = auto()


@dataclass(frozen=True)
class Token:
    """A single lexical token with source position tracking.

    Frozen so tokens are immutable — you should never modify a token
    after it is created, only produce new ones.

    Attributes:
        type: The TokenType category (INTEGER, IDENTIFIER, etc.)
        value: The literal string from source, or the integer value for INTEGER tokens.
        line: 1-based line number where the token starts.
        column: 1-based column number where the token starts.
    """

    type: TokenType
    value: str | int
    line: int
    column: int

    def __repr__(self) -> str:
        return f"Token({self.type.name}, {self.value!r}, line={self.line}, col={self.column})"


class LexerError(Exception):
    """Raised when the lexer hits a character it cannot classify.

    Carries position information so the user can find the problem.
    """

    def __init__(self, char: str, line: int, column: int) -> None:
        self.char = char
        self.line = line
        self.column = column
        super().__init__(
            f"Unexpected character {char!r} at line {line}, column {column}"
        )
