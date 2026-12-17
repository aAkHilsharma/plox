from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from unittest import TestCase

from plox.ast_printer import AstPrinter
from plox.expr import Literal
from plox.lox import Lox
from plox.parser import Parser
from plox.scanner import Scanner
from plox.stmt import Block, While


class ControlFlowTests(TestCase):
    def assert_output(self, source: str, expected: str) -> None:
        stdout, stderr = StringIO(), StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            Lox().run(source)
        self.assertEqual(stderr.getvalue(), "")
        self.assertEqual(stdout.getvalue(), expected)

    def test_while_rechecks_condition(self):
        self.assert_output("""
            while (false) print missing;
            var i = 0;
            while (i < 2) {
                if (i >= 2) print missing;
                print i;
                i = i + 1;
            }
        """, "0\n1\n")

    def test_for_increment_and_scope(self):
        self.assert_output("""
            var i = 9;
            for (var i = 0; i < 3; i = i + 1) {
                if (i >= 3) print missing;
                print i;
            }
            print i;
        """, "0\n1\n2\n9\n")

    def test_for_expression_initializer_and_omitted_clauses(self):
        self.assert_output("""
            var i;
            for (i = 0; i < 2;) i = i + 1;
            for (; i < 4; i = i + 1) print i;
        """, "2\n3\n")

    def test_missing_condition_defaults_to_true(self):
        lox = Lox()
        tokens = Scanner("for (;;) print 1;", lox).scanTokens()
        loop, = Parser(tokens, lox).parse()
        assert isinstance(loop, While)
        self.assertEqual(loop.condition, Literal(True))

    def test_logical_precedence_and_short_circuit(self):
        self.assert_output("""
            print "yes" or missing and false;
            print false and missing;
            if (nil or true) print 1; else print 2;
        """, "yes\nfalse\n1\n")

    def test_recovery_skips_invalid_declarations(self):
        lox = Lox()
        tokens = Scanner("var = 1; { var = 2; print 3; }", lox).scanTokens()
        with redirect_stderr(StringIO()):
            block, = Parser(tokens, lox).parse()
        self.assertTrue(lox.had_error)
        assert isinstance(block, Block)
        self.assertEqual(len(block.statements), 1)
        self.assertIsNotNone(block.statements[0])

    def test_print_logical_assignment(self):
        lox = Lox()
        tokens = Scanner("a = b or c", lox).scanTokens()
        expr = Parser(tokens, lox).expression()
        self.assertEqual(AstPrinter().print(expr), "(= a (or b c))")
