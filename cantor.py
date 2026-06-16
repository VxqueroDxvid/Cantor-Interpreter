#!/usr/bin/env python3
"""Main entry point for the Cantor language interpreter."""

from __future__ import annotations

import sys
from pathlib import Path

from cantor_loader import CantorLoader
from cantor_runtime import EvaluationContext, build_builtin_functions, encode_input


def _read_stdin_values() -> list[int]:
    raw_input = sys.stdin.read().strip()
    if not raw_input:
        return []

    try:
        values = [int(piece) for piece in raw_input.split()]
    except ValueError as exc:
        raise ValueError("stdin must contain natural numbers separated by spaces") from exc

    if any(value < 0 for value in values):
        raise ValueError("stdin values must be natural numbers")

    return values


def run(source_file: str) -> int:
    loaded_program = CantorLoader().load(Path(source_file), process_directives=True)

    if loaded_program.main_name is None:
        raise RuntimeError("missing main directive")

    functions = build_builtin_functions()
    functions.update(loaded_program.functions)

    context = EvaluationContext(functions=functions)

    input_value = encode_input(_read_stdin_values())
    result = context.eval_function(loaded_program.main_name, input_value)
    print(result)
    return 0


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: python3 cantor.py file.cantor", file=sys.stderr)
        return 1

    try:
        return run(sys.argv[1])
    except Exception as exc:  # The statement requires the interpreter not to crash.
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
