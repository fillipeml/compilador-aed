# MiniAED

MiniAED é um interpretador de comandos sobre inteiros. Requer Python 3.10 ou posterior e usa a biblioteca padrão. Execute os comandos abaixo na raiz do repositório.

No PowerShell, use `python` no lugar de `python3` nos comandos desta página.

```bash
python3 -m miniaed exemplos/calculo.cmp
```

```text
16
6
-4
```

Use `var nome = expressão;` para declarar, `nome = expressão;` para atribuir e `imprima expressão;` para escrever um inteiro por linha. Use `//` para comentários. As variáveis têm um escopo único e precisam ser declaradas antes de serem lidas ou receberem uma atribuição. A divisão inteira arredonda para baixo. Por exemplo, `-7 / 2` resulta em `-4`.

## Inspecionar as etapas

```bash
python3 -m miniaed --tokens exemplos/calculo.cmp
python3 -m miniaed --ast exemplos/calculo.cmp
printf 'imprima 2 + 3 * 4;\n' | python3 -m miniaed -
```

No PowerShell, o comando equivalente para a entrada padrão é

```powershell
'imprima 2 + 3 * 4;' | python -m miniaed -
```

`--tokens` encerra após a análise léxica. `--ast` encerra após a análise sintática. No modo padrão, o interpretador verifica todos os comandos antes da execução. Em caso de erro, o diagnóstico informa a etapa, a linha e a coluna e o processo retorna código 1.

```console
$ python3 -m miniaed exemplos/erro_sintatico.cmp
2:1: erro sintático: esperado ';', encontrado 'imprima'
```

A análise léxica continua após cada erro e informa todos os erros léxicos do arquivo, um por linha.

```console
$ python3 -m miniaed exemplos/erro_lexico.cmp
1:8: erro léxico: caractere inválido 'ç'
2:5: erro léxico: identificador inválido '2total': não pode começar com dígito
3:11: erro léxico: caractere inválido '@'
```

## Passos 1 e 2 da AED

`--passos` grava dois arquivos ao lado do fonte e encerra após a análise léxica. Para `teste.cmp`, o Passo 1 grava `teste1.cmp`, o fonte sem comentários, linhas vazias e espaços repetidos. O Passo 2 lê esse resultado e grava `teste2.cmp`, com os tokens de cada linha no formato `[classe,atributo]`, seguidos da tabela de identificadores. Os erros léxicos do Passo 2 aparecem na saída de diagnóstico com as linhas do arquivo do Passo 1.

```bash
python3 -m miniaed --passos exemplos/teste.cmp
```

```text
teste1.cmp                        teste2.cmp
var preco = 25;                   [var,] [id,1] [=,] [cte,25] [;,]
var quantidade = 4;               [var,] [id,2] [=,] [cte,4] [;,]
var total = preco * quantidade;   [var,] [id,3] [=,] [id,1] [*,] [id,2] [;,]
imprima total;                    [imprima,] [id,3] [;,]

                                  Tabela de identificadores
                                  1 preco
                                  2 quantidade
                                  3 total
```

O diretório [exemplos](exemplos/) inclui entradas com erros léxicos, sintáticos, semânticos e de execução. A linguagem está especificada em [gramatica.ebnf](gramatica.ebnf). O [relatório técnico](relatorio.pdf) explica a arquitetura e as decisões de implementação.

## Executar os testes

```bash
python3 -m unittest discover -s tests -v
```

## Gerar o relatório

O relatório técnico (`relatorio.pdf`, 5 páginas) é escrito em LaTeX com a classe abnTeX2. O texto está em `relatorio.tex` e as referências em `referencias.bib`.

```bash
pdflatex relatorio && bibtex relatorio && pdflatex relatorio && pdflatex relatorio
```

A pasta `relatorio_abnt/` guarda o mesmo relatório no formato completo da ABNT, com capa, folha de rosto, resumo e sumário. Para gerá-lo, rode os mesmos comandos dentro da pasta, trocando `relatorio` por `relatorio_abnt`.
