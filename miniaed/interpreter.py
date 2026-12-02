"""Verificação semântica e execução da árvore sintática."""

import operator
from collections.abc import Iterator
from typing import TextIO

from .errors import LanguageError
from .lexer import Token
from .parser import (
    Assignment,
    Binary,
    Declaration,
    Expression,
    Literal,
    Print,
    Statement,
    Unary,
    Variable,
)


def _postorder(root: Expression) -> Iterator[Expression]:
    """Visita os operandos da esquerda para a direita, antes do operador."""
    pending = [root]
    order: list[Expression] = []
    while pending:
        node = pending.pop()
        order.append(node)
        match node:
            case Binary(left, _, right):
                pending.extend((left, right))
            case Unary(_, operand):
                pending.append(operand)
    return reversed(order)


def _require_declared(name: Token, declared: set[str]) -> None:
    if name.lexeme not in declared:
        raise LanguageError.at(
            "semântico", name, f"variável {name.lexeme!r} não declarada"
        )


def check(program: list[Statement]) -> None:
    declared: set[str] = set()
    for statement in program:
        if isinstance(statement, Declaration) and statement.name.lexeme in declared:
            name = statement.name
            raise LanguageError.at(
                "semântico", name, f"variável {name.lexeme!r} já declarada"
            )
        if isinstance(statement, Assignment):
            _require_declared(statement.name, declared)
        for node in _postorder(statement.value):
            if isinstance(node, Variable):
                _require_declared(node.name, declared)
        if isinstance(statement, Declaration):
            declared.add(statement.name.lexeme)


_OPERATIONS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.floordiv,
}


def _evaluate(expression: Expression, variables: dict[str, int]) -> int:
    values: list[int] = []
    for node in _postorder(expression):
        match node:
            case Literal(token):
                try:
                    values.append(int(token.lexeme))
                except ValueError:
                    raise LanguageError.at(
                        "de execução", token, "literal inteiro excede o limite de dígitos"
                    ) from None
            case Variable(name):
                values.append(variables[name.lexeme])
            case Unary():
                values.append(-values.pop())
            case Binary(_, op, _):
                right, left = values.pop(), values.pop()
                if op.kind == "/" and right == 0:
                    raise LanguageError.at("de execução", op, "divisão por zero")
                values.append(_OPERATIONS[op.kind](left, right))
    return values.pop()


def _expression_token(expression: Expression) -> Token:
    match expression:
        case Literal(token) | Variable(token) | Unary(token, _) | Binary(_, token, _):
            return token


def execute(program: list[Statement], output: TextIO) -> None:
    """Executa um programa que já passou pela verificação semântica."""
    variables: dict[str, int] = {}
    for statement in program:
        value = _evaluate(statement.value, variables)
        if isinstance(statement, Print):
            try:
                text = str(value)
            except ValueError:
                raise LanguageError.at(
                    "de execução", _expression_token(statement.value),
                    "resultado inteiro excede o limite de dígitos para impressão",
                ) from None
            print(text, file=output)
        else:
            variables[statement.name.lexeme] = value
