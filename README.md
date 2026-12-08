# portugol-transpiler

# Análise semântica e geração de código

Após analisar a sintaxe, valide e gere Python para um programa Portugol:

```python
from src.codegen import generate  # Importa a função que gera Python.
from src.lexer import Lexer  # Importa o analisador léxico.
from src.parser import Parser  # Importa o analisador sintático.

source = 'algoritmo "teste" var idade: inteiro inicio idade <- 18 escreva(idade) fimalgoritmo'  # Define um algoritmo Portugol.
program = Parser(Lexer(source).tokenize()).parse_program()  # Constrói a AST depois de tokenizar.
python_source = generate(program)  # Valida semanticamente e gera código Python.
print(python_source)  # Exibe o código gerado.
```

`src.semantic` oferece `SemanticAnalyzer`, `SymbolTable` e `SemanticError`. O gerador executa a análise semântica antes de produzir código e interrompe a tradução se encontrar identificadores não declarados ou duplicados, incompatibilidade de tipos ou expressões inválidas. O escopo atual é global por algoritmo.

O estudo de caso, os trechos de saída e a comparação entre entradas válidas e inválidas estão em [`docs/secao4.md`](docs/secao4.md).
ppppp

