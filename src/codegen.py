from . import ast_nodes as ast  #importa os tipos de nós da árvore sintática
from .semantic import SemanticAnalyzer  #importa o analisador para impedir emissão de programas inválidos

class CodeGenerator:  #converte declarações e comandos portugol em python
    TYPE_INPUT = {"inteiro": "int", "real": "float", "caractere": "str", "logico": "str"}  #conversões de entrada
    OPERATORS = {"e": "and", "ou": "or", "nao": "not", "==": "==", "!=": "!="}  #traduz operadores não idênticos

    def generate(self, program: ast.Program) -> str:  #valida e converte um programa completo
        symbols = SemanticAnalyzer().analyze(program).symbols  #recusa código com erros semânticos
        self._symbols = symbols  #guarda tipos para converter corretamente as leituras
        lines = [f"# Programa gerado a partir do algoritmo {program.name!r}."]  #identifica a origem do arquivo
        if not program.statements:  #verifica se o bloco principal está vazio
            lines.append("pass  # O algoritmo Portugol não possui comandos.")
        for statement in program.statements:  #visita comandos pela ordem original
            lines.extend(self._statement(statement, 0))  #emite cada comando com indentação inicial
        return "\n".join(lines) + "\n"  #retorna o programa final terminado com uma quebra de linha

    def _statement(self, statement: object, level: int) -> list[str]:  #cria linhas correspondentes a um comando
        prefix = "    " * level  #calcula a indentação do nível atual
        if isinstance(statement, ast.Assignment):  #gera uma atribuição
            return [f"{prefix}{statement.name} = {self._expression(statement.expression)}  # Atribuição Portugol."]  #retorna codigo e comentario
        if isinstance(statement, ast.Read):  #gera uma leitura de entrada
            conversion = self.TYPE_INPUT[self._symbols[statement.name].var_type]  #obtém a conversão adequada ao tipo
            if self._symbols[statement.name].var_type == "logico":  #trata a entrada lógica por palavras Portugol
                value = f"input('Digite {statement.name}: ').strip().lower() == 'verdadeiro'"  #converte verdadeiro/falso em bool (booleano)
            else:  #trata os outros tipos declarados
                value = f"{conversion}(input('Digite {statement.name}: '))"  #converte texto de entrada no tipo desejado
            return [f"{prefix}{statement.name} = {value}  # Leitura tipada de entrada."]  #retorna a leitura comentada
        if isinstance(statement, ast.Write):  #cria uma saída.
            return [f"{prefix}print({self._expression(statement.expression)})  # Escrita na saída padrão."]  #retorna print comentado
        if isinstance(statement, ast.If):  #gera uma condicional
            lines = [f"{prefix}if {self._expression(statement.condition)}:  # Condição Portugol."]  #abre o if verdadeiro
            lines.extend(self._body(statement.then_body, level + 1))  #emite a condição verdadeira
            if statement.else_body is not None:  #verifica se há condição falsa
                lines.append(f"{prefix}else:  # Ramo senao Portugol.")  #abre a condição falsa
                lines.extend(self._body(statement.else_body, level + 1))  #emite a condição falsa
            return lines  #retorna todas as linhas da condicional
        if isinstance(statement, ast.While):  #gera um laço
            lines = [f"{prefix}while {self._expression(statement.condition)}:  # Repetição enquanto."]  #abre o while
            lines.extend(self._body(statement.body, level + 1))  #emite o corpo do while com indentação
            return lines  #retorna as linhas do while
        raise TypeError(f"Comando não suportado: {type(statement).__name__}.")  #falha para nós desconhecidos

    def _body(self, statements: list, level: int) -> list[str]:  #bloco que pode ser vazio, indentado e com comentários
        if not statements:  #verifica se o bloco não tem comandos.
            return ["    " * level + "pass  # Bloco Portugol vazio."]  #mantém a sintaxe python válida
        lines = []  #prepara o resultado do bloco
        for statement in statements:  #percorre os comandos do bloco
            lines.extend(self._statement(statement, level))  #emite cada comando no nível indicado
        return lines #entrega as linhas produzidas

    def _expression(self, expression: object) -> str:  #converte uma expressão para python
        if isinstance(expression, ast.Literal):  #converte constantes
            if expression.literal_type == "caractere":  #trata strings
                return repr(expression.value)  #representação literal válida de python
            if expression.literal_type == "logico":  #trata booleanos
                return "True" if expression.value else "False"  #emite o literal booleano python
            return repr(expression.value)  #emite literais numéricos
        if isinstance(expression, ast.Identifier):  #converte referências a variáveis
            return expression.name  #mantém o nome válido do identificador
        if isinstance(expression, ast.UnaryExpression):  #converte operadores unários
            operator = self.OPERATORS.get(expression.operator, expression.operator)  #traduz o operador quando necessário
            return f"({operator}{' ' if operator.isalpha() else ''}{self._expression(expression.operand)})"  #agrupa a operação
        if isinstance(expression, ast.BinaryExpression):  #converte operações binárias
            operator = self.OPERATORS.get(expression.operator, expression.operator)  #traduz conectivos lógicos
            return f"({self._expression(expression.left)} {operator} {self._expression(expression.right)})"  #preserva precedência com parênteses.
        raise TypeError(f"Expressão não suportada: {type(expression).__name__}.")  #falha claramente para nós desconhecidos


def generate(program: ast.Program) -> str:  #disponibiliza a função pública de geração
    return CodeGenerator().generate(program)  #gera código usando uma instância nova
