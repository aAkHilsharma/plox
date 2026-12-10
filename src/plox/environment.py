from __future__ import annotations

from .token import Token
from .runtime_error import RunTimeError


class Environment:
    def __init__(self, enclosing: "Environment | None" = None):
        self.values = dict()
        self.enclosing = enclosing

    def get(self, name: Token) -> object:
        if name.lexeme in self.values:
            return self.values.get(name.lexeme)

        if self.enclosing is not None:
            return self.enclosing.get(name)

        raise RunTimeError(name, f"Undefined variable name '{name.lexeme}'.")

    def assign(self, name: Token, value: object) -> None:
        if name.lexeme in self.values:
            self.values[name.lexeme] = value
            return
        if self.enclosing is not None:
            self.enclosing.assign(name, value)
            return

        raise RunTimeError(name, f"Undefined variable name '{name.lexeme}'.")

    def define(self, name: str, value: object) -> None:
        self.values[name] = value
