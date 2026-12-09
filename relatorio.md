---
lang: pt-BR
title-meta: MiniAED · Relatório técnico
papersize: a4
fontsize: 11pt
geometry:
  - top=23mm
  - bottom=23mm
  - left=25mm
  - right=25mm
mainfont: Latin Modern Roman
sansfont: Latin Modern Sans
monofont: Latin Modern Mono
linestretch: 1.13
toc: false
header-includes: |
  \usepackage{xcolor}
  \usepackage{fancyhdr}
  \definecolor{AEDNavy}{HTML}{15334D}
  \pagestyle{fancy}
  \fancyhf{}
  \fancyhead[L]{\sffamily\small\color{AEDNavy}MiniAED}
  \fancyhead[R]{\sffamily\small\color{AEDNavy}Relatório técnico}
  \fancyfoot[R]{\sffamily\small\color{AEDNavy}\thepage}
  \setlength{\headheight}{14pt}
  \renewcommand{\headrulewidth}{0.4pt}
  \setlength{\parindent}{0pt}
---

```{=latex}
{\color{AEDNavy}\sffamily\bfseries\fontsize{30}{35}\selectfont MiniAED\par}
\smallskip
{\color{AEDNavy}\sffamily\large Interpretador de uma linguagem imperativa de inteiros\par}
\medskip
{\small Pontifícia Universidade Católica de Goiás · Escola Politécnica e de Artes\par
CMP1076 Compiladores · Prof. Esp. Thalles Bruno Santos\par
Integrantes: Fillipe Monteiro Loose, Giovana Aguiar Verzeloni, Guilherme Facchini,
Leonardo Felipe Roncolato e Melissa Gonzaga de Siqueira\par
Goiânia, dezembro de 2026\par}
\medskip
```

# Linguagem proposta

MiniAED é uma linguagem textual para escrever cálculos sequenciais com variáveis. O projeto aplica análise léxica, análise sintática e verificação semântica a um conjunto de comandos pequeno o bastante para acompanhar manualmente a passagem do programa-fonte até a saída. A implementação usa Python e a biblioteca padrão.

Cada comando termina com ponto e vírgula. O programa pode conter zero ou mais comandos, distribuídos livremente entre linhas.

| Forma | Efeito |
|:--|:--|
| `var nome = expressão;` | Declara uma variável e atribui seu valor inicial. |
| `nome = expressão;` | Atualiza o valor de uma variável já declarada. |
| `imprima expressão;` | Avalia a expressão e escreve o inteiro em uma linha da saída. |

As expressões admitem literais inteiros, referências a variáveis, agrupamento por parênteses, menos unário e os operadores binários `+`, `-`, `*` e `/`. A precedência, da maior para a menor, é agrupamento, menos unário, multiplicação e divisão, soma e subtração. Os operadores binários de mesma precedência se associam à esquerda. Em `10 - 3 - 2`, a primeira subtração produz `7` e a segunda produz `5`.

A divisão inteira arredonda o quociente para baixo. Assim, `7 / 2` produz `3` e `-7 / 2` produz `-4`. A divisão por zero gera um erro durante a avaliação da expressão. O estado do programa consiste em um único escopo de variáveis inteiras.

## Convenções léxicas

| Categoria | Reconhecimento |
|:--|:--|
| Identificador | `[A-Za-z_][A-Za-z0-9_]*` |
| Literal inteiro | `[0-9]+` |
| Palavras reservadas | `var` e `imprima` |
| Símbolos | `=`, `;`, `(`, `)`, `+`, `-`, `*` e `/` |
| Fim da entrada | Marcador inserido pelo analisador léxico. |

Os nomes diferenciam letras maiúsculas e minúsculas. Espaços em branco e comentários de `//` até o fim da linha são ignorados. O analisador reconhece `//` antes do operador de divisão `/`. O sinal em `-7` é um token separado do literal `7`, o que permite aplicar a mesma regra sintática em `-7`, `-x` e `-(1 + 2)`.

A extensão `.cmp` e o início de comentário `//` seguem os exemplos das aulas 06 e 07. O conjunto de comandos e as regras de avaliação são escolhas desta proposta.

# Arquitetura e decisões de implementação

O fluxo de execução parte do texto-fonte, passa pela sequência de tokens e pela árvore sintática abstrata (AST), verifica a ordem das declarações e avalia os comandos. A divisão em etapas permite inspecionar a informação produzida em cada ponto e localizar o primeiro erro na fase em que ele é detectado.

