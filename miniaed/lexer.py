"""Análise léxica por casamento de padrões a partir da posição atual."""

import re
from dataclasses import dataclass

from .errors import LanguageError


@dataclass(frozen=True)
class Token:
    kind: str
    lexeme: str
    line: int
    column: int


_KEYWORDS = {"var", "imprima"}
_TOKEN_PATTERN = re.compile(
    r"(?P<NEWLINE>\r\n|[\r\n])"
    r"|(?P<SPACE>[ \t\f\v]+)"
    r"|(?P<COMMENT>//[^\r\n]*)"
    r"|(?P<IDENT>[A-Za-z_][A-Za-z0-9_]*)"
    r"|(?P<INT>[0-9]+)"
    r"|(?P<SYMBOL>[-=;+*/()])"
)


def tokenize(source: str) -> list[Token]:
    tokens: list[Token] = []
    line, column = 1, 1
    offset = 0

    while offset < len(source):
        match = _TOKEN_PATTERN.match(source, offset)
        if match is None:
            raise LanguageError(
                "léxico", line, column, f"caractere inesperado {source[offset]!r}"
            )

        kind = match.lastgroup
        lexeme = match.group()
        offset = match.end()

        if kind == "NEWLINE":
            line, column = line + 1, 1
            continue
        if kind in ("IDENT", "INT", "SYMBOL"):
            if kind == "SYMBOL" or lexeme in _KEYWORDS:
                kind = lexeme
            tokens.append(Token(kind, lexeme, line, column))
        column += len(lexeme)

    tokens.append(Token("EOF", "", line, column))
    return tokens
