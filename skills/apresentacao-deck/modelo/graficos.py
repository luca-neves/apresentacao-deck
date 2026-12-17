"""Gráficos do deck em SVG desenhado no Python: abre sem internet, fica nítido em qualquer escala do palco e cada
rótulo fica onde foi posto (o apresentador não depende de dica no mouse). Cor vem do CSS (classes .serie, .foco,
.apagado, .st-*); aqui só a geometria. Números em pt-BR.

Copie para a pasta do deck. Gráfico que o deck precisar e não estiver aqui (colunas de dois anos lado a lado, linha
do tempo com mês parcial hachurado, colunas por dia): escreva no mesmo estilo, uma função pura que devolve <svg>, com
o valor escrito em cada barra ou ponto.
"""
from __future__ import annotations

from html import escape as E

MENOS = "−"
MESES_CURTOS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


# ------------------------------------------------------------------ números em pt-BR
def br(v: float, casas: int = 0) -> str:
    s = f"{abs(v):,.{casas}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    return (MENOS if v < 0 and round(abs(v), casas) > 0 else "") + s


def rs(v: float) -> str:
    """R$ curto: mi com 2 casas, mil com 1 casa."""
    if abs(v) >= 1e6:
        return f"R$ {br(v / 1e6, 2)} mi"
    if abs(v) >= 1e3:
        return f"R$ {br(v / 1e3, 1)} mil"
    return f"R$ {br(v, 0)}"


def pct(v: float | None, casas: int = 1) -> str:
    return "—" if v is None else f"{br(v * 100, casas)}%"


def var(a: float, b: float) -> str:
    """Variação de b para a, com sinal: +27% / −6%."""
    if not b:
        return "—"
    x = a / b - 1
    return ("+" if round(x * 100) > 0 else "") + f"{br(x * 100, 0)}%"


# ------------------------------------------------------------------ desenho
def _txt(x: float, y: float, texto: str, classe: str = "", ancora: str = "start") -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{classe}" text-anchor="{ancora}">{texto}</text>'


def _svg(w: int, h: int, corpo: str, classe: str = "") -> str:
    return (f'<svg class="graf {classe}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'xmlns="http://www.w3.org/2000/svg" role="img">{corpo}</svg>')


def colunas(rotulos: list[str], valores: list[float | None], w: int, h: int, *, fmt=br, foco: int | None = None,
            classes: list[str] | None = None, refs: list[tuple[float, str]] | None = None, rotulos_valor: str = "todos") -> str:
    """Colunas verticais com o valor em cima de cada uma.

    valores: None = sem dado (nada desenhado, rótulo "—"). foco: índice em destaque (cor cheia e número maior).
    classes: classe por coluna (ex.: st-verde pela meta); sem ela, .serie. refs: linhas tracejadas (valor, rótulo),
    ex. a meta. rotulos_valor: "todos" ou "foco" (só o destacado leva número).
    """
    topo_txt, base_txt = 34, 30
    altura_util = h - topo_txt - base_txt
    maximo = max([v for v in valores if v is not None] + [r for r, _ in (refs or [])] + [0]) or 1
    passo = w / max(len(valores), 1)
    larg = passo * 0.62
    partes = []
    for i, (rot, v) in enumerate(zip(rotulos, valores)):
        cx = passo * i + passo / 2
        eh_foco = i == foco
        partes.append(_txt(cx, h - 8, E(rot), "rot foco" if eh_foco else "rot", "middle"))
        if v is None:
            partes.append(_txt(cx, h - base_txt - 6, "—", "val", "middle"))
            continue
        alt = max(v / maximo * altura_util, 1.5) if v > 0 else 0
        y = h - base_txt - alt
        classe = (classes[i] if classes else "serie") + (" foco" if eh_foco or foco is None else "")
        partes.append(f'<rect x="{cx - larg / 2:.1f}" y="{y:.1f}" width="{larg:.1f}" height="{alt:.1f}" class="{classe}"/>')
        if rotulos_valor == "todos" or eh_foco:
            partes.append(_txt(cx, y - 8, fmt(v), "val foco" if eh_foco else "val", "middle"))
    partes.append(f'<line x1="0" x2="{w}" y1="{h - base_txt}" y2="{h - base_txt}" class="eixo"/>')
    for valor, rot in refs or []:
        y = h - base_txt - valor / maximo * altura_util
        partes.append(f'<line x1="0" x2="{w}" y1="{y:.1f}" y2="{y:.1f}" class="ref"/>')
        partes.append(_txt(w, y - 6, E(rot), "ref-txt", "end"))
    return _svg(w, h, "".join(partes))


def barra(valor: float, maximo: float, w: int, h: int, classe: str = "serie foco") -> str:
    """Barra horizontal para célula de tabela ou ranking (o número vai na célula ao lado)."""
    larg = max(valor / maximo * w, 1.5) if maximo and valor > 0 else 0
    return _svg(w, h, f'<rect x="0" y="0" width="{larg:.1f}" height="{h}" class="{classe}"/>')
