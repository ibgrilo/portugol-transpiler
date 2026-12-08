import pytest

from src.lexer import Lexer
from src.tokens import TokenType


def test_identifier():
    tokens = Lexer("idade_1").tokenize()

    assert tokens[0].type == TokenType.IDENTIFIER
    assert tokens[0].lexeme == "idade_1"


def test_keyword():
    tokens = Lexer("algoritmo").tokenize()

    assert tokens[0].type == TokenType.ALGORITHM


def test_numbers():
    tokens = Lexer("123 3.14").tokenize()

    assert tokens[0].type == TokenType.INTEGER
    assert tokens[1].type == TokenType.REAL


def test_string():
    tokens = Lexer('"Olá mundo"').tokenize()

    assert tokens[0].type == TokenType.STRING


def test_assignment():
    tokens = Lexer("x <- 10").tokenize()

    assert tokens[1].type == TokenType.ASSIGN


def test_comment():
    tokens = Lexer("// comentario\ninicio").tokenize()

    assert tokens[0].type == TokenType.BEGIN
    assert tokens[0].line == 2


def test_eof():
    tokens = Lexer("").tokenize()

    assert tokens[0].type == TokenType.EOF


@pytest.mark.parametrize("source", [
    "123abc",
    "10.",
    '"texto sem fechamento',
    "idade @ 20",
    "idade ! 20",
])
def test_invalid_tokens(source):
    with pytest.raises(ValueError):
        Lexer(source).tokenize()