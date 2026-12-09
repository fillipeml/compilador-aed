"""Passos 1 e 2 da AED: fonte sem comentários e espaços, e lista de tokens."""

import re

from .errors import LanguageError
from .lexer import scan

_LINE_BREAK = re.compile(r"\r\n|[\r\n]")
_COMMENT = re.compile(r"//.*")
_BLANKS = re.compile(r"[ \t\f\v]+")


def clean_source(source: str) -> str:
    """Passo 1: remove comentários, linhas vazias e espaços repetidos."""
    lines = []
    for line in _LINE_BREAK.split(source):
        line = _BLANKS.sub(" ", _COMMENT.sub("", line)).strip(" ")
        if line:
            lines.append(line)
    return "".join(f"{line}\n" for line in lines)


def token_listing(source: str) -> tuple[str, list[LanguageError]]:
    """Passo 2: tokens no formato [classe,atributo], uma linha do fonte por linha.

    Palavras reservadas e símbolos não têm atributo. Identificadores apontam
    para a tabela de identificadores e constantes inteiras guardam o valor.
    """
    tokens, errors = scan(source)
    identifiers: dict[str, int] = {}
    by_line: dict[int, list[str]] = {}
    for token in tokens[:-1]:
        if token.kind == "IDENT":
            index = identifiers.setdefault(token.lexeme, len(identifiers) + 1)
            text = f"[id,{index}]"
        elif token.kind == "INT":
            text = f"[cte,{token.lexeme}]"
        else:
            text = f"[{token.lexeme},]"
        by_line.setdefault(token.line, []).append(text)

    # Linhas só com erros também ocupam uma linha (vazia) na saída. EOF na
    # coluna 1 indica que o fonte termina em quebra de linha ou está vazio.
    eof = tokens[-1]
    last_line = eof.line if eof.column > 1 else eof.line - 1
    output =[" ".join(by_line.get(line, [])) for line in range(1, last_line + 1)]
    if identifiers:
        output += ["", "Tabela de identificadores"]
        output += [f"{index} {name}" for name, index in identifiers.items()]
    return "".join(f"{line}\n" for line in output), errors
