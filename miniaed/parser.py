"""Representação da AST e análise sintática por descida recursiva."""

from __future__ import annotations

from dataclasses import dataclass

from .errors import LanguageError
from .lexer import Token


@dataclass(frozen=True)
class Literal:
    token: Token


@dataclass(frozen=True)
class Variable:
    name: Token


@dataclass(frozen=True)
class Unary:
    operator: Token
    operand: Expression


@dataclass(frozen=True)
class Binary:
    left: Expression
    operator: Token
    right: Expression


Expression = Literal | Variable | Unary | Binary


@dataclass(frozen=True)
class Declaration:
    name: Token
    value: Expression


@dataclass(frozen=True)
class Assignment:
    name: Token
    value: Expression


@dataclass(frozen=True)
class Print:
    value: Expression


Statement = Declaration | Assignment | Print


class _Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.position = 0

    @property
    def current(self) -> Token:
        return self.tokens[self.position]

    def _advance(self) -> Token:
        token = self.current
        self.position += 1
        return token

    def _unexpected(self, expected: str) -> LanguageError:
        token = self.current
        found = "fim do arquivo" if token.kind == "EOF" else repr(token.lexeme)
        return LanguageError(
            "sintático", token.line, token.column,
            f"esperado {expected}, encontrado {found}",
        )

    def _expect(self, kind: str) -> Token:
        if self.current.kind != kind:
            expected = "um identificador" if kind == "IDENT" else repr(kind)
            raise self._unexpected(expected)
        return self._advance()

    def program(self) -> list[Statement]:
        statements: list[Statement] = []
        while self.current.kind != "EOF":
            statements.append(self._statement())
        return statements

    def _statement(self) -> Statement:
        statement: Statement
        kind = self.current.kind
        if kind == "var":
            self._advance()
            name = self._expect("IDENT")
            self._expect("=")
            statement = Declaration(name, self._expression())
        elif kind == "IDENT":
            name = self._advance()
            self._expect("=")
            statement = Assignment(name, self._expression())
        elif kind == "imprima":
            self._advance()
            statement = Print(self._expression())
        else:
            raise self._unexpected("um comando ('var', identificador ou 'imprima')")
        self._expect(";")
        return statement

    def _expression(self) -> Expression:
        expression = self._term()
        while self.current.kind in ("+", "-"):
            operator = self._advance()
            expression = Binary(expression, operator, self._term())
        return expression

    def _term(self) -> Expression:
        expression = self._unary()
        while self.current.kind in ("*", "/"):
            operator = self._advance()
            expression = Binary(expression, operator, self._unary())
        return expression

    def _unary(self) -> Expression:
        if self.current.kind == "-":
            return Unary(self._advance(), self._unary())
        return self._primary()

    def _primary(self) -> Expression:
        kind = self.current.kind
        if kind == "INT":
            return Literal(self._advance())
        if kind == "IDENT":
            return Variable(self._advance())
        if kind == "(":
            self._advance()
            expression = self._expression()
            self._expect(")")
            return expression
        raise self._unexpected("um inteiro, um identificador ou '('")


def parse(tokens: list[Token]) -> list[Statement]:
    """Consome os tokens até EOF e devolve os comandos na ordem do programa."""
    parser = _Parser(tokens)
    try:
        return parser.program()
    except RecursionError:
        token = parser.current
        raise LanguageError(
            "sintático", token.line, token.column,
            "expressão com aninhamento excessivo",
        ) from None
