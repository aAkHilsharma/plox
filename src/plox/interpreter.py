from .token import Token
from .token_type import TokenType
from .expr import (
    Binary,
    Unary,
    Literal,
    Grouping,
    Expr,
    ExprVisitor,
    Variable,
    Assign,
    Logical,
)
from .runtime_error import RunTimeError
from .stmt import Block, Expression, If, Print, Stmt, StmtVisitor, Var, While
from .environment import Environment

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .lox import Lox


class Interpreter(ExprVisitor[object], StmtVisitor[None]):
    def __init__(self, lox: "Lox"):
        self.lox = lox
        self.environment = Environment()

    def interpret(self, statements: list[Stmt]) -> None:
        try:
            for stmt in statements:
                self.execute(stmt)
        except RunTimeError as error:
            self.lox.runtimeerror(error)

    def execute_block(self, statements: list[Stmt], environment: Environment) -> None:
        previous = self.environment
        try:
            self.environment = environment
            for statement in statements:
                self.execute(statement)
        finally:
            self.environment = previous

    def visit_block_statement(self, stmt: Block) -> None:
        self.execute_block(stmt.statements, Environment(self.environment))
        return None

    def visit_literal_expression(self, expr: Literal) -> object:
        return expr.value

    def visit_logical_expression(self, expr: Logical) -> object:
        left = self.evaluate(expr.left)

        if expr.operator.type == TokenType.OR:
            if self.is_truthy(left):
                return left
        else:
            if not self.is_truthy(left):
                return left

        return self.evaluate(expr.right)

    def visit_grouping_expression(self, expr: Grouping) -> object:
        return self.evaluate(expr.expression)

    def visit_unary_expression(self, expr: Unary) -> object:
        right = self.evaluate(expr.right)

        match expr.operator.type:
            case TokenType.BANG:
                return not self.is_truthy(right)
            case TokenType.MINUS:
                right = self.check_number_operand(expr.operator, right)
                return -right

        return None

    def visit_binary_expression(self, expr: Binary) -> object:
        left = self.evaluate(expr.left)
        right = self.evaluate(expr.right)

        match expr.operator.type:
            case TokenType.MINUS:
                left, right = self.check_number_operands(expr.operator, left, right)
                return left - right
            case TokenType.PLUS:
                if isinstance(left, float) and isinstance(right, float):
                    return left + right
                if isinstance(left, str) and isinstance(right, str):
                    return left + right
                raise RunTimeError(
                    expr.operator, "Operands must be two numbers or two strings."
                )
            case TokenType.SLASH:
                left, right = self.check_number_operands(expr.operator, left, right)
                if right == 0:
                    raise RunTimeError(expr.operator, "Division by zero.")
                return left / right
            case TokenType.STAR:
                left, right = self.check_number_operands(expr.operator, left, right)
                return left * right
            case TokenType.GREATER:
                left, right = self.check_number_operands(expr.operator, left, right)
                return left > right
            case TokenType.GREATER_EQUAL:
                left, right = self.check_number_operands(expr.operator, left, right)
                return left >= right
            case TokenType.LESS:
                left, right = self.check_number_operands(expr.operator, left, right)
                return left < right
            case TokenType.LESS_EQUAL:
                left, right = self.check_number_operands(expr.operator, left, right)
                return left <= right
            case TokenType.BANG_EQUAL:
                return not self.is_equal(left, right)
            case TokenType.EQUAL_EQUAL:
                return self.is_equal(left, right)

        return None

    def is_equal(self, a: object, b: object) -> bool:
        if type(a) is not type(b):
            return False

        return a == b

    def stringify(self, object: object) -> str:
        if object is None:
            return "nil"
        if isinstance(object, bool):
            return "true" if object else "false"
        if isinstance(object, float):
            text = str(object)
            if text.endswith(".0"):
                text = text[:-2]
            return text
        return str(object)

    def check_number_operand(self, operator: Token, operand: object) -> float:
        if isinstance(operand, float):
            return operand
        raise RunTimeError(operator, "Operand must be a number.")

    def check_number_operands(
        self, operator: Token, left: object, right: object
    ) -> tuple[float, float]:
        if isinstance(left, float) and isinstance(right, float):
            return left, right
        raise RunTimeError(operator, "Operands must be numbers.")

    def is_truthy(self, object: object) -> bool:
        if object is None:
            return False
        if isinstance(object, bool):
            return object
        return True

    def evaluate(self, expr: Expr) -> object:
        return expr.accept(self)

    def execute(self, stmt: Stmt) -> None:
        stmt.accept(self)

    def visit_print_statement(self, stmt: Print) -> None:
        value = self.evaluate(stmt.expression)
        print(self.stringify(value))
        return None

    def visit_var_statement(self, stmt: Var) -> None:
        value = None
        if stmt.initializer is not None:
            value = self.evaluate(stmt.initializer)
        self.environment.define(stmt.name.lexeme, value)
        return None

    def visit_while_statement(self, stmt: While) -> None:
        while self.is_truthy(self.evaluate(stmt.condition)):
            self.execute(stmt.body)
        return None

    def visit_assign_expression(self, expr: Assign) -> object:
        value = self.evaluate(expr.value)
        self.environment.assign(expr.name, value)
        return value

    def visit_variable_expression(self, expr: Variable) -> object:
        return self.environment.get(expr.name)

    def visit_expression_statement(self, stmt: Expression) -> None:
        self.evaluate(stmt.expression)
        return None

    def visit_if_statement(self, stmt: If) -> None:
        if self.is_truthy(self.evaluate(stmt.condition)):
            self.execute(stmt.then_branch)
        elif stmt.else_branch is not None:
            self.execute(stmt.else_branch)
        return None
