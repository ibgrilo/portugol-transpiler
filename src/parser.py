from .tokens import Token, TokenType
from .ast_nodes import (
    Program,
    VarDeclaration,
    Identifier,
    Literal,
    BinaryExpression,
    UnaryExpression,
    Assignment,
    Read,
    Write,
    If,
    While,
)


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.position = 0

    def current(self):
        return self.tokens[self.position]

    def advance(self):
        token = self.current()

        if token.type != TokenType.EOF:
            self.position += 1

        return token

    def check(self, token_type):
        return self.current().type == token_type

    def match(self, *types):
        if self.current().type in types:
            return self.advance()

        return None

    def expect(self, token_type):
        token = self.current()

        if token.type != token_type:
            raise SyntaxError(
                f"Esperado {token_type.name}, encontrado "
                f"{token.type.name} na linha {token.line}, "
                f"coluna {token.column}"
            )

        return self.advance()
    
    def parse_program(self):
        self.expect(TokenType.ALGORITHM)
        name = self.expect(TokenType.STRING).lexeme[1:-1]

        declarations = []

        if self.check(TokenType.VAR):
            declarations = self.parse_declarations()

        self.expect(TokenType.BEGIN)

        statements = self.parse_block(TokenType.END_ALGORITHM)

        self.expect(TokenType.END_ALGORITHM)
        self.expect(TokenType.EOF)

        return Program(name, declarations, statements)

    def parse_declarations(self):
        self.expect(TokenType.VAR)

        declarations = [self.parse_declaration()]

        while self.check(TokenType.IDENTIFIER):
            declarations.append(self.parse_declaration())

        return declarations


    def parse_declaration(self):
        first = self.expect(TokenType.IDENTIFIER)
        names = [first.lexeme]

        while self.match(TokenType.COMMA):
            names.append(self.expect(TokenType.IDENTIFIER).lexeme)

        self.expect(TokenType.COLON)

        var_type = self.match(
            TokenType.TYPE_INTEGER,
            TokenType.TYPE_REAL,
            TokenType.TYPE_STRING,
            TokenType.TYPE_BOOLEAN
        )

        if var_type is None:
            token = self.current()
            raise SyntaxError(
                f"Tipo inválido na linha {token.line}, coluna {token.column}"
            )

        return VarDeclaration(names, var_type.lexeme, first.line)

    def parse_block(self, *end_types):
        statements = []

        while self.current().type not in end_types:
            if self.check(TokenType.EOF):
                token = self.current()
                raise SyntaxError(
                    f"Fim inesperado do arquivo na linha {token.line}"
                )

            statements.append(self.parse_statement())

        return statements   

    def parse_statement(self):
        token = self.current()

        if token.type == TokenType.READ:
            return self.parse_read()

        if token.type == TokenType.WRITE:
            return self.parse_write()

        if token.type == TokenType.IDENTIFIER:
            return self.parse_assignment()

        if token.type == TokenType.IF:
            return self.parse_if()

        if token.type == TokenType.WHILE:
            return self.parse_while()

        raise SyntaxError(
            f"Comando inesperado '{token.lexeme}' na linha "
            f"{token.line}, coluna {token.column}"
        )

    def parse_read(self):
        token = self.expect(TokenType.READ)

        self.expect(TokenType.LPAREN)
        name = self.expect(TokenType.IDENTIFIER).lexeme
        self.expect(TokenType.RPAREN)

        return Read(name, token.line)

    def parse_write(self):
        token = self.expect(TokenType.WRITE)

        self.expect(TokenType.LPAREN)
        expression = self.parse_expression()
        self.expect(TokenType.RPAREN)

        return Write(expression, token.line)
    
    def parse_assignment(self):
        token = self.expect(TokenType.IDENTIFIER)

        self.expect(TokenType.ASSIGN)
        expression = self.parse_expression()

        return Assignment(token.lexeme, expression, token.line)

    def parse_if(self):
        token = self.expect(TokenType.IF)

        self.expect(TokenType.LPAREN)
        condition = self.parse_expression()
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.THEN)

        then_body = self.parse_block(
            TokenType.ELSE, TokenType.END_IF
        )

        else_body = None

        if self.match(TokenType.ELSE):
            else_body = self.parse_block(TokenType.END_IF)

        self.expect(TokenType.END_IF)

        return If(condition, then_body, else_body, token.line)
    
    def parse_while(self):
        token = self.expect(TokenType.WHILE)

        self.expect(TokenType.LPAREN)
        condition = self.parse_expression()
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.DO)

        body = self.parse_block(TokenType.END_WHILE)

        self.expect(TokenType.END_WHILE)

        return While(condition, body, token.line)

    def parse_expression(self):
        return self.parse_disjunction()

    def parse_disjunction(self):
        left = self.parse_conjunction()

        while operator := self.match(TokenType.OR):
            right = self.parse_conjunction()
            left = BinaryExpression(left, operator.lexeme, right, operator.line)

        return left

    def parse_conjunction(self):
        left = self.parse_negation()

        while operator := self.match(TokenType.AND):
            right = self.parse_negation()
            left = BinaryExpression(left, operator.lexeme, right, operator.line)

        return left

    def parse_negation(self):
        operator = self.match(TokenType.NOT)

        if operator:
            return UnaryExpression(
                operator.lexeme, self.parse_negation(), operator.line
            )

        return self.parse_equality()

    def parse_equality(self):
        left = self.parse_relational()

        while operator := self.match(TokenType.EQUAL, TokenType.NOT_EQUAL):
            right = self.parse_relational()
            left = BinaryExpression(left, operator.lexeme, right, operator.line)

        return left

    def parse_relational(self):
        left = self.parse_additive()

        while operator := self.match(
            TokenType.GREATER,
            TokenType.LESS,
            TokenType.GREATER_EQUAL,
            TokenType.LESS_EQUAL
        ):
            right = self.parse_additive()
            left = BinaryExpression(left, operator.lexeme, right, operator.line)

        return left

    def parse_additive(self):
        left = self.parse_multiplicative()

        while operator := self.match(TokenType.PLUS, TokenType.MINUS):
            right = self.parse_multiplicative()
            left = BinaryExpression(left, operator.lexeme, right, operator.line)

        return left

    def parse_multiplicative(self):
        left = self.parse_unary()

        while operator := self.match(TokenType.MULTIPLY, TokenType.DIVIDE):
            right = self.parse_unary()
            left = BinaryExpression(left, operator.lexeme, right, operator.line)

        return left

    def parse_unary(self):
        operator = self.match(TokenType.MINUS)

        if operator:
            return UnaryExpression(
                operator.lexeme, self.parse_unary(), operator.line
            )

        return self.parse_primary()

    def parse_primary(self):
        token = self.current()

        if self.match(TokenType.INTEGER):
            return Literal(int(token.lexeme), "inteiro", token.line)

        if self.match(TokenType.REAL):
            return Literal(float(token.lexeme), "real", token.line)

        if self.match(TokenType.STRING):
            return Literal(token.lexeme[1:-1], "caractere", token.line)

        if self.match(TokenType.BOOLEAN):
            return Literal(token.lexeme == "verdadeiro", "logico", token.line)

        if self.match(TokenType.IDENTIFIER):
            return Identifier(token.lexeme, token.line)

        if self.match(TokenType.LPAREN):
            expression = self.parse_expression()
            self.expect(TokenType.RPAREN)
            return expression

        raise SyntaxError(
            f"Expressão inválida na linha {token.line}, "
            f"coluna {token.column}: '{token.lexeme}'"
        )
    
    def parse_additive(self):
        left = self.parse_multiplicative()

        while operator := self.match(TokenType.PLUS, TokenType.MINUS):
            right = self.parse_multiplicative()
            left = BinaryExpression(left, operator.lexeme, right, operator.line)

        return left          