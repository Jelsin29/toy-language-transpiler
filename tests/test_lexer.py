"""Tests for the SlothLang lexer.

Each test maps to a spec scenario from the SDD spec for milestone-1-lexer.
Tests cover: integers, identifiers, operators, whitespace skipping,
EOF token, and error handling for unexpected characters.

Convention: ``Lexer.tokenize()`` always appends a trailing EOF token.
Most tests strip it with ``_content(tokens)`` so they only assert on
the meaningful tokens.
"""

import pytest

from slothlang.lexer import Lexer
from slothlang.tokens import LexerError, Token, TokenType


def _content(tokens: list[Token]) -> list[Token]:
    """Strip the trailing EOF sentinel — most assertions only care about content."""
    return [t for t in tokens if t.type != TokenType.EOF]


# ---------------------------------------------------------------------------
# Integer tokenization
# ---------------------------------------------------------------------------


class TestIntegerTokenization:
    """Spec requirement: lexer MUST tokenize digit sequences as INTEGER tokens."""

    def test_single_digit_integer(self) -> None:
        """GIVEN '5' WHEN lexing THEN produce INTEGER(5)."""
        tokens = _content(Lexer("5").tokenize())
        assert tokens == [Token(TokenType.INTEGER, 5, line=1, column=1)]

    def test_multi_digit_integer(self) -> None:
        """GIVEN '123' WHEN lexing THEN produce INTEGER(123)."""
        tokens = _content(Lexer("123").tokenize())
        assert tokens == [Token(TokenType.INTEGER, 123, line=1, column=1)]

    def test_zero(self) -> None:
        """GIVEN '0' WHEN lexing THEN produce INTEGER(0)."""
        tokens = _content(Lexer("0").tokenize())
        assert tokens == [Token(TokenType.INTEGER, 0, line=1, column=1)]


# ---------------------------------------------------------------------------
# Identifier tokenization
# ---------------------------------------------------------------------------


class TestIdentifierTokenization:
    """Spec requirement: lexer MUST tokenize alphabetic sequences as IDENTIFIER tokens."""

    def test_single_char_identifier(self) -> None:
        """GIVEN 'x' WHEN lexing THEN produce IDENTIFIER('x')."""
        tokens = _content(Lexer("x").tokenize())
        assert tokens == [Token(TokenType.IDENTIFIER, "x", line=1, column=1)]

    def test_multi_char_identifier(self) -> None:
        """GIVEN 'count' WHEN lexing THEN produce IDENTIFIER('count')."""
        tokens = _content(Lexer("count").tokenize())
        assert tokens == [Token(TokenType.IDENTIFIER, "count", line=1, column=1)]

    def test_uppercase_identifier(self) -> None:
        """GIVEN 'XYZ' WHEN lexing THEN produce IDENTIFIER('XYZ')."""
        tokens = _content(Lexer("XYZ").tokenize())
        assert tokens == [Token(TokenType.IDENTIFIER, "XYZ", line=1, column=1)]


# ---------------------------------------------------------------------------
# Operator tokenization
# ---------------------------------------------------------------------------


class TestOperatorTokenization:
    """Spec requirement: lexer MUST tokenize = and + as operator tokens.
    Extended by milestone scope to also cover - * / ( )."""

    @pytest.mark.parametrize(
        "source,expected_type,expected_value",
        [
            ("=", TokenType.ASSIGN, "="),
            ("+", TokenType.PLUS, "+"),
            ("-", TokenType.MINUS, "-"),
            ("*", TokenType.STAR, "*"),
            ("/", TokenType.SLASH, "/"),
            ("(", TokenType.LPAREN, "("),
            (")", TokenType.RPAREN, ")"),
        ],
    )
    def test_single_operator(
        self, source: str, expected_type: TokenType, expected_value: str
    ) -> None:
        tokens = Lexer(source).tokenize()
        # One content token + trailing EOF
        assert len(tokens) == 2
        assert tokens[0].type == expected_type
        assert tokens[0].value == expected_value
        assert tokens[1].type == TokenType.EOF

    def test_assignment_operator(self) -> None:
        """GIVEN '=' WHEN lexing THEN produce ASSIGN token."""
        tokens = Lexer("=").tokenize()
        assert tokens[0].type == TokenType.ASSIGN

    def test_plus_operator(self) -> None:
        """GIVEN '+' WHEN lexing THEN produce PLUS token."""
        tokens = Lexer("+").tokenize()
        assert tokens[0].type == TokenType.PLUS


# ---------------------------------------------------------------------------
# Whitespace handling
# ---------------------------------------------------------------------------


class TestWhitespaceHandling:
    """Spec requirement: lexer SHOULD ignore whitespace between tokens."""

    def test_spaces_between_tokens(self) -> None:
        """GIVEN 'x = 5' WHEN lexing THEN produce IDENTIFIER, ASSIGN, INTEGER."""
        tokens = _content(Lexer("x = 5").tokenize())
        expected = [
            Token(TokenType.IDENTIFIER, "x", line=1, column=1),
            Token(TokenType.ASSIGN, "=", line=1, column=3),
            Token(TokenType.INTEGER, 5, line=1, column=5),
        ]
        assert tokens == expected

    def test_tabs_between_tokens(self) -> None:
        """Tabs are also whitespace and should be skipped."""
        tokens = _content(Lexer("x\t=\t5").tokenize())
        expected = [
            Token(TokenType.IDENTIFIER, "x", line=1, column=1),
            Token(TokenType.ASSIGN, "=", line=1, column=3),
            Token(TokenType.INTEGER, 5, line=1, column=5),
        ]
        assert tokens == expected

    def test_newlines_between_tokens(self) -> None:
        """Newlines are whitespace and increment the line counter."""
        tokens = _content(Lexer("x\n=\n5").tokenize())
        expected = [
            Token(TokenType.IDENTIFIER, "x", line=1, column=1),
            Token(TokenType.ASSIGN, "=", line=2, column=1),
            Token(TokenType.INTEGER, 5, line=3, column=1),
        ]
        assert tokens == expected


