from dataclasses import dataclass


@dataclass
class Program:
    name: str
    declarations: list
    statements: list


@dataclass
class VarDeclaration:
    names: list[str]
    var_type: str
    line: int


@dataclass
class Identifier:
    name: str
    line: int


@dataclass
class Literal:
    value: object
    literal_type: str
    line: int


@dataclass
class BinaryExpression:
    left: object
    operator: str
    right: object
    line: int


@dataclass
class UnaryExpression:
    operator: str
    operand: object
    line: int


@dataclass
class Assignment:
    name: str
    expression: object
    line: int


@dataclass
class Read:
    name: str
    line: int


@dataclass
class Write:
    expression: object
    line: int


@dataclass
class If:
    condition: object
    then_body: list
    else_body: list | None
    line: int


@dataclass
class While:
    condition: object
    body: list
    line: int