## Análise léxica

O analisador aplica uma expressão regular com alternativas nomeadas a partir da posição atual no texto. Cada token registra sua categoria, seu lexema e sua posição inicial em linha e coluna. Identificadores são reconhecidos por inteiro antes de comparar seu lexema com palavras reservadas. Por exemplo, `variavel` é um identificador único, embora comece com as letras de `var`. Um caractere que nenhuma alternativa reconhece é um caractere inválido. Dígitos seguidos de letra, como `2abc`, formam um identificador inválido, conforme a classificação de `9valor` na Aula 03. Nos dois casos o analisador registra o erro, avança e continua a leitura, de modo que um único diagnóstico lista todos os erros léxicos do arquivo.

A opção `--passos` reproduz os Passos 1 e 2 da AED apresentados nas aulas 06 e 07. O Passo 1 grava o fonte sem comentários, linhas vazias e espaços repetidos, e `teste.cmp` gera `teste1.cmp`. O Passo 2 analisa esse arquivo e grava `teste2.cmp`, com os tokens de cada linha na representação `[classe,atributo]` da Aula 06. Palavras reservadas e símbolos não têm atributo, `[id,n]` aponta para o n-ésimo nome da tabela de identificadores e `[cte,valor]` guarda o valor da constante.

## Análise sintática

A gramática completa em EBNF está no arquivo `gramatica.ebnf`. O analisador implementa descida recursiva preditiva com um token de antecipação. Os conjuntos FIRST das alternativas de comando são disjuntos. Declarações começam com `var`, atribuições com um identificador e impressões com `imprima`. Dentro das expressões, as operações são distribuídas em níveis. A soma consome termos, a multiplicação consome expressões unárias e os parênteses reabrem o reconhecimento de uma expressão completa. A repetição no nível aditivo começa com `+` ou `-` e o nível pode terminar antes de `;` ou `)`. Essa distinção permite decidir com um token se a expressão deve continuar.

As repetições dos operadores binários substituem a recursão à esquerda. A cada operador, o analisador cria um nó cuja ramificação esquerda contém o resultado sintático já acumulado. Isso preserva a associatividade à esquerda em sequências como `10 - 3 - 2`. A AST distingue declarações, atribuições e impressões. Nas expressões, ela registra literais, referências e operações. Os parênteses determinam a estrutura da árvore durante o reconhecimento.

## Verificação semântica

A verificação percorre os comandos na ordem do texto e mantém uma tabela dos nomes já declarados. Ela exige uma declaração anterior para toda leitura e para todo destino de atribuição. Também rejeita a repetição de uma declaração. O inicializador é verificado antes da inclusão de seu nome, então `var x = x + 1;` falha quando tenta ler `x`. A execução começa depois que todo o programa passa pela verificação semântica.

## Execução

O interpretador mantém os valores das variáveis em um dicionário. Cada expressão é percorrida em pós-ordem. A pilha de avaliação acumula os valores dos operandos, da esquerda para a direita, e a operação substitui esses valores pelo resultado. Cada comando grava o resultado no ambiente ou o apresenta na saída. O token do operador identifica a posição do erro se o divisor avaliado for zero.

# Exemplos de execução

Abra um terminal na raiz do projeto e execute o exemplo com Python 3. O arquivo-fonte é lido em UTF-8.

```sh
python3 -m miniaed exemplos/calculo.cmp
```

## Cálculo com variáveis

Conteúdo de `exemplos/calculo.cmp`

```text
// Declaração, precedência, atribuição e divisão inteira
var base = 10;
var total = base + 2 * 3;
imprima total;
total = (total - 4) / 2;
imprima total;
imprima -7 / 2;
```

Saída

```text
16
6
-4
```

A expressão inicial de `total` é agrupada como `base + (2 * 3)`. Na atribuição seguinte, os parênteses dão prioridade à subtração. O valor de `total` muda de `16` para `6`. A última impressão mostra a regra de arredondamento para um quociente negativo.

```{=latex}
\newpage
```

## Rastreamento da segunda declaração

| Etapa | Resultado relevante |
|:---|:---------------|
| Léxica | `var`, `total`, `=`, `base`, `+`, `2`, `*`, `3`, `;`. |
| Sintática | Declaração de `total` com uma soma. O operando direito da soma é a multiplicação. |
| Semântica | A referência a `base` é válida porque o nome foi declarado na linha anterior. |
| Execução | A multiplicação produz `6`. A soma produz `16`, que é associado a `total`. |

