"""Executa as fases em ordem e identifica a etapa que rejeitou a entrada."""

from .generator import PythonGenerator
from .lexer import Lexer
from .parser import Parser
from .semantic import SemanticAnalyzer, SemanticError


class CompilationError(Exception):
    pass


def transpile(source: str) -> str:
    try:
        tokens = Lexer(source).tokenize()
    except ValueError as error:
        raise CompilationError(f"Erro léxico: {error}") from error

    try:
        program = Parser(tokens).parse_program()
    except (SyntaxError, ValueError) as error:
        raise CompilationError(f"Erro sintático: {error}") from error

    try:
        symbols = SemanticAnalyzer().analyze(program)
    except SemanticError as error:
        raise CompilationError(f"Erro semântico: {error}") from error

    return PythonGenerator().generate(program, symbols)
