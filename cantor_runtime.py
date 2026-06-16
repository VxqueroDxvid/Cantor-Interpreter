"""Runtime objects for the Cantor language interpreter."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Dict, Protocol


class CantorFunction(Protocol):
    """Protocol implemented by every executable Cantor function."""

    def eval(self, context: "EvaluationContext", x_value: int) -> int:
        """Evaluate the function on one natural number."""


@dataclass
class EvaluationContext:
    """Stores all available functions and global execution options."""

    functions: Dict[str, CantorFunction]

    def eval_function(self, name: str, x_value: int) -> int:
        function = self.functions[name]
        return function.eval(self, x_value)


def pi(x_value: int, y_value: int) -> int:
    """Cantor pairing function."""
    return ((x_value + y_value) * (x_value + y_value + 1)) // 2 + y_value


def unpi(z_value: int) -> tuple[int, int]:
    """Inverse of the Cantor pairing function."""
    w_value = (math.isqrt(8 * z_value + 1) - 1) // 2
    triangular = (w_value * (w_value + 1)) // 2
    y_value = z_value - triangular
    x_value = w_value - y_value
    return x_value, y_value


def encode_input(values: list[int]) -> int:
    """Encode stdin values as right-associated Cantor pairs."""
    if not values:
        return 0
    if len(values) == 1:
        return values[0]

    encoded = values[-1]
    for value in reversed(values[:-1]):
        encoded = pi(value, encoded)
    return encoded


@dataclass(frozen=True)
class BuiltinFunction:
    """Built-in function implemented directly in Python."""

    implementation: Callable[[int], int]

    def eval(self, context: EvaluationContext, x_value: int) -> int:
        return self.implementation(x_value)


@dataclass(frozen=True)
class PairFunction:
    """pair f g = lambda x: <f(x).g(x)>."""

    left_name: str
    right_name: str

    def eval(self, context: EvaluationContext, x_value: int) -> int:
        left = context.eval_function(self.left_name, x_value)
        right = context.eval_function(self.right_name, x_value)
        return pi(left, right)


@dataclass(frozen=True)
class CompFunction:
    """comp f g = lambda x: f(g(x))."""

    outer_name: str
    inner_name: str

    def eval(self, context: EvaluationContext, x_value: int) -> int:
        inner = context.eval_function(self.inner_name, x_value)
        return context.eval_function(self.outer_name, inner)


@dataclass(frozen=True)
class CompairFunction:
    """compair f g h = lambda x: f(<g(x).h(x)>)."""

    function_name: str
    left_name: str
    right_name: str

    def eval(self, context: EvaluationContext, x_value: int) -> int:
        left = context.eval_function(self.left_name, x_value)
        right = context.eval_function(self.right_name, x_value)
        paired = pi(left, right)
        return context.eval_function(self.function_name, paired)


@dataclass(frozen=True)
class MuFunction:
    """mu f = lambda x: smallest k such that f(<x.k>) is true."""

    predicate_name: str

    def eval(self, context: EvaluationContext, x_value: int) -> int:
        k_value = 0
        while True:
            candidate = pi(x_value, k_value)
            if context.eval_function(self.predicate_name, candidate) != 0:
                return k_value
            k_value += 1


@dataclass(frozen=True)
class PrimrecFunction:
    """Primitive recursion helper used by the extended mode.

    Operational convention used here:

    - Iterate i from 0 to x.
    - If f(i) is true, current = g(i).
    - Otherwise, current = h(<i.previous_sequence>).
    - previous_sequence is encoded as <s(i-1).<s(i-2)...s(0)>>.
    - The public result is s(x), not the whole internal sequence.

    This matches the factorial example from the statement, where the recursive
    step can access i with fst and s(i-1) with comp fst snd.
    """

    base_predicate_name: str
    base_case_name: str
    recursive_step_name: str

    def eval(self, context: EvaluationContext, x_value: int) -> int:
        sequence = 0
        current = 0

        for i_value in range(x_value + 1):
            if context.eval_function(self.base_predicate_name, i_value) != 0:
                current = context.eval_function(self.base_case_name, i_value)
            else:
                step_input = pi(i_value, sequence)
                current = context.eval_function(self.recursive_step_name, step_input)

            sequence = pi(current, sequence)

        return current


def _identity(x_value: int) -> int:
    return x_value


def _constant_one(_: int) -> int:
    return 1


def _add(pair_value: int) -> int:
    x_value, y_value = unpi(pair_value)
    return x_value + y_value


def _mul(pair_value: int) -> int:
    x_value, y_value = unpi(pair_value)
    return x_value * y_value


def _diff(pair_value: int) -> int:
    x_value, y_value = unpi(pair_value)
    return max(0, x_value - y_value)


def _fst(pair_value: int) -> int:
    x_value, _ = unpi(pair_value)
    return x_value


def _snd(pair_value: int) -> int:
    _, y_value = unpi(pair_value)
    return y_value


def build_builtin_functions() -> dict[str, CantorFunction]:
    """Return the predefined Cantor functions."""
    return {
        "id": BuiltinFunction(_identity),
        "k_1": BuiltinFunction(_constant_one),
        "add": BuiltinFunction(_add),
        "mul": BuiltinFunction(_mul),
        "diff": BuiltinFunction(_diff),
        "fst": BuiltinFunction(_fst),
        "snd": BuiltinFunction(_snd),
    }
