from src.lexer import Lexer
from src.parser import Parser
from pprint import pprint

source = '''
algoritmo "teste"
var
    x, y, z: inteiro
inicio
    x = 2
    y = 3
    z = x + y
    se (x > y) entao
        escreva("x é maior que y")
    senao
        escreva("x é menor ou igual a y")
    fimse

fimalgoritmo
'''

ast = Parser(Lexer(source).tokenize()).parse_program()

pprint(ast)