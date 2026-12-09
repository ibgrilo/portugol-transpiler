from dataclasses import dataclass  #importa a ferramenta usada para declarar símbolos
from . import ast_nodes as ast  #importa os tipos de nós da árvore sintática


@dataclass  #gera automaticamente inicializador e representação de cada símbolo
class Symbol:  #representa um identificador no escopo do programa
    name: str  #guarda o nome declarado
    var_type: str  #guarda o tipo portugol declarado
    scope: str  #guarda o escopo ao qual a declaração pertence
    line: int  #guarda a linha da declaração para mensagens de erro


class SemanticError(Exception):  #distingue falhas semânticas 
    """# Erro produzido quando uma regra semântica é violada."""


class SymbolTable:  #mantém os símbolos declarados no escopo global do algoritmo
    def __init__(self):  #inicializa uma tabela vazia
        self._symbols: dict[str, Symbol] = {}  #indexa os símbolos pelo nome

    def declare(self, name: str, var_type: str, line: int, scope: str = "global") -> None:  #registra uma declaração
        if name in self._symbols:  #verifica se o nome já existe neste escopo
            previous = self._symbols[name]  #recupera a primeira declaração para dar contexto
            raise SemanticError(f"Identificador duplicado '{name}' na linha {line}; declarado na linha {previous.line}.")  #informa a duplicidade
        self._symbols[name] = Symbol(name, var_type, scope, line)  #armazena o símbolo novo

    def lookup(self, name: str, line: int) -> Symbol:  #localiza um identificador ou informa sua ausência
        if name not in self._symbols:  #detecta usos sem declaração prévia.
            raise SemanticError(f"Identificador não declarado '{name}' na linha {line}.")  #informa o erro
        return self._symbols[name]  #retorna os metadados do identificador

    @property  #expõe os símbolos sem permitir substituir a propriedade diretamente
    def symbols(self) -> dict[str, Symbol]:  #retorna a visão da tabela de símbolos
        return dict(self._symbols)  #devolve uma cópia para proteger o estado interno


