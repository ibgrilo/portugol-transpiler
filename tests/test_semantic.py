import pytest  #importa o suporte a casos parametrizados e exceções esperadas
from src.lexer import Lexer  #importa o analisador léxico do projeto
from src.parser import Parser  #importa o analisador sintático do projeto
from src.semantic import SemanticAnalyzer, SemanticError  #importa a análise semântica


def parse(source):  #converte texto Portugol em AST para os casos de teste
    return Parser(Lexer(source).tokenize()).parse_program()  #executa lexer e parser


@pytest.mark.parametrize("source", [  #lista programas semanticamente válidos
    'algoritmo "um" var n: inteiro inicio n <- 2 escreva(n) fimalgoritmo',  #testa atribuição e saída inteira
    'algoritmo "dois" var x: real inicio x <- 2 escreva(x) fimalgoritmo',  #testa promoção de inteiro para real
    'algoritmo "tres" var ok: logico inicio ok <- verdadeiro se (ok) entao escreva("sim") fimse fimalgoritmo',  #testa condição lógica
])  #fecha a lista de casos válidos
def test_valid_programs(source):  #confirma que os programas válidos passam
    symbols = SemanticAnalyzer().analyze(parse(source)).symbols  #analisa o programa e obtém os símbolos
    assert symbols  #confirma que as declarações foram armazenadas


@pytest.mark.parametrize("source, message", [  #lista principais erros exigidos
    ('algoritmo "x" inicio y <- 1 fimalgoritmo', "não declarado"),  #uso de variável não declarada
    ('algoritmo "x" var y: inteiro y: real inicio fimalgoritmo', "duplicado"),  #mesmo nome declarado duas vezes
    ('algoritmo "x" var y: inteiro inicio y <- "texto" fimalgoritmo', "incompatíveis"),  #atribuição tipo incompatível
])  # Fecha a lista de erros.
def test_invalid_programs(source, message):  #confirma que cada programa inválido é rejeitado
    with pytest.raises(SemanticError, match=message):  #exige erro semântico com mensagem correspondente
        SemanticAnalyzer().analyze(parse(source))  #executa a validação


def test_symbol_table_preserves_type_scope_and_line():  #verifica metadados básicos do símbolo.
    table = SemanticAnalyzer().analyze(parse('algoritmo "x"\nvar idade: inteiro\ninicio\nescreva(idade)\nfimalgoritmo'))  #analisa fonte multilinha
    symbol = table.symbols["idade"]  #recupera o identificador declarado
    assert (symbol.name, symbol.var_type, symbol.scope, symbol.line) == ("idade", "inteiro", "global", 2)  #confere os campos registrados
