import pytest  # Importa o suporte a casos parametrizados e exceções esperadas.

from src.lexer import Lexer  # Importa o analisador léxico do projeto.
from src.parser import Parser  # Importa o analisador sintático do projeto.
from src.semantic import SemanticAnalyzer, SemanticError  # Importa a análise semântica.


def parse(source):  # Converte texto Portugol em AST para os casos de teste.
    return Parser(Lexer(source).tokenize()).parse_program()  # Executa lexer e parser.


@pytest.mark.parametrize("source", [  # Lista programas semanticamente válidos.
    'algoritmo "um" var n: inteiro inicio n <- 2 escreva(n) fimalgoritmo',  # Testa atribuição e saída inteira.
    'algoritmo "dois" var x: real inicio x <- 2 escreva(x) fimalgoritmo',  # Testa promoção de inteiro para real.
    'algoritmo "tres" var ok: logico inicio ok <- verdadeiro se (ok) entao escreva("sim") fimse fimalgoritmo',  # Testa condição lógica.
])  # Fecha a lista de casos válidos.
def test_valid_programs(source):  # Confirma que os programas válidos passam.
    symbols = SemanticAnalyzer().analyze(parse(source)).symbols  # Analisa o programa e obtém os símbolos.
    assert symbols  # Confirma que as declarações foram armazenadas.


@pytest.mark.parametrize("source, message", [  # Lista os principais erros exigidos.
    ('algoritmo "x" inicio y <- 1 fimalgoritmo', "não declarado"),  # Usa variável sem declaração.
    ('algoritmo "x" var y: inteiro y: real inicio fimalgoritmo', "duplicado"),  # Declara o mesmo nome duas vezes.
    ('algoritmo "x" var y: inteiro inicio y <- "texto" fimalgoritmo', "incompatíveis"),  # Atribui tipo incompatível.
])  # Fecha a lista de erros.
def test_invalid_programs(source, message):  # Confirma que cada programa inválido é rejeitado.
    with pytest.raises(SemanticError, match=message):  # Exige erro semântico com mensagem correspondente.
        SemanticAnalyzer().analyze(parse(source))  # Executa a validação.


def test_symbol_table_preserves_type_scope_and_line():  # Verifica metadados básicos do símbolo.
    table = SemanticAnalyzer().analyze(parse('algoritmo "x"\nvar idade: inteiro\ninicio\nescreva(idade)\nfimalgoritmo'))  # Analisa fonte multilinha.
    symbol = table.symbols["idade"]  # Recupera o identificador declarado.
    assert (symbol.name, symbol.var_type, symbol.scope, symbol.line) == ("idade", "inteiro", "global", 2)  # Confere os campos registrados.
