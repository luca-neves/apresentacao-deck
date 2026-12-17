"""Gera o deck: um HTML só, palco 1600×900, tela cheia (F), paginado. Roda: python apresentacao.py

EXEMPLO do modelo com 4 slides (capa, um gráfico com destaques, uma tabela, encerramento com as fontes). No deck de
verdade, cada slide é uma função que recebe R (dados.calcular) e devolve o HTML do slide; `montar` define a ordem.
"""
from __future__ import annotations

import sys
from pathlib import Path

import dados
from deck import CSS_BASE, TOKENS_PADRAO, fonte_face, kpi, montar_html, slide
from graficos import MESES_CURTOS, br, colunas, pct, rs, var

PASTA = Path(__file__).resolve().parent
TITULO = "Loja Exemplo · resultados de novembro de 2026"
RODAPE = "Loja Exemplo · Diretoria"
MAX_SLIDES = 4                 # o limite combinado com quem pediu; numerar() falha se passar
FONTES = PASTA / "fontes"
FONTE_DADO = "Fonte: exemplo.csv (dados fictícios do modelo). Mês fechado: novembro de 2026."

# Paleta e fontes do ASSUNTO (não a neutra do modelo). Marca da empresa, se houver, sai do guia dela.
TOKENS = TOKENS_PADRAO


def mes_txt(m: str) -> str:
    return f"{MESES_CURTOS[int(m[5:]) - 1]}/{m[2:4]}"


def capa(R: dict) -> str:
    f, a = R["foco"], R["anterior"]
    return f'''<section class="slide escuro capa">
<div class="topo"><span>Loja Exemplo</span><span>Diretoria</span></div>
<div style="margin-top:150px"><h1>Novembro<span>Resultados do mês · janeiro a novembro de 2026</span></h1></div>
<div class="kpis" style="--n:3;margin-top:auto">
{kpi(rs(f["faturamento"]), "Faturamento em novembro", [f"outubro: <b>{rs(a['faturamento'])}</b> ({var(f['faturamento'], a['faturamento'])})"], d=1)}
{kpi(br(f["pedidos"]), "Pedidos", [f"outubro: <b>{br(a['pedidos'])}</b>"], d=2)}
{kpi(rs(R["ano_faturamento"]), "Faturamento jan–nov", [f"<b>{br(R['ano_pedidos'])}</b> pedidos"], d=3)}
</div></section>'''


def faturamento(R: dict) -> str:
    m = R["meses"]
    foco = len(m) - 1
    graf = colunas([mes_txt(x) for x in m.mes], [v / 1e3 for v in m.faturamento], 900, 520,
                   fmt=lambda v: br(v, 0), foco=foco, rotulos_valor="todos")
    f, a = R["foco"], R["anterior"]
    corpo = f'''<div style="display:grid;grid-template-columns:900px 1fr;gap:64px;align-items:start">
<div class="anim"><div class="graf-tit">Faturamento por mês, R$ mil</div>{graf}</div>
<div style="display:flex;flex-direction:column;gap:36px">
{kpi(rs(f["faturamento"]), "Novembro", [f"{var(f['faturamento'], a['faturamento'])} sobre outubro"], "destaque", 1)}
{kpi(rs(f["ticket"]), "Ticket médio", [f"outubro: <b>{rs(a['ticket'])}</b>"], d=2)}
</div></div>'''
    return slide("Faturamento", f"Novembro fechou em {rs(f['faturamento'])}, o maior mês do ano", corpo, FONTE_DADO, RODAPE)


def cancelamento(R: dict) -> str:
    linhas = "".join(
        f'<tr><td>{mes_txt(r.mes)}</td><td class="n">{br(r.pedidos)}</td><td class="n">{br(r.cancelados)}</td>'
        f'<td class="n"><span class="chip {"st-verde" if round(r.cancelamento, 3) <= 0.03 else "st-vermelho"}">{pct(r.cancelamento)}</span></td></tr>'
        for r in R["meses"].tail(6).itertuples())
    ult = R["meses"].tail(6)
    acima = int((ult.cancelamento.round(3) > 0.03).sum())
    f = R["foco"]
    corpo = f'''<div style="display:grid;grid-template-columns:960px 1fr;gap:64px;align-items:start">
<table class="tab tab-grande anim"><thead><tr><th>Mês</th><th class="n">Pedidos</th>
<th class="n">Cancelados</th><th class="n">Cancelamento · meta 3%</th></tr></thead><tbody>{linhas}</tbody></table>
<div style="display:flex;flex-direction:column;gap:36px">
{kpi(pct(f["cancelamento"]), "Cancelamento em novembro", [f"<b>{br(f['cancelados'])}</b> cancelados em {br(f['pedidos'] + f['cancelados'])} pedidos"], "st-verde" if round(f["cancelamento"], 3) <= 0.03 else "st-vermelho", 1)}
{kpi(f"{acima} de 6", "Meses acima da meta", ["jun a nov de 2026"], d=2)}
</div></div>'''
    situacao = "dentro da" if round(f["cancelamento"], 3) <= 0.03 else "acima da"   # o título segue o número
    return slide("Cancelamento", f"Novembro {situacao} meta de 3%; {acima} dos últimos 6 meses passaram dela", corpo,
                 FONTE_DADO + " Cancelamento = cancelados ÷ (pedidos + cancelados).", RODAPE)


def encerramento(R: dict) -> str:
    return f'''<section class="slide escuro fim">
<div style="margin-top:120px"><h1>Obrigado<span>Perguntas e próximos passos</span></h1></div>
<div style="margin-top:auto"><div class="kpi-rot" style="margin-bottom:16px">De onde vêm os números</div>
<div class="fontes" style="--n:2">
<div class="fonte-bloco"><b>Faturamento e pedidos</b><p>exemplo.csv, uma linha por mês; novembro fechado.</p></div>
<div class="fonte-bloco"><b>Cancelamento</b><p>Cancelados ÷ (pedidos + cancelados), mesma planilha.</p></div>
</div></div></section>'''


def montar(R: dict) -> list[str]:
    return [capa(R), faturamento(R), cancelamento(R), encerramento(R)]


def gerar_html(R: dict) -> str:
    css = fonte_face("Archivo", FONTES / "Archivo-variavel.woff2") + TOKENS + CSS_BASE
    return montar_html(TITULO, montar(R), css, MAX_SLIDES)


def main() -> Path:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    R = dados.calcular()
    dados.gravar_base(R)
    destino = PASTA / f"apresentacao-exemplo_{dados.MES_FOCO}.html"
    destino.write_text(gerar_html(R), encoding="utf-8", newline="\n")
    print(f"Gravado: {destino} ({destino.stat().st_size / 1e3:.0f} KB)")
    return destino


if __name__ == "__main__":
    main()
