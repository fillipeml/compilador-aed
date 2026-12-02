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

O diretório [exemplos](exemplos/) inclui entradas com erros léxicos, sintáticos, semânticos e de execução. A linguagem está especificada em [gramatica.ebnf](gramatica.ebnf). O [relatório técnico](relatorio.pdf) explica a arquitetura e as decisões de implementação.

## Executar os testes

```bash
python3 -m unittest discover -s tests -v
```
