from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Generic, TypeVar

from .expr import Expr

R = TypeVar("R")


class StmtVisitor(ABC, Generic[R]):
    @abstractmethod
    def visit_expression_statement(self, stmt: Expression) -> R: ...

    @abstractmethod
    def visit_print_statement(self, stmt: Print) -> R: ...


class Stmt(ABC):
    @abstractmethod
    def accept(self, visitor: StmtVisitor[R]) -> R: ...


@dataclass(frozen=True)
class Expression(Stmt):
    expression: Expr

    def accept(self, visitor: StmtVisitor[R]) -> R:
        return visitor.visit_expression_statement(self)


@dataclass(frozen=True)
class Print(Stmt):
    expression: Expr

    def accept(self, visitor: StmtVisitor[R]) -> R:
        return visitor.visit_print_statement(self)
