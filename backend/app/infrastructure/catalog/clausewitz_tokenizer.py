from dataclasses import dataclass
from enum import StrEnum
from app.domain.errors import ClausewitzParseError

UTF8_BOM_CHARACTER = "\ufeff"
OPERATOR_CHARACTERS = {"=", "{", "}"}
COMPARISON_PREFIXES = {">", "<", "!"}


class ClausewitzTokenKind(StrEnum):
    OPEN_BRACE = "open_brace"
    CLOSE_BRACE = "close_brace"
    OPERATOR = "operator"
    LITERAL = "literal"


@dataclass(frozen=True)
class ClausewitzToken:
    kind: ClausewitzTokenKind
    lexeme: str
    line_number: int


def tokenize_clausewitz_script(raw_text: str) -> tuple[ClausewitzToken, ...]:
    cleaned_text = raw_text.lstrip(UTF8_BOM_CHARACTER)
    cursor = _TokenCursor(source=cleaned_text)
    tokens: list[ClausewitzToken] = []
    while cursor.has_remaining():
        token = _read_next_token(cursor)
        if token is not None:
            tokens.append(token)
    return tuple(tokens)


class _TokenCursor:
    def __init__(self, source: str) -> None:
        self.source = source
        self.position = 0
        self.line_number = 1

    def has_remaining(self) -> bool:
        return self.position < len(self.source)

    def peek(self) -> str:
        return self.source[self.position]

    def advance(self) -> str:
        character = self.source[self.position]
        self.position += 1
        if character == "\n":
            self.line_number += 1
        return character


def _read_next_token(cursor: _TokenCursor) -> ClausewitzToken | None:
    character = cursor.peek()
    if character.isspace():
        cursor.advance()
        return None
    if character == "#":
        _skip_comment_line(cursor)
        return None
    if character in OPERATOR_CHARACTERS:
        return _consume_single_delimiter(cursor)
    if character in COMPARISON_PREFIXES:
        return _consume_comparison_operator(cursor)
    if character == '"':
        return _consume_quoted_literal(cursor)
    return _consume_bare_literal(cursor)


def _skip_comment_line(cursor: _TokenCursor) -> None:
    while cursor.has_remaining() and cursor.peek() != "\n":
        cursor.advance()


def _consume_single_delimiter(cursor: _TokenCursor) -> ClausewitzToken:
    line = cursor.line_number
    character = cursor.advance()
    kind_map = {
        "{": ClausewitzTokenKind.OPEN_BRACE,
        "}": ClausewitzTokenKind.CLOSE_BRACE,
        "=": ClausewitzTokenKind.OPERATOR,
    }
    return ClausewitzToken(kind=kind_map[character], lexeme=character, line_number=line)


def _consume_comparison_operator(cursor: _TokenCursor) -> ClausewitzToken:
    line = cursor.line_number
    prefix = cursor.advance()
    if cursor.has_remaining() and cursor.peek() == "=":
        return ClausewitzToken(
            kind=ClausewitzTokenKind.OPERATOR,
            lexeme=prefix + cursor.advance(),
            line_number=line,
        )
    return ClausewitzToken(kind=ClausewitzTokenKind.OPERATOR, lexeme=prefix, line_number=line)


def _consume_quoted_literal(cursor: _TokenCursor) -> ClausewitzToken:
    start_line = cursor.line_number
    cursor.advance()
    characters: list[str] = []
    while cursor.has_remaining():
        current = cursor.advance()
        if current == "\\" and cursor.has_remaining():
            characters.append(cursor.advance())
            continue
        if current == '"':
            return ClausewitzToken(
                kind=ClausewitzTokenKind.LITERAL,
                lexeme="".join(characters),
                line_number=start_line,
            )
        characters.append(current)
    raise ClausewitzParseError(f"Unclosed quoted string starting at line {start_line}.")


def _consume_bare_literal(cursor: _TokenCursor) -> ClausewitzToken:
    start_line = cursor.line_number
    stop_chars = OPERATOR_CHARACTERS | COMPARISON_PREFIXES | {'"', "#"}
    characters: list[str] = []
    while cursor.has_remaining():
        peeked = cursor.peek()
        if peeked.isspace() or peeked in stop_chars:
            break
        characters.append(cursor.advance())
    return ClausewitzToken(
        kind=ClausewitzTokenKind.LITERAL,
        lexeme="".join(characters),
        line_number=start_line,
    )
