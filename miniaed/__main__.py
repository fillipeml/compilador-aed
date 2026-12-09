"""Interface de linha de comando do MiniAED."""

import argparse
import sys
from pathlib import Path
from pprint import pprint

from .errors import LanguageError
from .interpreter import check, execute
from .lexer import tokenize
from .parser import parse
from .steps import clean_source, token_listing


def write_steps(path: Path, source: str) -> int:
    """Grava nome1.cmp (Passo 1) e nome2.cmp (Passo 2) ao lado do fonte."""
    step1 = path.with_name(f"{path.stem}1{path.suffix}")
    step2 = path.with_name(f"{path.stem}2{path.suffix}")
    cleaned = clean_source(source)
    listing, errors = token_listing(cleaned)
    try:
        step1.write_text(cleaned, encoding="utf-8")
        step2.write_text(listing, encoding="utf-8")
    except OSError as error:
        print(f"erro de gravação: {error}", file=sys.stderr)
        return 1
    print(f"Passo 1: {step1}")
    print(f"Passo 2: {step2}")
    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


def main() -> int:
    cli = argparse.ArgumentParser(description="Interpreta um programa MiniAED.")
    modes = cli.add_mutually_exclusive_group()
    modes.add_argument("--tokens", action="store_true", help="exibe a lista de tokens")
    modes.add_argument("--ast", action="store_true", help="exibe a árvore sintática")
    modes.add_argument(
        "--passos", action="store_true",
        help="grava os Passos 1 e 2 da AED (fonte limpo e lista de tokens)",
    )
    cli.add_argument("fonte", help="arquivo-fonte UTF-8 ou '-' para a entrada padrão")
    args = cli.parse_args()
    if args.passos and args.fonte == "-":
        cli.error("--passos requer um arquivo-fonte")

    try:
        if args.fonte == "-":
            data = sys.stdin.buffer.read()
        else:
            data = Path(args.fonte).read_bytes()
        source = data.decode("utf-8-sig")  # aceita UTF-8 com ou sem BOM
    except (OSError, UnicodeError) as error:
        print(f"erro de leitura: {error}", file=sys.stderr)
        return 1

    if args.passos:
        return write_steps(Path(args.fonte), source)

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
