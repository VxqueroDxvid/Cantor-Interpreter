"""Source loader and import resolver for the Cantor interpreter."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from antlr4 import CommonTokenStream, FileStream

from cantorLexer import cantorLexer
from cantorParser import cantorParser

from cantor_ast_visitor import CantorAstVisitor
from cantor_runtime import CantorFunction


@dataclass
class LoadedProgram:
    """Fully loaded source program, including imported functions."""

    main_name: str | None = None
    extended: bool = False
    functions: dict[str, CantorFunction] = field(default_factory=dict)
    uses_extended_operator: bool = False


class CantorLoader:
    """Parse .cantor files and recursively load imports."""

    def __init__(self) -> None:
        self._cache: dict[Path, LoadedProgram] = {}
        self._loading_stack: set[Path] = set()

    def load(self, source_path: str | Path, process_directives: bool = True) -> LoadedProgram:
        path = Path(source_path).resolve()

        if path in self._cache:
            cached = self._cache[path]
            if process_directives:
                return cached
            return LoadedProgram(functions=dict(cached.functions),
                                 uses_extended_operator=cached.uses_extended_operator)

        if path in self._loading_stack:
            raise RuntimeError(f"cyclic import detected at {path}")

        if not path.exists():
            raise FileNotFoundError(f"file not found: {path}")

        self._loading_stack.add(path)
        try:
            local_data = self._parse_file(path)

            loaded = LoadedProgram()

            for import_name in local_data.imports:
                imported_path = path.parent / f"{import_name}.cantor"
                imported = self.load(imported_path, process_directives=False)
                loaded.functions.update(imported.functions)
                loaded.uses_extended_operator = (
                    loaded.uses_extended_operator or imported.uses_extended_operator
                )

            loaded.functions.update(local_data.functions)
            loaded.uses_extended_operator = (
                loaded.uses_extended_operator or local_data.uses_extended_operator
            )

            if process_directives:
                loaded.main_name = local_data.main_name
                loaded.extended = local_data.extended or loaded.uses_extended_operator

            self._cache[path] = loaded
            return loaded
        finally:
            self._loading_stack.remove(path)

    @staticmethod
    def _parse_file(path: Path):
        input_stream = FileStream(str(path), encoding="utf-8")
        lexer = cantorLexer(input_stream)
        lexer.removeErrorListeners()
        stream = CommonTokenStream(lexer)
        parser = cantorParser(stream)
        parser.removeErrorListeners()
        tree = parser.program()
        if parser.getNumberOfSyntaxErrors() > 0:
            raise SyntaxError(f"{parser.getNumberOfSyntaxErrors()} errors de sintaxi.")
        visitor = CantorAstVisitor()
        return visitor.visit(tree)
