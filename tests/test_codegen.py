import ast as python_ast  # Importa o parser da biblioteca padrão para validar sintaxe Python.

import pytest  # Importa os recursos de parametrização e exceções esperadas.

from src.codegen import generate  # Importa o gerador Python.
from src.lexer import Lexer  # Importa o analisador léxico.
from src.parser import Parser  # Importa o analisador sintático.
from src.semantic import SemanticError  # Importa o erro esperado para código inválido.


def parse(source):  # Converte código-fonte Portugol em AST.
    return Parser(Lexer(source).tokenize()).parse_program()  # Executa lexer e parser.


@pytest.mark.parametrize("source", [  # Fornece três programas Portugol válidos.
    'algoritmo "um" var n: inteiro inicio n <- 2 escreva(n) fimalgoritmo',  # Caso simples com inteiro.
    'algoritmo "dois" var a, b, media: real inicio leia(a) leia(b) media <- (a + b) / 2 escreva(media) fimalgoritmo',  # Caso de média.
    'algoritmo "tres" var idade: inteiro inicio se (idade >= 18) entao escreva("maior") senao escreva("menor") fimse fimalgoritmo',  # Caso condicional.
])  # Fecha a lista de programas.
def test_generated_code_is_valid_python(source):  # Confirma que cada saída pode ser analisada como Python.
    generated = generate(parse(source))  # Gera o código Python.
    python_ast.parse(generated)  # Verifica a sintaxe sem executar o programa.
    assert "#" in generated  # Confirma presença de comentários explicativos.


def test_loop_generation_is_indented_and_translates_operators():  # Verifica laço e tradução de conectivos.
    source = 'algoritmo "loop" var n: inteiro inicio n <- 1 enquanto (n <= 3) faca escreva(n) n <- n + 1 fimenquanto fimalgoritmo'  # Define o caso de repetição.
    generated = generate(parse(source))  # Gera Python para o caso.
    assert "while (n <= 3):" in generated  # Confirma a tradução do laço e da comparação.
    assert "    print(n)" in generated  # Confirma indentação do corpo.


def test_codegen_rejects_semantic_errors():  # Garante que código inválido não seja emitido.
    source = 'algoritmo "invalido" inicio x <- 1 fimalgoritmo'  # Usa variável não declarada.
    with pytest.raises(SemanticError):  # Espera a falha do analisador semântico.
        generate(parse(source))  # A geração deve validar antes de emitir.