class SemanticAnalyzer:  #percorre a AST, preenche a tabela e verifica tipos
    NUMERIC_TYPES = {"inteiro", "real"}  #define os tipos aceitos em operações numéricas

    def __init__(self):  #cria um analisador pronto para uma execução
        self.symbol_table = SymbolTable()  #inicializa a tabela do escopo global

    def analyze(self, program: ast.Program) -> SymbolTable:  #analisa o programa e devolve a tabela preenchida
        self.symbol_table = SymbolTable()  #garante estado limpo caso o analisador seja reutilizado
        for declaration in program.declarations:  #processa todas as declarações antes dos comandos
            for name in declaration.names:  #considera cada identificador listado na declaração
                self.symbol_table.declare(name, declaration.var_type, declaration.line)  #registra tipo, escopo e linha
        for statement in program.statements:  #visita os comandos do bloco principal
            self._statement(statement)  #valida os nomes e tipos usados no comando
        return self.symbol_table  #entrega a tabela para inspeção ou uso posterior

    def _statement(self, statement: object) -> None:  #valida um comando e seus subcomandos
        if isinstance(statement, ast.Assignment):  #trata uma atribuição
            target = self.symbol_table.lookup(statement.name, statement.line)  #confere se o alvo foi declarado
            value_type = self._expression(statement.expression)  #descobre o tipo da expressão atribuída
            self._require_assignable(target.var_type, value_type, statement.line)  #confere compatibilidade com o destino
        elif isinstance(statement, ast.Read):  #trata uma leitura de entrada
            self.symbol_table.lookup(statement.name, statement.line)  #exige que o destino de leitura exista
        elif isinstance(statement, ast.Write):  #trata uma escrita de saída
            self._expression(statement.expression)  #confere os identificadores e operadores da expressão
        elif isinstance(statement, ast.If):  #trata uma estrutura condicional
            condition_type = self._expression(statement.condition)  #calcula o tipo da condição
            self._require_type("logico", condition_type, statement.line, "condição de se")  #exige condição lógica
            for child in statement.then_body:  #percorre os comandos do ramo verdadeiro
                self._statement(child)  #valida cada comando aninhado
            for child in statement.else_body or []:  #percorre os comandos do ramo falso, se existir
                self._statement(child)  #valida cada comando aninhado
        elif isinstance(statement, ast.While):  #trata um laço enquanto
            condition_type = self._expression(statement.condition)  #calcula o tipo da condição
            self._require_type("logico", condition_type, statement.line, "condição de enquanto")  #exige condição lógica
            for child in statement.body:  #percorre os comandos do corpo do laço
                self._statement(child)  #valida cada comando aninhado

    def _expression(self, expression: object) -> str:  #infere e valida o tipo de uma expressão
        if isinstance(expression, ast.Literal):  #trata valores constantes
            return expression.literal_type  #retorna o tipo declarado pelo parser
        if isinstance(expression, ast.Identifier):  #trata uma referência a variável
            return self.symbol_table.lookup(expression.name, expression.line).var_type  #obtém o tipo declarado
        if isinstance(expression, ast.UnaryExpression):  #trata operadores unários
            operand_type = self._expression(expression.operand)  #valida o operando recursivamente
            if expression.operator == "-" and operand_type in self.NUMERIC_TYPES:  #aceita sinal negativo em números
                return operand_type  #preserva o tipo numérico do operando
            if expression.operator == "nao" and operand_type == "logico":  #aceita negação de lógica
                return "logico"  #o resultado da negação é lógico
            raise SemanticError(f"Operador '{expression.operator}' incompatível com {operand_type} na linha {expression.line}.")  #uso inválido
        if isinstance(expression, ast.BinaryExpression):  #trata operadores binários
            left_type = self._expression(expression.left)  #infere e valida o lado esquerdo
            right_type = self._expression(expression.right)  #infere e valida o lado direito
            return self._binary_type(expression.operator, left_type, right_type, expression.line)  #devolve o tipo do resultado
        raise SemanticError(f"Expressão não suportada: {type(expression).__name__}.")  #protege contra nós desconhecidos

    def _binary_type(self, operator: str, left: str, right: str, line: int) -> str:  #calcula o tipo de operação binária
        if operator in ("+", "-", "*"):  #trata operações aritméticas comuns
            if left in self.NUMERIC_TYPES and right in self.NUMERIC_TYPES:  #exige operandos numéricos
                return "real" if "real" in (left, right) else "inteiro"  #promove o resultado se houver real
        elif operator == "/":  #trata divisão
            if left in self.NUMERIC_TYPES and right in self.NUMERIC_TYPES:  #exige operandos numéricos
                return "real"  #considera que a divisão produz resultado real
        elif operator in ("e", "ou"):  #trata conectivos lógicos
            if left == right == "logico":  #exige dois valores lógicos
                return "logico"  #conectivos lógicos produzem valor lógico
        elif operator in (">", "<", ">=", "<="):  #trata comparações de ordem
            if left in self.NUMERIC_TYPES and right in self.NUMERIC_TYPES:  #aceita comparações numéricas
                return "logico"  #comparações produzem valor lógico
            if left == right == "caractere":  #aceita comparação lexical de caracteres
                return "logico"  #comparações produzem valor lógico
        elif operator in ("==", "!="):  #trata comparações de igualdade
            if left == right or (left in self.NUMERIC_TYPES and right in self.NUMERIC_TYPES):  #permite igualdade de tipos compatíveis
                return "logico"  #igualdades produzem valor lógico
        raise SemanticError(f"Tipos incompatíveis '{left}' e '{right}' para '{operator}' na linha {line}.")  #erro - operandos inválidos

    def _require_assignable(self, target: str, value: str, line: int) -> None:  #confere se o valor cabe no tipo destino
        if target == value or (target == "real" and value == "inteiro"):  #aceita igualdade ou promoção inteiro para real
            return  #a atribuição é válida
        raise SemanticError(f"Tipos incompatíveis na atribuição da linha {line}: esperado {target}, recebido {value}.")  #informa o conflito

    def _require_type(self, expected: str, actual: str, line: int, context: str) -> None:  #exige um tipo específico
        if expected != actual:  #compara o tipo exigido com o inferido
            raise SemanticError(f"Tipo incompatível na {context}, linha {line}: esperado {expected}, recebido {actual}.")  #informa o conflito


def analyze(program: ast.Program) -> SymbolTable:  #disponibiliza uma função simples para a API pública
    return SemanticAnalyzer().analyze(program)  #executa a análise com uma instância nova
