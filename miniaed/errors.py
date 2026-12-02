"""Diagnósticos com posição no código-fonte."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .lexer import Token


class LanguageError(Exception):
    def __init__(self, stage: str, line: int, column: int, message: str):
        super().__init__(f"{line}:{column}: erro {stage}: {message}")

    @classmethod
    def at(cls, stage: str, token: Token, message: str) -> LanguageError:
        return cls(stage, token.line, token.column, message)
