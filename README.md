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

# Transpilador de Portugol para Python

Projeto da 3ª nota de Teoria da Computação e Compiladores, Engenharia de Computação, UEMA.

O transpilador lê um arquivo Portugol, valida o programa e salva código Python 3. A linguagem-fonte é um subconjunto de Portugol com declarações, atribuições, entrada e saída, expressões, condicionais e laços `enquanto`. Consulte [a gramática EBNF](grammar/portugol.ebnf) e [a descrição formal](grammar/grammar.md).

## Instalação

Instale o Python 3.10 ou superior e extraia o ZIP. Abra o PowerShell ou terminal na pasta que contém este README e a pasta `src`. A execução usa apenas a biblioteca padrão.

```powershell
python --version
python -m src --help
```

No Windows, substitua `python` por `py` se for o comando disponível na sua instalação.

## Executar

```powershell
python -m src exemplos/valid/media.por -o media.py
python media.py
```

Digite `8` e `6`, pressionando Enter após cada valor. A saída esperada é `7.0`. Use ponto em valores decimais. Ao omitir `-o`, o arquivo .py é gravado ao lado da entrada. Uma saída existente é substituída após as fases de compilação concluírem com sucesso. O destino deve estar em uma pasta existente e ser diferente do arquivo de entrada.

## Como as fases se conectam

| Etapa | Arquivo | Entrada e saída |
|---|---|---|
| Interface de linha de comando | `src/__main__.py` | Lê o arquivo UTF-8, chama o pipeline e grava o Python |
| Orquestração | `src/pipeline.py` | Recebe o texto, encadeia as fases e devolve o texto Python |
| Léxico | `src/lexer.py` | Caracteres → tokens com linha e coluna |
| Sintático | `src/parser.py` | Tokens → árvore sintática abstrata (AST) |
| Semântico | `src/semantic.py` | AST → validação e tabela de símbolos do escopo do algoritmo |
| Geração | `src/generator.py` | AST validada e tabela → código Python |

A análise semântica detecta nomes não declarados, redeclarações e tipos incompatíveis. A divisão produz real, inteiro pode ser atribuído a real e as condições exigem valor lógico. A tradução inicializa as variáveis com valores padrão de cada tipo. Para entrada lógica use `verdadeiro` ou `falso`.

## Exemplos e testes

Os três códigos Python correspondentes aos válidos estão em `exemplos/gerados/`. Para gerar novamente, use a interface mostrada acima.

| Entrada Portugol | Dados digitados | Resultado esperado |
|---|---|---|
| `exemplos/valid/media.por` | 8, depois 6 | 7.0 |
| `exemplos/valid/condicional.por` | 18 | Maior de idade |
| `exemplos/valid/repeticao.por` | Nenhum | 1 a 10, um número por linha |
| `exemplos/invalid/erro_lexico.por` | Nenhum | Identificador inválido na linha 3 |
| `exemplos/invalid/erro_sintatico.por` | Nenhum | Falta de fechamento de parêntese, detectada na linha 4 |
| `exemplos/invalid/erro_semantico.por` | Nenhum | Variável `idade` não declarada na linha 3 |

Para verificar uma rejeição e seu código de saída no PowerShell:

```powershell
python -m src exemplos/invalid/erro_semantico.por -o erro.py
$LASTEXITCODE
```

O código de saída é `1` para falhas de compilação ou de arquivo e `0` em caso de sucesso. Uma entrada rejeitada não cria nem sobrescreve a saída.

A suíte existente de testes do front-end requer pytest:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
```