Um teste manual curto pode usar `imprima 10 - 3 - 2;` e `imprima 10 - (3 - 2);` no mesmo arquivo. As saídas esperadas são `5` e `9`, respectivamente. O par de entradas verifica tanto a regra de associatividade quanto a capacidade de alterar a ordem de avaliação com parênteses.

Execute `python3 -m miniaed --tokens exemplos/calculo.cmp` e procure os tokens da segunda declaração na linha 3.

## Passos 1 e 2

O comando `python3 -m miniaed --passos exemplos/teste.cmp` grava `teste1.cmp` e `teste2.cmp` ao lado do arquivo de entrada. Ele não executa o programa.

```text
teste.cmp                     teste1.cmp
// Passos 1 e 2 da AED: ...   var preco = 25;
var   preco = 25;             var quantidade = 4;
var quantidade   =   4;       var total = preco * quantidade;
                              imprima total;
// total da compra
var total = preco * quantidade;
imprima     total; // 100
```

```text
teste2.cmp
[var,] [id,1] [=,] [cte,25] [;,]
[var,] [id,2] [=,] [cte,4] [;,]
[var,] [id,3] [=,] [id,1] [*,] [id,2] [;,]
[imprima,] [id,3] [;,]

Tabela de identificadores
1 preco
2 quantidade
3 total
```

A linha *n* de `teste2.cmp` contém os tokens da linha *n* de `teste1.cmp`. Erros léxicos no Passo 2 usam a numeração de linhas de `teste1.cmp`.

# Diagnósticos e aprendizados

Os diagnósticos indicam a fase, a linha e a coluna, contadas a partir de 1. A interface de linha de comando envia os erros para `stderr` e encerra com código `1`.

**Erro léxico.** O arquivo `exemplos/erro_lexico.cmp` tem um erro léxico em cada linha: o `ç` de `preço`, o identificador `2total` e o caractere `@`. O analisador informa os três antes de encerrar.

```text
1:8: erro léxico: caractere inválido 'ç'
2:5: erro léxico: identificador inválido '2total': não pode começar com dígito
3:11: erro léxico: caractere inválido '@'
```

**Erro sintático.** Para `var x = 1` na primeira linha seguida de `imprima x;` na segunda, o analisador encontra `imprima` onde esperava o delimitador do primeiro comando.

```text
2:1: erro sintático: esperado ';', encontrado 'imprima'
```

**Erro semântico.** O comando `imprima x;` tem forma válida. Sua execução depende de uma declaração anterior para `x`.

```text
1:9: erro semântico: variável 'x' não declarada
```

**Erro de execução.** A expressão em `imprima 8 / (3 - 3);` passa pelo reconhecimento sintático e pela verificação dos nomes. A avaliação do divisor produz zero.

```text
1:11: erro de execução: divisão por zero
```

## Dificuldades e aprendizados do projeto

Conciliar uma gramática preditiva com a associatividade à esquerda exige cuidar tanto do reconhecimento quanto da montagem da AST. Uma sequência de operadores de mesma precedência é reconhecida em um laço, mas o resultado depende de como cada nó é agregado à esquerda. O caso `10 - 3 - 2` torna essa decisão observável na saída.

Continuar a leitura depois de um erro léxico exige decidir quanto texto descartar. Um caractere inválido descarta só ele mesmo. Em `2abc`, a sequência inteira é descartada, para que as letras restantes não gerem erros em cascata.

Também é importante separar a estrutura de uma expressão da validade de seus nomes e valores. A árvore de `imprima x;` representa um comando completo, embora a tabela de nomes possa rejeitar `x`. Em `8 / (3 - 3)`, o problema aparece quando o divisor é avaliado. Carregar as posições dos tokens até essas fases permite localizar os quatro tipos de erro com a mesma convenção.

## Referências da disciplina

- Aulas 03 e 04, *Análise Léxica* e *Analisador Léxico*. Reconhecimento, maior extensão do lexema e classificação de erros léxicos.
- Aulas 06 e 07, *Analisador Sintático* e *Analisador Sintático e GLC*. Passos 1 e 2 da AED, representação dos tokens e tabela de identificadores.
- Aula 09, *Análise Sintática Preditiva LL(1)*. Escolha de produção com um token de antecipação.
- AHO, A. V. et al. *Compiladores: princípios, técnicas e ferramentas*. 2. ed. São Paulo, Pearson Addison-Wesley, 2008. Capítulos 3 e 4.
