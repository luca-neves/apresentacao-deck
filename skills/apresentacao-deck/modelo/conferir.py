"""Conferência do deck por um caminho DIFERENTE do dados.py:

1. Números refeitos da fonte bruta sem o código do dados.py (aqui: módulo csv em vez de pandas; no deck real,
   openpyxl lendo o xlsx em vez do cache DuckDB, a API do sistema em vez do export...) contra base/numeros.csv.
2. O que está escrito no HTML (capa, título, tabela) contra a recontagem, com o mesmo arredondamento da tela.
3. Tela (conferir_tela.py): 1600×900 e 1920×1080, tela cheia, navegação, nada vazando; fotos em conferencia/.

Uso: python conferir.py            → APROVADO ou a lista do que falhou
     python conferir.py --defeito  → planta um erro em cada parte e TEM de reprovar
Depois do --defeito, rode a conferência normal de novo: ele regrava as fotos com os defeitos plantados.
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

from conferir_tela import conferir_tela
from graficos import br, pct, rs

PASTA = Path(__file__).resolve().parent
HTML = PASTA / "apresentacao-exemplo_2026-11.html"
ESPERADO = 4


def ler(caminho: Path, sep: str = ";") -> list[dict]:
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=sep))


def num(s: str) -> float:
    return float(s.replace(",", "."))


def recontar() -> dict[str, dict]:
    return {r["mes"]: {"pedidos": int(r["pedidos"]), "faturamento": num(r["faturamento"]), "cancelados": int(r["cancelados"])}
            for r in ler(PASTA / "exemplo.csv")}


def conferir_base(C: dict, defeito: bool) -> list[str]:
    erros = []
    for r in ler(PASTA / "base" / "numeros.csv"):
        fat = num(r["faturamento"]) + (100 if defeito and r["mes"] == "2026-11" else 0)
        if abs(fat - C[r["mes"]]["faturamento"]) > 0.005 or int(r["pedidos"]) != C[r["mes"]]["pedidos"]:
            erros.append(f"base {r['mes']}: faturamento {fat} × {C[r['mes']]['faturamento']} recontado")
    return erros


def paginas(html: str) -> list[str]:
    return re.findall(r'<section class="slide.*?</section>', html, re.S)


def conferir_html(C: dict, defeito: bool) -> list[str]:
    pgs = paginas(HTML.read_text(encoding="utf-8"))
    erros = [] if len(pgs) == ESPERADO else [f"{len(pgs)} slides no HTML (esperava {ESPERADO})"]
    nov = C["2026-11"]
    capa, fat, canc = pgs[0], pgs[1], pgs[2]
    if defeito:
        capa = capa.replace(rs(nov["faturamento"]), "R$ 999,9 mil", 1)
    # o mesmo número na capa e no slide dele
    for nome, pg in (("capa", capa), ("slide 2", fat)):
        if rs(nov["faturamento"]) not in pg:
            erros.append(f"{nome}: faturamento de novembro {rs(nov['faturamento'])} não aparece")
    # o título diz "maior mês do ano": a frase tem de continuar verdadeira
    if "o maior mês do ano" in fat and nov["faturamento"] < max(v["faturamento"] for v in C.values()):
        erros.append("slide 2: o título diz 'maior mês do ano' e não é")
    # tabela de cancelamento, linha a linha, com o arredondamento da tela
    for mes, v in list(C.items())[-6:]:
        taxa = pct(v["cancelados"] / (v["pedidos"] + v["cancelados"]))
        if not re.search(rf'<td class="n">{re.escape(br(v["cancelados"]))}</td>\s*<td class="n"><span class="chip [^"]+">{re.escape(taxa)}</span>', canc):
            erros.append(f"slide 3 {mes}: cancelados {br(v['cancelados'])} / {taxa} não batem com a tabela")
    return erros


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    defeito = "--defeito" in sys.argv
    C = recontar()
    erros = conferir_base(C, defeito) + conferir_html(C, defeito)
    erros += conferir_tela(HTML, PASTA / "conferencia", ESPERADO, defeito)
    if erros:
        print(f"REPROVADO ({len(erros)}):")
        for e in erros:
            print(" -", e)
        sys.exit(1)
    print("APROVADO")


if __name__ == "__main__":
    main()
