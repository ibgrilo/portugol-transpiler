# Especificação formal da gramática

A sintaxe do subconjunto de Portugol implementado neste projeto é definida por uma gramática livre de contexto, representada pela quádrupla G = (V, T, P, S).

## V — Símbolos não terminais

Considerando a gramática sintática em EBNF:

V = {
programa, declaracoes, declaracao, tipo,
comando, leitura, escrita, atribuicao,
condicional, repeticao, expressao,
disjuncao, conjuncao, negacao, igualdade,
relacional, aditiva, multiplicativa, unaria,
primaria
}

## T — Símbolos terminais

| Categoria | Terminais |
|---|---|
| Estrutura | algoritmo, var, inicio, fimalgoritmo |
| Tipos | inteiro, real, caractere, logico |
| Entrada e saída | leia, escreva |
| Condicional | se, entao, senao, fimse |
| Repetição | enquanto, faca, fimenquanto |
| Operadores aritméticos | +, -, *, / |
| Operadores relacionais | >, <, >=, <=, ==, != |
| Operadores lógicos | e, ou, nao |
| Atribuição | <-, = |
| Delimitadores | (, ), vírgula, : |
| Identificadores | IDENTIFIER |
| Literais | INTEGER, REAL, STRING, BOOLEAN |

Os identificadores e literais são tratados como categorias de tokens produzidas pelo analisador léxico.

## P — Regras de produção

As regras de produção estão especificadas no arquivo [portugol.ebnf](portugol.ebnf), utilizando a notação EBNF.

Na formalização sintática, as regras de reconhecimento de identificadores e literais correspondem às respectivas categorias de tokens. A expansão das construções EBNF para BNF introduz símbolos não terminais auxiliares.

## S — Símbolo inicial

S = programa

## Classificação

A gramática sintática pertence ao Tipo 2 da hierarquia de Chomsky, correspondente às gramáticas livres de contexto.

A análise sintática é implementada por descida recursiva, enquanto o reconhecimento dos padrões léxicos é realizado por um analisador implementado manualmente.

## Convenções léxicas

- Identificadores utilizam letras ASCII, dígitos e sublinhado, sem começar por dígitos.
- Palavras reservadas não podem ser utilizadas como identificadores.
- A linguagem diferencia letras maiúsculas de minúsculas.
- Espaços em branco e comentários são ignorados entre tokens.
- Comentários de linha são iniciados por `//`.
- Literais reais utilizam ponto como separador decimal.
- Literais textuais são delimitados por aspas duplas.
- Operadores compostos possuem prioridade no reconhecimento léxico.
- Os comandos não utilizam ponto e vírgula como terminador.
- A estrutura de repetição implementada é o `enquanto`.