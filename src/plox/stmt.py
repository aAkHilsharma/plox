from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Generic, TypeVar

from .token import Token
from .expr import Expr

R = TypeVar("R")


class StmtVisitor(ABC, Generic[R]):
    @abstractmethod
    def visit_block_statement(self, stmt: Block) -> R: ...

    @abstractmethod
    def visit_expression_statement(self, stmt: Expression) -> R: ...

    @abstractmethod
    def visit_if_statement(self, stmt: If) -> R: ...

    @abstractmethod
    def visit_print_statement(self, stmt: Print) -> R: ...

    @abstractmethod
    def visit_var_statement(self, stmt: Var) -> R: ...

    @abstractmethod
    def visit_while_statement(self, stmt: While) -> R: ...


class Stmt(ABC):
    @abstractmethod
    def accept(self, visitor: StmtVisitor[R]) -> R: ...


@dataclass(frozen=True)
class Block(Stmt):
    statements: list[Stmt]

    def accept(self, visitor: StmtVisitor[R]) -> R:
        return visitor.visit_block_statement(self)


@dataclass(frozen=True)
class Expression(Stmt):
    expression: Expr

    def accept(self, visitor: StmtVisitor[R]) -> R:
        return visitor.visit_expression_statement(self)


@dataclass(frozen=True)
class If(Stmt):
    condition: Expr
    then_branch: Stmt
    else_branch: Stmt | None

    def accept(self, visitor: StmtVisitor[R]) -> R:
        return visitor.visit_if_statement(self)


@dataclass(frozen=True)
class Print(Stmt):
    expression: Expr

    def accept(self, visitor: StmtVisitor[R]) -> R:
        return visitor.visit_print_statement(self)


@dataclass(frozen=True)
class Var(Stmt):
    name: Token
    initializer: Expr | None

    def accept(self, visitor: StmtVisitor[R]) -> R:
        return visitor.visit_var_statement(self)


@dataclass(frozen=True)
class While(Stmt):
    condition: Expr
    body: Stmt

    def accept(self, visitor: StmtVisitor[R]) -> R:
        return visitor.visit_while_statement(self)
