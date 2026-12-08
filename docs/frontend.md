# Análise léxica e sintática

O front-end do transpilador é responsável pelo reconhecimento dos tokens, pela validação sintática e pela construção da árvore sintática abstrata (AST).

## Utilização

```python
from src.lexer import Lexer
from src.parser import Parser

source = 'algoritmo "teste" inicio escreva(10) fimalgoritmo'

tokens = Lexer(source).tokenize()
ast = Parser(tokens).parse_program()
```

## Módulos

| Arquivo | Responsabilidade |
|---|---|
| `tokens.py` | Definição dos tipos de tokens |
| `lexer.py` | Análise léxica |
| `parser.py` | Análise sintática por descida recursiva |
| `ast_nodes.py` | Estruturas da árvore sintática |

## Estrutura da AST

| Nó | Atributos |
|---|---|
| `Program` | name, declarations, statements |
| `VarDeclaration` | names, var_type, line |
| `Identifier` | name, line |
| `Literal` | value, literal_type, line |
| `BinaryExpression` | left, operator, right, line |
| `UnaryExpression` | operator, operand, line |
| `Assignment` | name, expression, line |
| `Read` | name, line |
| `Write` | expression, line |
| `If` | condition, then_body, else_body, line |
| `While` | condition, body, line |

Os tipos são representados pelas strings `inteiro`, `real`, `caractere` e `logico`.

Os valores dos literais são convertidos para os tipos correspondentes do Python: `int`, `float`, `str` e `bool`.

Os operadores das expressões preservam sua representação original em Portugol.

A ausência do bloco `senao` é representada por `None`.

## Tratamento de erros

- Erros léxicos: `ValueError`.
- Erros sintáticos: `SyntaxError`.

As mensagens incluem a localização do erro no código-fonte.

## Integração

A AST retornada por `parse_program()` deverá ser utilizada como entrada da análise semântica e, após sua validação, da geração de código.

O front-end não executa expressões, não verifica a declaração de variáveis e não valida a compatibilidade de tipos.