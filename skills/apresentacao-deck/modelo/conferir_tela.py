"""Conferência de tela do deck, no Chrome sem janela (Playwright, channel="chrome"), em 1600×900 e 1920×1080:

- número de slides igual ao combinado;
- F liga e desliga a tela cheia; seta → leva ao slide seguinte (#N na URL);
- em cada slide: texto fora do palco, texto cortado (overflow hidden / reticências), elemento do corpo passando do
  rodapé, rótulos de gráfico SVG um por cima do outro;
- fila de logos (.logos .logo), se houver: todas carregadas, centro na mesma linha (até 1 px), sem se encostar;
- foto de cada slide nos dois tamanhos em `fotos/` (pagina-NN.png e pagina-NN-1920.png), para OLHAR antes de entregar.

Copie para a pasta do deck e chame de dentro do conferir.py do deck:
    from conferir_tela import conferir_tela
    erros += conferir_tela(HTML, PASTA / "conferencia", esperado=10, defeito=defeito, extra=minha_checagem)
extra(pg, n, w, h, defeito) -> list[str]: checagem de tela própria do deck, rodada em cada slide com ele aberto.
Com defeito=True planta texto vazando no slide 2 e desloca um logo: a conferência TEM de reprovar.
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable

MEDIR = r"""(n) => {
  const s = document.querySelectorAll('.slide')[n-1];
  const sb = document.getElementById('palco').getBoundingClientRect();
  const out = [];
  const pe = s.querySelector(':scope > footer'), corpo = s.querySelector(':scope > .corpo');
  // régua = o palco: o slide pode alargar com texto sem quebra e esconder o vazamento.
  // Margem lateral = o padding do slide (80 px no palco): texto dentro do palco mas colado na borda também reprova.
  // Folga de 24 px: rótulo de gráfico que avança um pouco na margem passa; número grande colado na borda, não.
  const esc = sb.width / 1600, cs0 = getComputedStyle(s), folga = 24 * esc;
  const mE = sb.left + parseFloat(cs0.paddingLeft) * esc - folga, mD = sb.right - parseFloat(cs0.paddingRight) * esc + folga;
  const tw = document.createTreeWalker(s, NodeFilter.SHOW_TEXT), rg = document.createRange();
  while (tw.nextNode()) {
    const no = tw.currentNode;
    if (!no.textContent.trim()) continue;
    rg.selectNodeContents(no);
    for (const b of rg.getClientRects()) {
      if (b.left < sb.left - 1 || b.right > sb.right + 1 || b.top < sb.top - 1 || b.bottom > sb.bottom + 1)
        out.push('texto fora da página: ' + no.textContent.trim().slice(0, 40));
      else if (b.left < mE || b.right > mD)
        out.push('texto na margem lateral: ' + no.textContent.trim().slice(0, 40));
    }
  }
  s.querySelectorAll('*').forEach(el => {
    const cs = getComputedStyle(el);
    if ((cs.overflow === 'hidden' || cs.textOverflow === 'ellipsis') && el.textContent.trim() && el.scrollWidth > el.clientWidth + 1)
      out.push('texto cortado: ' + el.textContent.trim().slice(0, 40));
  });
  if (pe && corpo) {
    const lim = pe.getBoundingClientRect().top + 1;
    corpo.querySelectorAll('*').forEach(el => {
      const b = el.getBoundingClientRect();
      if (b.height > 0 && b.bottom > lim) out.push('passa do rodapé: ' + el.tagName + ' ' + (el.textContent || '').trim().slice(0, 40));
    });
  }
  const ts = [...s.querySelectorAll('svg text')].map(t => [t, t.getBoundingClientRect()]);
  for (let i = 0; i < ts.length; i++) for (let j = i + 1; j < ts.length; j++) {
    const a = ts[i][1], b = ts[j][1];
    if (a.width && b.width && a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1)
      out.push('rótulos sobrepostos: ' + ts[i][0].textContent + ' × ' + ts[j][0].textContent);
  }
  const logos = [...s.querySelectorAll('.logos .logo')].map(i => {
    const b = i.getBoundingClientRect(); return [i.alt, i.complete && i.naturalWidth > 0, (b.top + b.bottom) / 2, b.left, b.right]; });
  if (logos.length) {
    const c = logos.map(l => l[2]);
    if (logos.some(l => !l[1])) out.push('logo sem carregar: ' + logos.filter(l => !l[1]).map(l => l[0]).join(', '));
    if (Math.max(...c) - Math.min(...c) > 1) out.push('logos fora da linha (centros ' + c.map(v => v.toFixed(1)).join(' / ') + ')');
    for (let k = 0; k + 1 < logos.length; k++) if (logos[k][4] > logos[k+1][3] - 8) out.push('logos encostados: ' + logos[k][0] + ' × ' + logos[k+1][0]);
  }
  return [...new Set(out)].slice(0, 8);
}"""


def conferir_tela(html: Path, fotos: Path, esperado: int, defeito: bool = False,
                  extra: Callable | None = None) -> list[str]:
    from playwright.sync_api import sync_playwright
    erros: list[str] = []
    fotos.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        nav = p.chromium.launch(channel="chrome", headless=True)
        for w, h in ((1600, 900), (1920, 1080)):
            pg = nav.new_page(viewport={"width": w, "height": h})
            pg.goto(Path(html).resolve().as_uri())
            pg.wait_for_timeout(400)
            total = pg.evaluate("document.querySelectorAll('.slide').length")
            if total != esperado:
                erros.append(f"{w}×{h}: {total} slides (combinado: {esperado})")
            if w == 1600:
                pg.keyboard.press("f")
                pg.wait_for_timeout(300)
                ligou = pg.evaluate("!!document.fullscreenElement")
                pg.keyboard.press("f")
                pg.wait_for_timeout(300)
                if not ligou or pg.evaluate("!!document.fullscreenElement"):
                    erros.append(f"tela cheia: F não liga e desliga (ligou={ligou})")
                pg.keyboard.press("Home")
                pg.keyboard.press("ArrowRight")
                if total > 1 and pg.evaluate("location.hash") != "#2":
                    erros.append(f"navegação: seta → foi para {pg.evaluate('location.hash')}, esperava #2")
            for n in range(1, total + 1):
                pg.evaluate(f"location.hash='#{n}'")
                pg.reload()
                pg.add_style_tag(content="#controles{display:none}")
                pg.wait_for_timeout(1300)        # deixa a animação de entrada terminar
                if defeito and n == min(2, total):
                    pg.evaluate("(n) => { const s = document.querySelectorAll('.slide')[n-1]; const h = s.querySelector('h2') || s;"
                                " h.style.cssText = 'white-space:nowrap;margin-left:1500px'; }", n)
                if defeito:
                    pg.evaluate("(n) => { const l = document.querySelectorAll('.slide')[n-1].querySelectorAll('.logos .logo');"
                                " if (l.length > 1) l[l.length-1].style.marginTop = '30px'; }", n)
                erros += [f"{w}×{h} slide {n}: {pr}" for pr in pg.evaluate(MEDIR, n)]
                if extra:
                    erros += [f"{w}×{h} slide {n}: {pr}" for pr in extra(pg, n, w, h, defeito)]
                sufixo = "" if w == 1600 else f"-{w}"
                pg.screenshot(path=str(fotos / f"pagina-{n:02d}{sufixo}.png"))
            pg.close()
        nav.close()
    return erros
