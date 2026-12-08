from dataclasses import dataclass  # Importa a ferramenta usada para declarar símbolos de forma concisa.

from . import ast_nodes as ast  # Importa os tipos de nós da árvore sintática.


@dataclass  # Gera automaticamente inicializador e representação para cada símbolo.
class Symbol:  # Representa a declaração de um identificador no escopo do programa.
    name: str  # Guarda o nome declarado.
    var_type: str  # Guarda o tipo Portugol declarado.
    scope: str  # Guarda o escopo ao qual a declaração pertence.
    line: int  # Guarda a linha da declaração para mensagens de erro.


class SemanticError(Exception):  # Distingue falhas semânticas dos erros léxicos e sintáticos.
    """# Erro produzido quando uma regra semântica é violada."""


class SymbolTable:  # Mantém os símbolos declarados no escopo global do algoritmo.
    def __init__(self):  # Inicializa uma tabela vazia.
        self._symbols: dict[str, Symbol] = {}  # Indexa os símbolos pelo nome.

    def declare(self, name: str, var_type: str, line: int, scope: str = "global") -> None:  # Registra uma declaração.
        if name in self._symbols:  # Verifica se o nome já existe neste escopo.
            previous = self._symbols[name]  # Recupera a primeira declaração para dar contexto.
            raise SemanticError(f"Identificador duplicado '{name}' na linha {line}; declarado na linha {previous.line}.")  # Informa a duplicidade.
        self._symbols[name] = Symbol(name, var_type, scope, line)  # Armazena o símbolo novo.

    def lookup(self, name: str, line: int) -> Symbol:  # Localiza um identificador ou informa sua ausência.
        if name not in self._symbols:  # Detecta usos sem declaração prévia.
            raise SemanticError(f"Identificador não declarado '{name}' na linha {line}.")  # Informa o erro.
        return self._symbols[name]  # Retorna os metadados do identificador.

    @property  # Expõe os símbolos sem permitir substituir a propriedade diretamente.
    def symbols(self) -> dict[str, Symbol]:  # Retorna a visão da tabela de símbolos.
        return dict(self._symbols)  # Devolve uma cópia para proteger o estado interno.


