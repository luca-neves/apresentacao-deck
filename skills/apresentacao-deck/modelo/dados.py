"""Números do deck: lê a fonte bruta e devolve um dicionário com tudo o que os slides mostram. Nada de HTML aqui.

EXEMPLO do modelo (lê exemplo.csv, dados fictícios). No deck de verdade, troque `calcular()` pela leitura da fonte
oficial do assunto (banco, cache DuckDB, export do sistema...) e grave em base/ a tabela que o conferir.py compara.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

PASTA = Path(__file__).resolve().parent
FONTE = PASTA / "exemplo.csv"
MES_FOCO = "2026-11"          # mês fechado em destaque; mês em andamento fica fora ou marcado "em andamento"


def calcular() -> dict:
    df = pd.read_csv(FONTE, sep=";", decimal=",", dtype={"mes": str})
    df["ticket"] = df.faturamento / df.pedidos
    df["cancelamento"] = df.cancelados / (df.pedidos + df.cancelados)
    foco = df[df.mes == MES_FOCO].iloc[0]
    anterior = df[df.mes < MES_FOCO].iloc[-1]
    return {"meses": df, "foco": foco.to_dict(), "anterior": anterior.to_dict(),
            "ano_faturamento": float(df.faturamento.sum()), "ano_pedidos": int(df.pedidos.sum())}


def gravar_base(R: dict) -> Path:
    """Tabela que sustenta os números da tela; o conferir.py a refaz por outro caminho."""
    (PASTA / "base").mkdir(exist_ok=True)
    destino = PASTA / "base" / "numeros.csv"
    R["meses"].to_csv(destino, sep=";", decimal=",", index=False, encoding="utf-8-sig")
    return destino
