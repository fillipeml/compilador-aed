"""Análise léxica por casamento de padrões a partir da posição atual."""

import re
from dataclasses import dataclass

from .errors import LanguageError, LexicalErrors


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
    r"|(?P<BAD_IDENT>[0-9]+[A-Za-z_][A-Za-z0-9_]*)"
    r"|(?P<INT>[0-9]+)"
    r"|(?P<SYMBOL>[-=;+*/()])"
)


def scan(source: str) -> tuple[list[Token], list[LanguageError]]:
    """Lê o fonte inteiro e devolve os tokens válidos e todos os erros léxicos."""
    tokens: list[Token] = []
    errors: list[LanguageError] = []
    line, column = 1, 1
    offset = 0

    while offset < len(source):
        match = _TOKEN_PATTERN.match(source, offset)
        if match is None:
            errors.append(LanguageError(
                "léxico", line, column, f"caractere inválido {source[offset]!r}"
            ))
            offset += 1
            column += 1
            continue

        kind = match.lastgroup
        lexeme = match.group()
        offset = match.end()

        if kind == "NEWLINE":
            line, column = line + 1, 1
            continue
        if kind == "BAD_IDENT":
            errors.append(LanguageError(
                "léxico", line, column,
                f"identificador inválido {lexeme!r}: não pode começar com dígito",
            ))
        elif kind in ("IDENT", "INT", "SYMBOL"):
            if kind == "SYMBOL" or lexeme in _KEYWORDS:
                kind = lexeme
            tokens.append(Token(kind, lexeme, line, column))
        column += len(lexeme)

    tokens.append(Token("EOF", "", line, column))
    return tokens, errors


def tokenize(source: str) -> list[Token]:
    """Devolve os tokens ou levanta LexicalErrors com todos os erros encontrados."""
    tokens, errors = scan(source)
    if errors:
        raise LexicalErrors(errors)
    return tokens
