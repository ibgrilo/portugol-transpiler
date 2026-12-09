import ast as python_ast  #importa o parser da biblioteca padrão para validar sintaxe Python
import pytest  #importa os recursos de parametrização e exceções esperadas
from src.codegen import generate  #importa o gerador Python
from src.lexer import Lexer  #importa o analisador léxico
from src.parser import Parser  #importa o analisador sintático
from src.semantic import SemanticError  #importa o erro esperado para código inválido


def parse(source):  #converte código-fonte Portugol em AST
    return Parser(Lexer(source).tokenize()).parse_program()  #executa lexer e parser


@pytest.mark.parametrize("source", [  #fornece três programas Portugol válidos
    'algoritmo "um" var n: inteiro inicio n <- 2 escreva(n) fimalgoritmo',  #caso simples com inteiro
    'algoritmo "dois" var a, b, media: real inicio leia(a) leia(b) media <- (a + b) / 2 escreva(media) fimalgoritmo',  #caso de média
    'algoritmo "tres" var idade: inteiro inicio se (idade >= 18) entao escreva("maior") senao escreva("menor") fimse fimalgoritmo',  #caso condicional
])  #fecha a lista de programas
def test_generated_code_is_valid_python(source):  #confirma que cada saída pode ser analisada como Python
    generated = generate(parse(source))  #gera o código Python
    python_ast.parse(generated)  #verifica a sintaxe sem executar o programa
    assert "#" in generated  #confirma presença de comentários explicativos


def test_loop_generation_is_indented_and_translates_operators():  #verifica laço e tradução de conectivos
    source = 'algoritmo "loop" var n: inteiro inicio n <- 1 enquanto (n <= 3) faca escreva(n) n <- n + 1 fimenquanto fimalgoritmo'  #define o caso de repetição
    generated = generate(parse(source))  #gera Python para o caso
    assert "while (n <= 3):" in generated  #confirma a tradução do laço e da comparação
    assert "    print(n)" in generated  #confirma indentação do corpo


def test_codegen_rejects_semantic_errors():  #garante que código inválido não seja emitido
    source = 'algoritmo "invalido" inicio x <- 1 fimalgoritmo'  #usa variável não declarada
    with pytest.raises(SemanticError):  #espera a falha do analisador semântico
        generate(parse(source))  #a geração deve validar antes de emitir
