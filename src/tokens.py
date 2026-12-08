from enum import Enum, auto
from dataclasses import dataclass


class TokenType(Enum):
    # Estrutura do programa
    ALGORITHM = auto()
    VAR = auto()
    BEGIN = auto()
    END_ALGORITHM = auto()

    # Tipos
    TYPE_INTEGER = auto()
    TYPE_REAL = auto()
    TYPE_STRING = auto()
    TYPE_BOOLEAN = auto()

    # Condicionais e repetição
    IF = auto()
    THEN = auto()
    ELSE = auto()
    END_IF = auto()
    WHILE = auto()
    DO = auto()
    END_WHILE = auto()

    READ = auto()
    WRITE = auto()

    IDENTIFIER = auto()
    INTEGER = auto()
    REAL = auto()
    STRING = auto()
    BOOLEAN = auto()

    # Operadores
    PLUS = auto()
    MINUS = auto()
    MULTIPLY = auto()
    DIVIDE = auto()

    GREATER = auto()
    LESS = auto()
    GREATER_EQUAL = auto()
    LESS_EQUAL = auto()
    EQUAL = auto()
    NOT_EQUAL = auto()

    AND = auto()
    OR = auto()
    NOT = auto()

    ASSIGN = auto()

    # Delimitadores
    LPAREN = auto()
    RPAREN = auto()
    COMMA = auto()
    COLON = auto()

    EOF = auto()


@dataclass
class Token:
    type: TokenType
    lexeme: str
    line: int
    column: int