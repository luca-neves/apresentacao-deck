"""Roda a semente do deck de ponta a ponta: gera, aprova, e reprova quando os defeitos são plantados.

Precisa de pandas, playwright e do Google Chrome instalado (a régua de tela usa channel="chrome").
Rodar da raiz do repositório:  python -m unittest discover -s testes -v
"""
import subprocess
import sys
import unittest
from pathlib import Path

MODELO = Path(__file__).resolve().parents[1] / "skills" / "apresentacao-deck" / "modelo"


def rodar(*args):
    r = subprocess.run([sys.executable, "-X", "utf8", *args], cwd=MODELO, capture_output=True, text=True,
                       encoding="utf-8", timeout=600)
    return r.returncode, r.stdout + r.stderr


class TestModelo(unittest.TestCase):
    def test_gera_aprova_e_reprova_com_defeito(self):
        codigo, saida = rodar("apresentacao.py")
        self.assertEqual(codigo, 0, saida)
        self.assertTrue((MODELO / "apresentacao-exemplo_2026-11.html").exists())

        codigo, saida = rodar("conferir.py")
        self.assertEqual(codigo, 0, saida)
        self.assertIn("APROVADO", saida)

        codigo, saida = rodar("conferir.py", "--defeito")
        self.assertEqual(codigo, 1, saida)
        for parte in ("base 2026-11", "capa:", "1600×900", "1920×1080"):
            self.assertIn(parte, saida)   # cada defeito plantado é pego pela sua parte da conferência

        codigo, saida = rodar("conferir.py")   # regrava as fotos sem os defeitos
        self.assertEqual(codigo, 0, saida)
        self.assertEqual(len(list((MODELO / "conferencia").glob("pagina-*.png"))), 8)


if __name__ == "__main__":
    unittest.main()