class SemanticAnalyzer:  # Percorre a AST, preenche a tabela e verifica tipos.
    NUMERIC_TYPES = {"inteiro", "real"}  # Define os tipos aceitos em operações numéricas.

    def __init__(self):  # Cria um analisador pronto para uma execução.
        self.symbol_table = SymbolTable()  # Inicializa a tabela do escopo global.

    def analyze(self, program: ast.Program) -> SymbolTable:  # Analisa o programa e devolve a tabela preenchida.
        self.symbol_table = SymbolTable()  # Garante estado limpo caso o analisador seja reutilizado.
        for declaration in program.declarations:  # Processa todas as declarações antes dos comandos.
            for name in declaration.names:  # Considera cada identificador listado na declaração.
                self.symbol_table.declare(name, declaration.var_type, declaration.line)  # Registra tipo, escopo e linha.
        for statement in program.statements:  # Visita os comandos do bloco principal.
            self._statement(statement)  # Valida os nomes e tipos usados no comando.
        return self.symbol_table  # Entrega a tabela para inspeção ou uso posterior.

    def _statement(self, statement: object) -> None:  # Valida um comando e seus subcomandos.
        if isinstance(statement, ast.Assignment):  # Trata uma atribuição.
            target = self.symbol_table.lookup(statement.name, statement.line)  # Confere se o alvo foi declarado.
            value_type = self._expression(statement.expression)  # Descobre o tipo da expressão atribuída.
            self._require_assignable(target.var_type, value_type, statement.line)  # Confere compatibilidade com o destino.
        elif isinstance(statement, ast.Read):  # Trata uma leitura de entrada.
            self.symbol_table.lookup(statement.name, statement.line)  # Exige que o destino de leitura exista.
        elif isinstance(statement, ast.Write):  # Trata uma escrita de saída.
            self._expression(statement.expression)  # Confere os identificadores e operadores da expressão.
        elif isinstance(statement, ast.If):  # Trata uma estrutura condicional.
            condition_type = self._expression(statement.condition)  # Calcula o tipo da condição.
            self._require_type("logico", condition_type, statement.line, "condição de se")  # Exige condição lógica.
            for child in statement.then_body:  # Percorre os comandos do ramo verdadeiro.
                self._statement(child)  # Valida cada comando aninhado.
            for child in statement.else_body or []:  # Percorre os comandos do ramo falso, se existir.
                self._statement(child)  # Valida cada comando aninhado.
        elif isinstance(statement, ast.While):  # Trata um laço enquanto.
            condition_type = self._expression(statement.condition)  # Calcula o tipo da condição.
            self._require_type("logico", condition_type, statement.line, "condição de enquanto")  # Exige condição lógica.
            for child in statement.body:  # Percorre os comandos do corpo do laço.
                self._statement(child)  # Valida cada comando aninhado.

    def _expression(self, expression: object) -> str:  # Infere e valida o tipo de uma expressão.
        if isinstance(expression, ast.Literal):  # Trata valores constantes.
            return expression.literal_type  # Retorna o tipo declarado pelo parser.
        if isinstance(expression, ast.Identifier):  # Trata uma referência a variável.
            return self.symbol_table.lookup(expression.name, expression.line).var_type  # Obtém o tipo declarado.
        if isinstance(expression, ast.UnaryExpression):  # Trata operadores unários.
            operand_type = self._expression(expression.operand)  # Valida o operando recursivamente.
            if expression.operator == "-" and operand_type in self.NUMERIC_TYPES:  # Aceita sinal negativo em números.
                return operand_type  # Preserva o tipo numérico do operando.
            if expression.operator == "nao" and operand_type == "logico":  # Aceita negação de lógica.
                return "logico"  # O resultado da negação é lógico.
            raise SemanticError(f"Operador '{expression.operator}' incompatível com {operand_type} na linha {expression.line}.")  # Informa uso inválido.
        if isinstance(expression, ast.BinaryExpression):  # Trata operadores binários.
            left_type = self._expression(expression.left)  # Infere e valida o lado esquerdo.
            right_type = self._expression(expression.right)  # Infere e valida o lado direito.
            return self._binary_type(expression.operator, left_type, right_type, expression.line)  # Devolve o tipo do resultado.
        raise SemanticError(f"Expressão não suportada: {type(expression).__name__}.")  # Protege contra nós desconhecidos.

    def _binary_type(self, operator: str, left: str, right: str, line: int) -> str:  # Calcula o tipo de operação binária.
        if operator in ("+", "-", "*"):  # Trata operações aritméticas comuns.
            if left in self.NUMERIC_TYPES and right in self.NUMERIC_TYPES:  # Exige operandos numéricos.
                return "real" if "real" in (left, right) else "inteiro"  # Promove o resultado se houver real.
        elif operator == "/":  # Trata divisão.
            if left in self.NUMERIC_TYPES and right in self.NUMERIC_TYPES:  # Exige operandos numéricos.
                return "real"  # Considera que a divisão produz resultado real.
        elif operator in ("e", "ou"):  # Trata conectivos lógicos.
            if left == right == "logico":  # Exige dois valores lógicos.
                return "logico"  # Conectivos lógicos produzem valor lógico.
        elif operator in (">", "<", ">=", "<="):  # Trata comparações de ordem.
            if left in self.NUMERIC_TYPES and right in self.NUMERIC_TYPES:  # Aceita comparações numéricas.
                return "logico"  # Comparações produzem valor lógico.
            if left == right == "caractere":  # Aceita comparação lexical de caracteres.
                return "logico"  # Comparações produzem valor lógico.
        elif operator in ("==", "!="):  # Trata comparações de igualdade.
            if left == right or (left in self.NUMERIC_TYPES and right in self.NUMERIC_TYPES):  # Permite igualdade de tipos compatíveis.
                return "logico"  # Igualdades produzem valor lógico.
        raise SemanticError(f"Tipos incompatíveis '{left}' e '{right}' para '{operator}' na linha {line}.")  # Relata operandos inválidos.

    def _require_assignable(self, target: str, value: str, line: int) -> None:  # Confere se o valor cabe no tipo destino.
        if target == value or (target == "real" and value == "inteiro"):  # Aceita igualdade ou promoção inteiro para real.
            return  # A atribuição é válida.
        raise SemanticError(f"Tipos incompatíveis na atribuição da linha {line}: esperado {target}, recebido {value}.")  # Informa o conflito.

    def _require_type(self, expected: str, actual: str, line: int, context: str) -> None:  # Exige um tipo específico.
        if expected != actual:  # Compara o tipo exigido com o inferido.
            raise SemanticError(f"Tipo incompatível na {context}, linha {line}: esperado {expected}, recebido {actual}.")  # Informa o conflito.


def analyze(program: ast.Program) -> SymbolTable:  # Disponibiliza uma função simples para a API pública.
    return SemanticAnalyzer().analyze(program)  # Executa a análise com uma instância nova.
