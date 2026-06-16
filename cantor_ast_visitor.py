"""Visitor that converts the parse tree into runtime function objects."""

from __future__ import annotations

from dataclasses import dataclass, field

from cantorVisitor import cantorVisitor

from cantor_runtime import (
    CantorFunction,
    CompFunction,
    CompairFunction,
    MuFunction,
    PairFunction,
    PrimrecFunction,
)


@dataclass
class ProgramData:
    """Relevant information extracted from one .cantor source file."""

    main_name: str | None = None
    extended: bool = False
    imports: list[str] = field(default_factory=list)
    functions: dict[str, CantorFunction] = field(default_factory=dict)
    uses_extended_operator: bool = False


class CantorAstVisitor(cantorVisitor):
    """Build a ProgramData instance from the parse tree."""

    def __init__(self) -> None:
        self.data = ProgramData()

    def visitProgram(self, ctx):
        for statement in ctx.statement():
            self.visit(statement)
        return self.data

    def visitMainDirective(self, ctx):
        self.data.main_name = ctx.identifier().getText()
        return None

    def visitExtendedDirective(self, ctx):
        self.data.extended = True
        return None

    def visitImportDirective(self, ctx):
        self.data.imports.append(ctx.identifier().getText())
        return None

    def visitFunctionDefinition(self, ctx):
        function_name = ctx.identifier().getText()
        self.data.functions[function_name] = self.visit(ctx.expression())
        return None

    def visitPairExpression(self, ctx):
        identifiers = ctx.identifier()
        return PairFunction(identifiers[0].getText(), identifiers[1].getText())

    def visitCompExpression(self, ctx):
        identifiers = ctx.identifier()
        return CompFunction(identifiers[0].getText(), identifiers[1].getText())

    def visitCompairExpression(self, ctx):
        self.data.uses_extended_operator = True
        identifiers = ctx.identifier()
        return CompairFunction(
            identifiers[0].getText(),
            identifiers[1].getText(),
            identifiers[2].getText(),
        )

    def visitMuExpression(self, ctx):
        return MuFunction(ctx.identifier().getText())

    def visitPrimrecExpression(self, ctx):
        self.data.uses_extended_operator = True
        identifiers = ctx.identifier()
        return PrimrecFunction(
            identifiers[0].getText(),
            identifiers[1].getText(),
            identifiers[2].getText(),
        )
