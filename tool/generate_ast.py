"""Python port of tool/GenerateAst.java from Crafting Interpreters.

Usage:
    python tool/generate_ast.py src/plox
"""

from __future__ import annotations

import sys
from pathlib import Path

# Java type in the book's spec -> Python type annotation
TYPE_MAP = {"Object": "Any"}

# Suffix used in visitor method names: visit_binary_expression, visit_print_statement
VISIT_SUFFIX = {"Expr": "expression", "Stmt": "statement"}


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: generate_ast <output directory>", file=sys.stderr)
        sys.exit(64)
    output_dir = Path(sys.argv[1])

    define_ast(
        output_dir,
        "Expr",
        [
            "Assign   : Token name, Expr value",
            "Binary   : Expr left, Token operator, Expr right",
            "Grouping : Expr expression",
            "Literal  : Object value",
            "Logical  : Expr left, Token operator, Expr right",
            "Unary    : Token operator, Expr right",
            "Variable : Token name",
        ],
    )

    define_ast(
        output_dir,
        "Stmt",
        [
            "Block      : list[Stmt] statements",
            "Expression : Expr expression",
            "If         : Expr condition, Stmt then_branch," +
                        " Stmt else_branch",
            "Print      : Expr expression",
            "Var        : Token name, Expr initializer",
            "While      : Expr condition, Stmt body",
        ],
    )


def parse_types(types: list[str]) -> list[tuple[str, list[tuple[str, str]]]]:
    """'Binary : Expr left, Token operator' -> ('Binary', [('Expr','left'), ('Token','operator')])"""
    result = []
    for t in types:
        class_name, field_list = (s.strip() for s in t.split(":", 1))
        fields = []
        for field in field_list.split(","):
            java_type, name = field.strip().split()
            fields.append((TYPE_MAP.get(java_type, java_type), name))
        result.append((class_name, fields))
    return result


def define_ast(output_dir: Path, base_name: str, types: list[str]) -> None:
    parsed = parse_types(types)
    used_types = {ftype for _, fields in parsed for ftype, _ in fields}

    lines: list[str] = []
    w = lines.append

    # --- imports ---
    w("from __future__ import annotations")
    w("")
    w("from abc import ABC, abstractmethod")
    w("from dataclasses import dataclass")
    w(
        "from typing import Any, Generic, TypeVar"
        if "Any" in used_types
        else "from typing import Generic, TypeVar"
    )
    w("")
    if "Token" in used_types:
        w("from .token import Token")
    # Other AST base classes referenced by this file (e.g. Stmt uses Expr)
    for other in sorted(used_types & VISIT_SUFFIX.keys() - {base_name}):
        w(f"from .{other.lower()} import {other}")
    w("")
    w('R = TypeVar("R")')
    w("")

    define_visitor(w, base_name, parsed)

    # --- base class ---
    w("")
    w("")
    w(f"class {base_name}(ABC):")
    w("    @abstractmethod")
    w(f"    def accept(self, visitor: {base_name}Visitor[R]) -> R: ...")

    # --- subclasses ---
    for class_name, fields in parsed:
        define_type(w, base_name, class_name, fields)

    path = output_dir / f"{base_name.lower()}.py"
    path.write_text("\n".join(lines) + "\n")
    print(f"wrote {path}")


def define_visitor(w, base_name: str, parsed) -> None:
    suffix = VISIT_SUFFIX.get(base_name, base_name.lower())
    w("")
    w(f"class {base_name}Visitor(ABC, Generic[R]):")
    for i, (class_name, _) in enumerate(parsed):
        if i:
            w("")
        w("    @abstractmethod")
        w(
            f"    def visit_{class_name.lower()}_{suffix}"
            f"(self, {base_name.lower()}: {class_name}) -> R: ..."
        )


def define_type(w, base_name: str, class_name: str, fields) -> None:
    suffix = VISIT_SUFFIX.get(base_name, base_name.lower())
    w("")
    w("")
    w("@dataclass(frozen=True)")
    w(f"class {class_name}({base_name}):")
    for ftype, name in fields:
        w(f"    {name}: {ftype}")
    w("")
    w(f"    def accept(self, visitor: {base_name}Visitor[R]) -> R:")
    w(f"        return visitor.visit_{class_name.lower()}_{suffix}(self)")


if __name__ == "__main__":
    main()