# ---------------------------------------------------------------------------
# EOF token
# ---------------------------------------------------------------------------


class TestEOFToken:
    """Every token stream MUST end with an EOF token."""

    def test_eof_on_empty_input(self) -> None:
        """GIVEN '' WHEN lexing THEN produce only EOF."""
        tokens = Lexer("").tokenize()
        assert len(tokens) == 1
        assert tokens[0].type == TokenType.EOF

    def test_eof_after_expression(self) -> None:
        """GIVEN '5' WHEN lexing THEN INTEGER followed by EOF."""
        # tokenize() includes EOF automatically
        tokens = Lexer("5").tokenize()
        # The user-facing list should include EOF at the end
        assert tokens[-1].type == TokenType.EOF


# ---------------------------------------------------------------------------
# Position tracking
# ---------------------------------------------------------------------------


class TestPositionTracking:
    """Tokens MUST carry line and column information for error reporting."""

    def test_positions_on_simple_expression(self) -> None:
        tokens = Lexer("x = 5").tokenize()
        # x at line 1, col 1
        assert tokens[0].line == 1
        assert tokens[0].column == 1
        # = at line 1, col 3
        assert tokens[1].line == 1
        assert tokens[1].column == 3
        # 5 at line 1, col 5
        assert tokens[2].line == 1
        assert tokens[2].column == 5

    def test_positions_across_lines(self) -> None:
        source = "x\ny"
        tokens = Lexer(source).tokenize()
        # x at line 1, col 1
        assert tokens[0].line == 1
        assert tokens[0].column == 1
        # y at line 2, col 1
        assert tokens[1].line == 2
        assert tokens[1].column == 1


# ---------------------------------------------------------------------------
# Error handling
# ---------------------------------------------------------------------------


class TestErrorHandling:
    """The lexer MUST raise clear errors for unexpected characters."""

    def test_unexpected_character_raises_error(self) -> None:
        """GIVEN '@' WHEN lexing THEN LexerError with position info."""
        with pytest.raises(LexerError) as exc_info:
            Lexer("@").tokenize()
        assert exc_info.value.char == "@"
        assert exc_info.value.line == 1
        assert exc_info.value.column == 1

    def test_unexpected_char_mid_expression(self) -> None:
        """GIVEN 'x + @' WHEN lexing THEN LexerError at column 5."""
        with pytest.raises(LexerError) as exc_info:
            Lexer("x + @").tokenize()
        assert exc_info.value.char == "@"
        assert exc_info.value.line == 1
        assert exc_info.value.column == 5

    def test_error_message_is_human_readable(self) -> None:
        """The error message should mention the character and position."""
        with pytest.raises(LexerError) as exc_info:
            Lexer("#").tokenize()
        msg = str(exc_info.value)
        assert "#" in msg
        assert "line 1" in msg
        assert "column 1" in msg


# ---------------------------------------------------------------------------
# Full expressions (integration-style)
# ---------------------------------------------------------------------------


class TestFullExpressions:
    """Tokenize complete arithmetic expressions with variables."""

    def test_assignment_with_arithmetic(self) -> None:
        """GIVEN 'x = 5 + 3 * y' WHEN lexing THEN correct token sequence."""
        tokens = Lexer("x = 5 + 3 * y").tokenize()
        # Filter out EOF for readability — check content tokens
        content = [t for t in tokens if t.type != TokenType.EOF]
        expected = [
            Token(TokenType.IDENTIFIER, "x", line=1, column=1),
            Token(TokenType.ASSIGN, "=", line=1, column=3),
            Token(TokenType.INTEGER, 5, line=1, column=5),
            Token(TokenType.PLUS, "+", line=1, column=7),
            Token(TokenType.INTEGER, 3, line=1, column=9),
            Token(TokenType.STAR, "*", line=1, column=11),
            Token(TokenType.IDENTIFIER, "y", line=1, column=13),
        ]
        assert content == expected

    def test_parenthesized_expression(self) -> None:
        """GIVEN '(x + y)' WHEN lexing THEN LPAREN, IDENTIFIER, PLUS, IDENTIFIER, RPAREN."""
        tokens = Lexer("(x + y)").tokenize()
        content = [t for t in tokens if t.type != TokenType.EOF]
        expected = [
            Token(TokenType.LPAREN, "(", line=1, column=1),
            Token(TokenType.IDENTIFIER, "x", line=1, column=2),
            Token(TokenType.PLUS, "+", line=1, column=4),
            Token(TokenType.IDENTIFIER, "y", line=1, column=6),
            Token(TokenType.RPAREN, ")", line=1, column=7),
        ]
        assert content == expected

    def test_division_expression(self) -> None:
        tokens = Lexer("10 / 2").tokenize()
        content = [t for t in tokens if t.type != TokenType.EOF]
        expected = [
            Token(TokenType.INTEGER, 10, line=1, column=1),
            Token(TokenType.SLASH, "/", line=1, column=4),
            Token(TokenType.INTEGER, 2, line=1, column=6),
        ]
        assert content == expected

    def test_subtraction_expression(self) -> None:
        tokens = Lexer("a - b").tokenize()
        content = [t for t in tokens if t.type != TokenType.EOF]
        expected = [
            Token(TokenType.IDENTIFIER, "a", line=1, column=1),
            Token(TokenType.MINUS, "-", line=1, column=3),
            Token(TokenType.IDENTIFIER, "b", line=1, column=5),
        ]
        assert content == expected
