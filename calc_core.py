#!/usr/bin/env python3
"""Núcleo matemático seguro da calculadora."""

from __future__ import annotations

import ast
import math
import operator
from typing import Any


SAFE_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

SAFE_FUNCS = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "sinh": math.sinh,
    "cosh": math.cosh,
    "tanh": math.tanh,
    "sqrt": math.sqrt,
    "cbrt": lambda x: math.copysign(abs(x) ** (1 / 3), x),
    "log": math.log10,
    "ln": math.log,
    "log2": math.log2,
    "exp": math.exp,
    "abs": abs,
    "factorial": math.factorial,
    "degrees": math.degrees,
    "radians": math.radians,
    "ceil": math.ceil,
    "floor": math.floor,
    "round": round,
}

SAFE_CONSTS = {
    "pi": math.pi,
    "e": math.e,
    "tau": math.tau,
}


class SafeEvaluator(ast.NodeVisitor):
    """Avalia expressões matemáticas sem eval livre."""

    def visit(self, node: ast.AST) -> Any:
        method = getattr(self, f"visit_{type(node).__name__}", None)
        if method is None:
            raise ValueError(f"Expressão inválida: {type(node).__name__}")
        return method(node)

    def visit_Expression(self, node: ast.Expression) -> Any:
        return self.visit(node.body)

    def visit_Constant(self, node: ast.Constant) -> Any:
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Constante inválida")

    def visit_Name(self, node: ast.Name) -> Any:
        if node.id in SAFE_CONSTS:
            return SAFE_CONSTS[node.id]
        raise ValueError(f"Nome desconhecido: {node.id}")

    def visit_BinOp(self, node: ast.BinOp) -> Any:
        op_type = type(node.op)
        if op_type not in SAFE_OPS:
            raise ValueError("Operador não permitido")
        left = self.visit(node.left)
        right = self.visit(node.right)
        if op_type is ast.Pow and abs(right) > 1000:
            raise ValueError("Expoente muito grande")
        return SAFE_OPS[op_type](left, right)

    def visit_UnaryOp(self, node: ast.UnaryOp) -> Any:
        op_type = type(node.op)
        if op_type not in SAFE_OPS:
            raise ValueError("Operador unário não permitido")
        return SAFE_OPS[op_type](self.visit(node.operand))

    def visit_Call(self, node: ast.Call) -> Any:
        if not isinstance(node.func, ast.Name):
            raise ValueError("Chamada inválida")
        name = node.func.id
        if name not in SAFE_FUNCS:
            raise ValueError(f"Função desconhecida: {name}")
        if node.keywords:
            raise ValueError("Argumentos nomeados não permitidos")
        args = [self.visit(arg) for arg in node.args]
        if name == "factorial":
            if len(args) != 1 or not float(args[0]).is_integer() or args[0] < 0:
                raise ValueError("factorial exige inteiro >= 0")
            if args[0] > 170:
                raise ValueError("factorial muito grande")
            return SAFE_FUNCS[name](int(args[0]))
        return SAFE_FUNCS[name](*args)


def wrap_trig_deg(expr: str, fn: str) -> str:
    target = f"{fn}("
    out: list[str] = []
    i = 0
    while i < len(expr):
        if expr.startswith(target, i):
            out.append(f"{fn}(radians(")
            i += len(target)
            depth = 1
            start = i
            while i < len(expr) and depth:
                if expr[i] == "(":
                    depth += 1
                elif expr[i] == ")":
                    depth -= 1
                i += 1
            out.append(expr[start : i - 1])
            out.append("))")
        else:
            out.append(expr[i])
            i += 1
    return "".join(out)


def wrap_inverse_trig_deg(expr: str, fn: str) -> str:
    target = f"{fn}("
    out: list[str] = []
    i = 0
    while i < len(expr):
        if expr.startswith(target, i):
            out.append(f"degrees({fn}(")
            i += len(target)
            depth = 1
            start = i
            while i < len(expr) and depth:
                if expr[i] == "(":
                    depth += 1
                elif expr[i] == ")":
                    depth -= 1
                i += 1
            out.append(expr[start : i - 1])
            out.append("))")
        else:
            out.append(expr[i])
            i += 1
    return "".join(out)


def prepare_expression(expr: str, angle_mode: str = "DEG") -> str:
    expr = (
        expr.replace("×", "*")
        .replace("÷", "/")
        .replace("−", "-")
        .replace("^", "**")
        .strip()
    )
    if angle_mode.upper() == "DEG":
        for fn in ("sin", "cos", "tan"):
            expr = wrap_trig_deg(expr, fn)
        for fn in ("asin", "acos", "atan"):
            expr = wrap_inverse_trig_deg(expr, fn)
    return expr


def safe_eval(expression: str, angle_mode: str = "DEG") -> float:
    prepared = prepare_expression(expression, angle_mode=angle_mode)
    tree = ast.parse(prepared, mode="eval")
    result = SafeEvaluator().visit(tree)
    if isinstance(result, complex):
        raise ValueError("Resultado complexo não suportado")
    value = float(result)
    if math.isnan(value) or math.isinf(value):
        raise ValueError("Resultado indefinido")
    return value


def format_number(value: float) -> str:
    if abs(value) < 1e-12:
        return "0"
    if value.is_integer() and abs(value) < 1e15:
        return str(int(value))
    return f"{value:.12g}"
