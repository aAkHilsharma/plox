import sys
from .lox import Lox


def main() -> None:
    Lox().main(sys.argv[1:])
