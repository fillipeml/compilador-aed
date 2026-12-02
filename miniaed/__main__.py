"""Interface de linha de comando do MiniAED."""

import argparse
import sys
from pathlib import Path
from pprint import pprint

from .errors import LanguageError
from .interpreter import check, execute
from .lexer import tokenize
from .parser import parse


def main() -> int:
    cli = argparse.ArgumentParser(description="Interpreta um programa MiniAED.")
    modes = cli.add_mutually_exclusive_group()
    modes.add_argument("--tokens", action="store_true", help="exibe a lista de tokens")
    modes.add_argument("--ast", action="store_true", help="exibe a árvore sintática")
    cli.add_argument("fonte", help="arquivo-fonte UTF-8 ou '-' para a entrada padrão")
    args = cli.parse_args()

    try:
        if args.fonte == "-":
            data = sys.stdin.buffer.read()
        else:
            data = Path(args.fonte).read_bytes()
        source = data.decode("utf-8")
    except (OSError, UnicodeError) as error:
        print(f"erro de leitura: {error}", file=sys.stderr)
        return 1

    try:
        tokens = tokenize(source)
        if args.tokens:
            for token in tokens:
                print(f"{token.line}:{token.column}\t{token.kind}\t{token.lexeme!r}")
            return 0

        program = parse(tokens)
        if args.ast:
            try:
                pprint(program)
            except RecursionError:
                print("erro ao exibir a AST: árvore muito profunda", file=sys.stderr)
                return 1
            return 0

        check(program)
        execute(program, sys.stdout)
    except LanguageError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
