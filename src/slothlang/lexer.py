"""SlothLang lexer — transforms source text into a stream of tokens.

The lexer is a stateful scanner: it holds the source string and a cursor
position, then walks the text character by character. Each call to
``tokenize()`` returns the complete list of tokens (including a trailing
EOF sentinel).

Public API
----------
>>> from slothlang.lexer import Lexer
>>> tokens = Lexer("x = 5 + 3 * y").tokenize()

Design notes
------------
- Whitespace (spaces, tabs, newlines) is **skipped**, never emitted as a token.
- Newlines still advance the line counter so error positions stay accurate.
- The lexer does **not** try to recover from errors: the first unexpected
  character raises ``LexerError`` immediately.
"""

from slothlang.tokens import LexerError, Token, TokenType


class Lexer:
    """Hand-written scanner that produces ``Token`` objects from source text.

    Usage::

        tokens = Lexer("x = 5").tokenize()
        for tok in tokens:
            print(tok)

    The ``tokenize()`` method always includes an ``EOF`` token at the end
    of the list, even for empty input.
    """

    def __init__(self, source: str) -> None:
        self._source = source
        self._pos = 0  # current character index
        self._line = 1  # 1-based line number
        self._column = 1  # 1-based column number

    # -- Character helpers --------------------------------------------------

    def _peek(self) -> str | None:
        """Return the current character without advancing, or None at end."""
        if self._pos < len(self._source):
            return self._source[self._pos]
        return None

    def _advance(self) -> str:
        """Consume the current character and return it, advancing position.

        Also tracks line/column for accurate position reporting.
        """
        char = self._source[self._pos]
        self._pos += 1
        if char == "\n":
            self._line += 1
            self._column = 1
        else:
            self._column += 1
        return char

    def _skip_whitespace(self) -> None:
        """Skip spaces, tabs, and newlines — these never become tokens."""
        while self._peek() is not None and self._peek().isspace():
            self._advance()

    # -- Token scanners -----------------------------------------------------

    def _read_integer(self) -> Token:
        """Consume a sequence of digits and return an INTEGER token.

        Records the starting position before reading so the token's line
        and column point to the first digit.
        """
        start_line = self._line
        start_col = self._column
        digits: list[str] = []

        while self._peek() is not None and self._peek().isdigit():
            digits.append(self._advance())

        value = int("".join(digits))
        return Token(TokenType.INTEGER, value, line=start_line, column=start_col)

    def _read_identifier(self) -> Token:
        """Consume a sequence of letters and return an IDENTIFIER token.

        Only ascii letters (a-z, A-Z) are valid identifier characters.
        This keeps the first milestone simple — no underscores or digits
        inside identifiers yet.
        """
        start_line = self._line
        start_col = self._column
        chars: list[str] = []

        while self._peek() is not None and self._peek().isalpha():
            chars.append(self._advance())

        return Token(
            TokenType.IDENTIFIER, "".join(chars), line=start_line, column=start_col
        )

    # -- Main entry point ---------------------------------------------------

    def tokenize(self) -> list[Token]:
        """Walk the entire source and return a list of tokens (ending with EOF).

        Raises:
            LexerError: If an unexpected character is encountered.
        """
        tokens: list[Token] = []

        while True:
            self._skip_whitespace()

            char = self._peek()
            if char is None:
                # We reached the end of the source
                break

            # Every single-character operator is a one-to-one mapping
            single_char_tokens: dict[str, TokenType] = {
                "=": TokenType.ASSIGN,
                "+": TokenType.PLUS,
                "-": TokenType.MINUS,
                "*": TokenType.STAR,
                "/": TokenType.SLASH,
                "(": TokenType.LPAREN,
                ")": TokenType.RPAREN,
            }

            if char in single_char_tokens:
                start_line = self._line
                start_col = self._column
                self._advance()
                tokens.append(
                    Token(
                        single_char_tokens[char],
                        char,
                        line=start_line,
                        column=start_col,
                    )
                )
            elif char.isdigit():
                tokens.append(self._read_integer())
            elif char.isalpha():
                tokens.append(self._read_identifier())
            else:
                # Nothing we know how to handle — surface the problem clearly
                raise LexerError(char, self._line, self._column)

        tokens.append(Token(TokenType.EOF, "", line=self._line, column=self._column))
        return tokens
