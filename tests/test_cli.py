import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class InterpretadorTest(unittest.TestCase):
    def executar(self, fonte: str | Path, *opcoes):
        if isinstance(fonte, Path):
            caminho, entrada = str(fonte), None
        else:
            caminho, entrada = "-", fonte

        return subprocess.run(
            [sys.executable, "-m", "miniaed", *opcoes, caminho],
            cwd=PROJECT_ROOT,
            input=entrada,
            capture_output=True,
            # O subprocesso também precisa escrever em UTF-8 quando usa pipes.
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            encoding="utf-8",
            timeout=10,
        )

    def verificar_erro(self, resultado, local, fase):
        self.assertEqual(resultado.returncode, 1, resultado.stderr)
        self.assertEqual(resultado.stdout, "")
        self.assertTrue(
            resultado.stderr.startswith(f"{local}: erro {fase}: "),
            resultado.stderr,
        )

    def executar_passos(self, fonte: str):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "teste.cmp"
            caminho.write_text(fonte, encoding="utf-8")
            resultado = self.executar(caminho, "--passos")
            passo1 = (Path(diretorio) / "teste1.cmp").read_text(encoding="utf-8")
            passo2 = (Path(diretorio) / "teste2.cmp").read_text(encoding="utf-8")
        return resultado, passo1, passo2

    def test_le_arquivo_utf8_e_executa_atribuicao(self):
        fonte = (
            "// Variáveis com nomes distintos\n"
            "var Total = 7; var total = 2;\n"
            "total = Total - total;\n"
            "imprima total; imprima Total;\n"
        )
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "programa.cmp"
            caminho.write_text(fonte, encoding="utf-8")
            resultado = self.executar(caminho)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(resultado.stdout, "5\n7\n")
        self.assertEqual(resultado.stderr, "")

    def test_aceita_utf8_com_bom(self):
        with tempfile.TemporaryDirectory() as diretorio:
            caminho = Path(diretorio) / "programa.cmp"
            caminho.write_text("imprima 1;\n", encoding="utf-8-sig")
            resultado = self.executar(caminho)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(resultado.stdout, "1\n")

    def test_precedencia_associatividade_e_divisao_inteira(self):
        resultado = self.executar(
            "imprima 2 + 3 * 4;\n"
            "imprima (2 + 3) * 4;\n"
            "imprima 19 - 8 - 2;\n"
            "imprima 48 / 4 / 3; // divisão em sequência\n"
            "imprima --3 * -2;\n"
            "imprima -7 / 2;\n"
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(resultado.stdout, "14\n20\n9\n4\n-6\n-4\n")
        self.assertEqual(resultado.stderr, "")

    def test_programa_sem_comandos(self):
        resultado = self.executar("  // comentário sem quebra de linha")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(resultado.stdout, "")
        self.assertEqual(resultado.stderr, "")

    def test_indica_posicao_do_caractere_invalido(self):
        resultado = self.executar("// comentário\nimprima @;\n")
        self.verificar_erro(resultado, "2:9", "léxico")

    def test_identificador_iniciado_por_digito_e_erro_lexico(self):
        resultado = self.executar("var x = 2abc;\n")
        self.verificar_erro(resultado, "1:9", "léxico")
        self.assertIn("'2abc'", resultado.stderr)

    def test_lista_todos_os_erros_lexicos(self):
        resultado = self.executar("var a$ = 1;\nvar 9b = 2;\nimprima a õ;\n")
        self.assertEqual(resultado.returncode, 1, resultado.stderr)
        self.assertEqual(resultado.stdout, "")
        linhas = resultado.stderr.splitlines()
        self.assertEqual(
            [linha.split(": ")[0] for linha in linhas], ["1:6", "2:5", "3:11"]
        )
        for linha in linhas:
            self.assertIn(": erro léxico: ", linha)

    def test_indica_posicao_do_token_inesperado(self):
        resultado = self.executar("var x = 1\nimprima x;\n")
        self.verificar_erro(resultado, "2:1", "sintático")

    def test_analisa_programa_inteiro_antes_de_executar(self):
        resultado = self.executar("imprima 7;\nimprima ausente;\n")
        self.verificar_erro(resultado, "2:9", "semântico")

    def test_exige_declaracao_anterior_e_unica(self):
        casos = (
            ("x = 1;\nvar x = 2;\n", "1:1"),
            ("var x = x + 1;\n", "1:9"),
            ("var x = 1;\nvar x = 2;\n", "2:5"),
        )
        for fonte, local in casos:
            with self.subTest(fonte=fonte):
                self.verificar_erro(self.executar(fonte), local, "semântico")

    def test_divisao_por_zero_e_erro_de_execucao(self):
        resultado = self.executar("imprima 1 / 0;\n")
        self.assertEqual(resultado.returncode, 1, resultado.stderr)
        self.assertEqual(resultado.stdout, "")
        self.assertRegex(resultado.stderr, r"^1:\d+: erro de execução: ")

    def test_opcao_tokens_para_apos_a_analise_lexica(self):
        resultado = self.executar("var 42", "--tokens")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("INT", resultado.stdout)
        self.assertIn("EOF", resultado.stdout)

    def test_opcao_ast_para_apos_a_analise_sintatica(self):
        resultado = self.executar("imprima ausente;\n", "--ast")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("ausente", resultado.stdout)

    def test_passos_gravam_fonte_limpo_e_lista_de_tokens(self):
        resultado, passo1, passo2 = self.executar_passos(
            "// comentário\nvar   x = 10;\n\nimprima x * 2; // fim\n"
        )
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(passo1, "var x = 10;\nimprima x * 2;\n")
        self.assertEqual(
            passo2,
            "[var,] [id,1] [=,] [cte,10] [;,]\n"
            "[imprima,] [id,1] [*,] [cte,2] [;,]\n"
            "\n"
            "Tabela de identificadores\n"
            "1 x\n",
        )

    def test_passo_2_indica_erros_pelas_linhas_do_passo_1(self):
        resultado, passo1, passo2 = self.executar_passos(
            "// comentário\n\nvar x = 1;\nimprima x$;\n"
        )
        self.assertEqual(resultado.returncode, 1, resultado.stderr)
        self.assertTrue(
            resultado.stderr.startswith("2:10: erro léxico: "), resultado.stderr
        )
        self.assertEqual(passo1, "var x = 1;\nimprima x$;\n")
        self.assertIn("[imprima,] [id,1] [;,]", passo2)

    def test_passo_2_mantem_linhas_que_so_tem_erros(self):
        #   não é espaço da linguagem: o Passo 1 o mantém e o Passo 2 o acusa.
        resultado, passo1, passo2 = self.executar_passos("var a = 1;\n \n$\n")
        self.assertEqual(resultado.returncode, 1, resultado.stderr)
        self.assertEqual(
            [linha.split(": ")[0] for linha in resultado.stderr.splitlines()],
            ["2:1", "3:1"],
        )
        self.assertEqual(passo1, "var a = 1;\n \n$\n")
        self.assertEqual(
            passo2,
            "[var,] [id,1] [=,] [cte,1] [;,]\n"
            "\n"
            "\n"
            "\n"
            "Tabela de identificadores\n"
            "1 a\n",
        )

    def test_passos_exigem_arquivo(self):
        resultado = self.executar("imprima 1;\n", "--passos")
        self.assertEqual(resultado.returncode, 2)
        self.assertIn("--passos requer um arquivo-fonte", resultado.stderr)
