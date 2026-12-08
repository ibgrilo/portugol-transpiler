import pytest

from src.lexer import Lexer
from src.parser import Parser
from src.tokens import TokenType
from src.ast_nodes import (
    Program,
    BinaryExpression,
    UnaryExpression,
    Assignment,
    If,
    While,
)


def parse(source):
    return Parser(Lexer(source).tokenize()).parse_program()


def expression(source):
    parser = Parser(Lexer(source).tokenize())
    result = parser.parse_expression()
    parser.expect(TokenType.EOF)
    return result


def test_empty_program():
    ast = parse('algoritmo "teste" inicio fimalgoritmo')

    assert isinstance(ast, Program)
    assert ast.name == "teste"
    assert ast.statements == []


def test_declarations():
    ast = parse('''
        algoritmo "teste"
        var
            a, b: inteiro
        inicio
        fimalgoritmo
    ''')

    assert ast.declarations[0].names == ["a", "b"]
    assert ast.declarations[0].var_type == "inteiro"


def test_assignment():
    ast = parse('''
        algoritmo "teste"
        inicio
            x <- 10
        fimalgoritmo
    ''')

    assert isinstance(ast.statements[0], Assignment)
    assert ast.statements[0].name == "x"
    assert ast.statements[0].expression.value == 10


def test_precedence():
    ast = expression("2 + 3 * 4")

    assert ast.operator == "+"
    assert isinstance(ast.right, BinaryExpression)
    assert ast.right.operator == "*"


def test_parentheses():
    ast = expression("(2 + 3) * 4")

    assert ast.operator == "*"
    assert ast.left.operator == "+"


def test_associativity():
    ast = expression("10 - 5 - 2")

    assert ast.operator == "-"
    assert ast.left.operator == "-"


def test_unary():
    ast = expression("-5")

    assert isinstance(ast, UnaryExpression)
    assert ast.operator == "-"
    assert ast.operand.value == 5


def test_logical_precedence():
    ast = expression("verdadeiro ou falso e verdadeiro")

    assert ast.operator == "ou"
    assert ast.right.operator == "e"


def test_nested_statements():
    ast = parse('''
        algoritmo "teste"
        inicio
            enquanto (x < 10) faca
                se (x > 5) entao
                    escreva(x)
                fimse
                x <- x + 1
            fimenquanto
        fimalgoritmo
    ''')

    loop = ast.statements[0]

    assert isinstance(loop, While)
    assert isinstance(loop.body[0], If)
    assert isinstance(loop.body[1], Assignment)


@pytest.mark.parametrize("source", [
    'algoritmo "teste" fimalgoritmo',
    'algoritmo "teste" var x inteiro inicio fimalgoritmo',
    'algoritmo "teste" inicio escreva(10 fimalgoritmo',
    'algoritmo "teste" inicio x <- 10 + fimalgoritmo',
    'algoritmo "teste" inicio se (x > 0) entao fimalgoritmo',
    'algoritmo "teste" inicio enquanto (x < 10) escreva(x) fimenquanto fimalgoritmo',
    'algoritmo "teste" inicio fimalgoritmo escreva(10)',
])
def test_invalid_program(source):
    with pytest.raises(SyntaxError):
        parse(source)