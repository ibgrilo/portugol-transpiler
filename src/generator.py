"""Geração de código Python a partir da AST validada."""

from . import ast_nodes as ast
from .semantic import SemanticAnalyzer, SymbolTable


class PythonGenerator:
    """Converte o programa e sua tabela de símbolos em código Python 3."""

    OPERATORS = {
        "e": "and",
        "ou": "or",
        "nao": "not",
    }

    DEFAULT_VALUES = {
        "inteiro": "0",
        "real": "0.0",
        "caractere": "''",
        "logico": "False",
    }

    def generate(self, program: ast.Program, symbols: SymbolTable | dict | None = None) -> str:
        if symbols is None:
            symbols = SemanticAnalyzer().analyze(program)
        elif isinstance(symbols, SymbolTable):
            # Garante que o uso direto pela pipeline ainda valide a AST.
            pass

        if isinstance(symbols, SymbolTable):
            symbol_map = symbols.symbols
        else:
            symbol_map = dict(symbols)

        self._symbols = symbol_map
        lines = [f"# Programa gerado a partir do algoritmo {program.name!r}."]

        initialized = set()
        for declaration in program.declarations:
            value = self.DEFAULT_VALUES.get(declaration.var_type, "None")
            for name in declaration.names:
                lines.append(f"{name} = {value}  # Inicialização do tipo {declaration.var_type}.")
                initialized.add(name)

        if not initialized and not program.statements:
            lines.append("pass  # O algoritmo Portugol não possui comandos.")

        for statement in program.statements:
            lines.extend(self._statement(statement, 0))

        return "\n".join(lines) + "\n"

    def _statement(self, statement: object, level: int) -> list[str]:
        prefix = "    " * level

        if isinstance(statement, ast.Assignment):
            return [f"{prefix}{statement.name} = {self._expression(statement.expression)}  # Atribuição Portugol."]

        if isinstance(statement, ast.Read):
            symbol = self._symbols[statement.name]
            var_type = symbol.var_type
            if var_type == "inteiro":
                value = f"int(input('Digite {statement.name}: '))"
            elif var_type == "real":
                value = f"float(input('Digite {statement.name}: '))"
            elif var_type == "logico":
                value = f"input('Digite {statement.name}: ').strip().lower() == 'verdadeiro'"
            else:
                value = f"input('Digite {statement.name}: ')"
            return [f"{prefix}{statement.name} = {value}  # Leitura tipada de entrada."]

        if isinstance(statement, ast.Write):
            return [f"{prefix}print({self._expression(statement.expression)})  # Escrita na saída padrão."]

        if isinstance(statement, ast.If):
            lines = [f"{prefix}if {self._expression(statement.condition)}:  # Condição Portugol."]
            lines.extend(self._body(statement.then_body, level + 1))
            if statement.else_body is not None:
                lines.append(f"{prefix}else:  # Ramo senao Portugol.")
                lines.extend(self._body(statement.else_body, level + 1))
            return lines

        if isinstance(statement, ast.While):
            lines = [f"{prefix}while {self._expression(statement.condition)}:  # Repetição enquanto."]
            lines.extend(self._body(statement.body, level + 1))
            return lines

        raise TypeError(f"Comando não suportado: {type(statement).__name__}.")

    def _body(self, statements: list, level: int) -> list[str]:
        if not statements:
            return ["    " * level + "pass  # Bloco Portugol vazio."]
        lines = []
        for statement in statements:
            lines.extend(self._statement(statement, level))
        return lines

    def _expression(self, expression: object) -> str:
        if isinstance(expression, ast.Literal):
            if expression.literal_type == "caractere":
                return repr(expression.value)
            if expression.literal_type == "logico":
                return "True" if expression.value else "False"
            return repr(expression.value)

        if isinstance(expression, ast.Identifier):
            return expression.name

        if isinstance(expression, ast.UnaryExpression):
            operator = self.OPERATORS.get(expression.operator, expression.operator)
            separator = " " if operator.isalpha() else ""
            return f"({operator}{separator}{self._expression(expression.operand)})"

        if isinstance(expression, ast.BinaryExpression):
            operator = self.OPERATORS.get(expression.operator, expression.operator)
            return f"({self._expression(expression.left)} {operator} {self._expression(expression.right)})"

        raise TypeError(f"Expressão não suportada: {type(expression).__name__}.")


def generate(program: ast.Program, symbols: SymbolTable | dict | None = None) -> str:
    """Função pública equivalente à criação de um PythonGenerator."""
    return PythonGenerator().generate(program, symbols)
