from .tokens import Token, TokenType

KEYWORDS = {
    "algoritmo": TokenType.ALGORITHM,
    "var": TokenType.VAR,
    "inicio": TokenType.BEGIN,
    "fimalgoritmo": TokenType.END_ALGORITHM,
    "inteiro": TokenType.TYPE_INTEGER,
    "real": TokenType.TYPE_REAL,
    "caractere": TokenType.TYPE_STRING,
    "logico": TokenType.TYPE_BOOLEAN,
    "se": TokenType.IF,
    "entao": TokenType.THEN,
    "senao": TokenType.ELSE,
    "fimse": TokenType.END_IF,
    "enquanto": TokenType.WHILE,
    "faca": TokenType.DO,
    "fimenquanto": TokenType.END_WHILE,
    "leia": TokenType.READ,
    "escreva": TokenType.WRITE,
    "verdadeiro": TokenType.BOOLEAN,
    "falso": TokenType.BOOLEAN,
    "e": TokenType.AND,
    "ou": TokenType.OR,
    "nao": TokenType.NOT,
}

OPERATORS = {
    "+": TokenType.PLUS,
    "-": TokenType.MINUS,
    "*": TokenType.MULTIPLY,
    "/": TokenType.DIVIDE,
    ">": TokenType.GREATER,
    "<": TokenType.LESS,
    ">=": TokenType.GREATER_EQUAL,
    "<=": TokenType.LESS_EQUAL,
    "==": TokenType.EQUAL,
    "!=": TokenType.NOT_EQUAL,
    "<-": TokenType.ASSIGN,
    "=": TokenType.ASSIGN,
}

DELIMITERS = {
    "(": TokenType.LPAREN,
    ")": TokenType.RPAREN,
    ",": TokenType.COMMA,
    ":": TokenType.COLON,
}

class Lexer:
    def __init__(self, source: str):
        self.source = source.replace("\r\n", "\n").replace("\r", "\n")
        self.position = 0
        self.line = 1
        self.column = 1

    def current(self):
        if self.position >= len(self.source):
            return None

        return self.source[self.position]


    def peek(self):
        if self.position + 1 >= len(self.source):
            return None

        return self.source[self.position + 1]


    def advance(self):
        char = self.current()

        if char is None:
            return None

        self.position += 1

        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1

        return char

    def skip_comment(self):
        while self.current() is not None and self.current() not in ("\n", "\r"):
            self.advance()

    def read_identifier(self):
        line = self.line
        column = self.column
        start = self.position

        while self.current() is not None:
            char = self.current()

            if char.isascii() and (char.isalnum() or char == "_"):
                self.advance()
            else:
                break

        lexeme = self.source[start:self.position]
        token_type = KEYWORDS.get(lexeme, TokenType.IDENTIFIER)

        return Token(token_type, lexeme, line, column)

    def read_number(self):
        line = self.line
        column = self.column
        start = self.position

        while self.current() is not None and self.current() in "0123456789":
            self.advance()

        token_type = TokenType.INTEGER

        if self.current() == ".":
            self.advance()

            if self.current() is None or self.current() not in "0123456789":
                raise ValueError(f"Número real inválido na linha {line}, coluna {column}")

            while self.current() is not None and self.current() in "0123456789":
                self.advance()

            token_type = TokenType.REAL

        char = self.current()

        if char is not None and (char.isalpha() or char == "_"):
            raise ValueError(f"Identificador inválido na linha {line}, coluna {column}")

        lexeme = self.source[start:self.position]

        return Token(token_type, lexeme, line, column)

    def read_operator(self):
        line = self.line
        column = self.column

        char = self.advance()
        next_char = self.current()

        # Verifica primeiro os operadores de dois caracteres
        if next_char is not None:
            operator = char + next_char

            if operator in OPERATORS:
                self.advance()
                return Token(OPERATORS[operator], operator, line, column)

        if char in OPERATORS:
            return Token(OPERATORS[char], char, line, column)

        raise ValueError(f"Operador inválido na linha {line}, coluna {column}")

    def read_string(self):
        line = self.line
        column = self.column
        start = self.position

        self.advance()

        while self.current() is not None and self.current() != '"':
            if self.current() in ("\n", "\r"):
                raise ValueError(f"Texto não terminado na linha {line}, coluna {column}")

            self.advance()

        if self.current() is None:
            raise ValueError(f"Texto não terminado na linha {line}, coluna {column}")

        self.advance()

        lexeme = self.source[start:self.position]

        return Token(TokenType.STRING, lexeme, line, column)

    def tokenize(self):
        tokens = []

        while self.current() is not None:
            char = self.current()

            if char in " \t\n\r":
                self.advance()

            elif char == "/" and self.peek() == "/":
                self.skip_comment()

            elif char.isascii() and (char.isalpha() or char == "_"):
                tokens.append(self.read_identifier())

            elif char in "0123456789":
                tokens.append(self.read_number())

            elif char == '"':
                tokens.append(self.read_string())

            elif char in OPERATORS or char == "!":
                tokens.append(self.read_operator())

            elif char in DELIMITERS:
                tokens.append(
                    Token(DELIMITERS[char], char, self.line, self.column)
                )
                self.advance()

            else:
                raise ValueError(
                    f"Caractere inválido '{char}' na linha "
                    f"{self.line}, coluna {self.column}"
                )

        tokens.append(Token(TokenType.EOF, "", self.line, self.column))

        return tokens