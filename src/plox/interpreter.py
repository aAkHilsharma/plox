from .token import Token
from .token_type import TokenType
from .expr import Binary, Unary, Literal, Grouping, Expr, ExprVisitor, Variable, Assign
from .runtime_error import RunTimeError
from .stmt import Stmt, StmtVisitor
from .environment import Environment

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .lox import Lox


class Interpreter(ExprVisitor[object], StmtVisitor[object]):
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

    def visit_block_statement(self, stmt: Stmt) -> None:
        self.execute_block(stmt.statements, Environment(self.environment))
        return None

    def visit_literal_expression(self, expr: Literal) -> object:
        return expr.value

    def visit_grouping_expression(self, expr: Grouping) -> object:
        return self.evaluate(expr.expression)

    def visit_unary_expression(self, expr: Unary) -> object:
        right = self.evaluate(expr.right)

        match expr.operator.type:
            case TokenType.BANG:
                return not self.is_truthy(right)
            case TokenType.MINUS:
                self.check_number_operand(expr.operator, right)
                return -right

        return None

    def visit_binary_expression(self, expr: Binary) -> object:
        left = self.evaluate(expr.left)
        right = self.evaluate(expr.right)

        match expr.operator.type:
            case TokenType.MINUS:
                self.check_number_operands(expr.operator, left, right)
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
                self.check_number_operands(expr.operator, left, right)
                if right == 0:
                    raise RunTimeError(expr.operator, "Division by zero.")
                return left / right
            case TokenType.STAR:
                self.check_number_operands(expr.operator, left, right)
                return left * right
            case TokenType.GREATER:
                self.check_number_operands(expr.operator, left, right)
                return left > right
            case TokenType.GREATER_EQUAL:
                self.check_number_operands(expr.operator, left, right)
                return left >= right
            case TokenType.LESS:
                self.check_number_operands(expr.operator, left, right)
                return left < right
            case TokenType.LESS_EQUAL:
                self.check_number_operands(expr.operator, left, right)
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

    def check_number_operand(self, operator: Token, operand: object):
        if isinstance(operand, float):
            return
        raise RunTimeError(operator, "Operand must be a number.")

    def check_number_operands(self, operator: Token, left: object, right: object):
        if isinstance(left, float) and isinstance(right, float):
            return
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

    def visit_print_statement(self, stmt: Stmt) -> None:
        value = self.evaluate(stmt.expression)
        print(self.stringify(value))
        return None

    def visit_var_statement(self, stmt: Stmt) -> None:
        value = None
        if stmt.initializer is not None:
            value = self.evaluate(stmt.initializer)
        self.environment.define(stmt.name.lexeme, value)
        return None

    def visit_assign_expression(self, expr: Assign) -> object:
        value = self.evaluate(expr.value)
        self.environment.assign(expr.name, value)
        return value

    def visit_variable_expression(self, expr: Variable) -> object:
        return self.environment.get(expr.name)

    def visit_expression_statement(self, stmt: Stmt) -> None:
        self.evaluate(stmt.expression)
        return None
