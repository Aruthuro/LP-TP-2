"""Testes para a Parte II: meu_fire.py"""
import unittest
import sys
import os
import tempfile
import importlib.util


class TestMeuFire(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        spec = importlib.util.spec_from_file_location(
            "meu_fire", os.path.join(os.path.dirname(os.path.abspath(__file__)), "meu_fire.py")
        )
        cls.meu_fire = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.meu_fire)

    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp()
        self.modulo_path = os.path.join(self.tmp_dir, "test_mod.py")
        with open(self.modulo_path, "w", encoding="utf-8") as f:
            f.write('"""Modulo de teste."""\n\n')
            f.write('def ola(nome: str, saudacao="Oi"):\n')
            f.write('    """Exibe saudacao.\n\n')
            f.write('    Args:\n')
            f.write('        nome: Nome da pessoa.\n')
            f.write('        saudacao: Saudacao.\n')
            f.write('    """\n')
            f.write('    return f"{saudacao}, {nome}!"\n\n')
            f.write('def soma(a: int, b: int = 0) -> int:\n')
            f.write('    """Retorna a soma.\n\n')
            f.write('    Args:\n')
            f.write('        a: Primeiro numero.\n')
            f.write('        b: Segundo numero.\n')
            f.write('    """\n')
            f.write('    return a + b\n\n')
            f.write('def ativo(debug: bool = False):\n')
            f.write('    """Controla debug."""\n')
            f.write('    return "debug" if debug else "normal"\n')

    def test_carregar_modulo_existente(self):
        modulo = self.meu_fire.carregar_modulo(self.modulo_path)
        self.assertIsNotNone(modulo)

    def test_carregar_modulo_inexistente(self):
        with self.assertRaises(SystemExit):
            self.meu_fire.carregar_modulo("/nao/existe.py")

    def test_extrair_docstring_func(self):
        modulo = self.meu_fire.carregar_modulo(self.modulo_path)
        desc, params = self.meu_fire.extrair_docstring_func(modulo.ola)
        self.assertIn("saudacao", desc.lower())

    def test_parsear_valor_int(self):
        result = self.meu_fire.parsear_valor("42", int, "x")
        self.assertEqual(result, 42)

    def test_parsear_valor_float(self):
        result = self.meu_fire.parsear_valor("3.14", float, "x")
        self.assertEqual(result, 3.14)

    def test_parsear_valor_bool_true(self):
        for val in ("true", "True", "yes", "1"):
            result = self.meu_fire.parsear_valor(val, bool, "x")
            self.assertTrue(result)

    def test_parsear_valor_bool_false(self):
        for val in ("false", "False", "no", "0"):
            result = self.meu_fire.parsear_valor(val, bool, "x")
            self.assertFalse(result)

    def test_parsear_valor_str(self):
        result = self.meu_fire.parsear_valor("hello", str, "x")
        self.assertEqual(result, "hello")

    def test_parsear_valor_invalido(self):
        with self.assertRaises(SystemExit):
            self.meu_fire.parsear_valor("abc", int, "x")

    def test_extrair_docstring_sem_args(self):
        modulo = self.meu_fire.carregar_modulo(self.modulo_path)
        desc, params = self.meu_fire.extrair_docstring_func(modulo.ativo)
        self.assertIn("debug", desc.lower())

    def test_nome_tipo_int(self):
        self.assertEqual(self.meu_fire.nome_tipo(int), "int")


if __name__ == "__main__":
    unittest.main()
