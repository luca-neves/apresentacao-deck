"""Casca do deck: palco 1600×900 que escala para qualquer tela, slides lado a lado, setas/espaço/toque para passar,
F para tela cheia, contador e barra de progresso, #N na URL (recarregar volta ao mesmo slide), controles somem com o
mouse parado. Fontes e imagens embutidas em base64: o HTML é um arquivo só e abre sem internet.

Copie este arquivo para a pasta do deck e importe (`from deck import ...`). Cor e fonte vêm das variáveis do :root
de CSS_BASE: troque-as no CSS do deck (`TOKENS`), nunca aqui.
"""
from __future__ import annotations

import base64
import io
from html import escape as E
from pathlib import Path

PALCO_L, PALCO_A = 1600, 900
# marcas trocadas por numerar(): nº com 2 dígitos no kicker, nº e total no rodapé
NUM2, NUM, TOT = "§N2§", "§N§", "§T§"


def slide(kicker: str, titulo: str, corpo: str, fonte: str, rodape: str, classe: str = "", rid: str = "") -> str:
    """Slide padrão: kicker numerado, título que diz o achado, corpo, rodapé com a FONTE do dado (esquerda) e
    `rodapé · n/total` (direita). Capa e encerramento são slides com classe `escuro` montados pelo deck."""
    ident = f' id="{rid}"' if rid else ""
    return (f'<section class="slide {classe}"{ident}><header><div class="kicker"><b>{NUM2}</b>{E(kicker)}</div>'
            f'<h2>{titulo}</h2></header><div class="corpo">{corpo}</div>'
            f'<footer><span>{fonte}</span><span>{E(rodape)} · {NUM}/{TOT}</span></footer></section>')


def kpi(numero: str, rotulo: str, linhas: list[str] | tuple = (), classe: str = "", d: int = 0) -> str:
    """Número grande com rótulo em cima e linhas de apoio embaixo (comparação, período, conta).
    classe: destaque | st-verde | st-amarelo | st-vermelho. d: ordem na animação de entrada."""
    subs = "".join(f'<div class="kpi-sub">{l}</div>' for l in linhas)
    return (f'<div class="kpi anim {classe}" style="--d:{d}"><div class="kpi-rot">{rotulo}</div>'
            f'<div class="num">{numero}</div>{subs}</div>')


def numerar(slides: list[str], maximo: int) -> list[str]:
    """Troca as marcas pelo número de cada slide. Falha se passar do máximo combinado com quem pediu o deck."""
    total = len(slides)
    assert total <= maximo, f"{total} slides: o combinado é no máximo {maximo}"
    return [s.replace(NUM2, f"{n:02d}").replace(NUM, str(n)).replace(TOT, str(total)) for n, s in enumerate(slides, 1)]


def fonte_face(familia: str, arquivo: Path, peso: str = "100 900") -> str:
    """@font-face com o woff2 embutido."""
    dado = base64.b64encode(Path(arquivo).read_bytes()).decode()
    return f'@font-face{{font-family:"{familia}";src:url(data:font/woff2;base64,{dado}) format("woff2");font-weight:{peso}}}'


def imagem_uri(arquivo: Path, altura: int | None = None) -> str:
    """data: URI de uma imagem. SVG vai como está. PNG/JPG/WEBP: corta a margem transparente e, se for maior que 2×
    a altura de uso, reduz (nítido em tela cheia sem engordar o HTML)."""
    p = Path(arquivo)
    if p.suffix.lower() == ".svg":
        return "data:image/svg+xml;base64," + base64.b64encode(p.read_bytes()).decode()
    from PIL import Image
    im = Image.open(p)
    if im.mode == "RGBA" and im.getchannel("A").getbbox():
        im = im.crop(im.getchannel("A").getbbox())
    if altura and im.height > altura * 2:
        im = im.resize((round(im.width * altura * 2 / im.height), altura * 2), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def logos(itens: list[tuple[str, Path, int]], divisa_apos: int | None = None) -> str:
    """Fila de logos direto sobre o fundo (sem caixa branca), centrados na mesma linha.
    itens: (nome, arquivo, altura em px). A altura é por logo para o peso visual ficar parecido (faixa larga pede
    menos altura que logo quase quadrado). divisa_apos: índice depois do qual entra o traço fino (casa | parceiros)."""
    tags = [f'<img class="logo" alt="{E(nome)}" src="{imagem_uri(arq, alt)}" style="height:{alt}px">' for nome, arq, alt in itens]
    if divisa_apos is not None:
        tags.insert(divisa_apos + 1, '<i class="logos-div"></i>')
    return f'<div class="logos">{"".join(tags)}</div>'


def montar_html(titulo: str, slides: list[str], css: str, maximo: int) -> str:
    """Documento completo. css = fontes (fonte_face) + TOKENS do deck + CSS_BASE + CSS do deck."""
    corpo = "".join(numerar(slides, maximo))
    return ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{E(titulo)}</title><style>{css}</style></head><body>'
            f'<div id="palco"><div id="trilho">{corpo}</div></div><div id="progresso"></div>'
            '<div id="controles"><button id="ant" title="Anterior (←)">‹</button><span id="contador"></span>'
            '<button id="prox" title="Próximo (→)">›</button><button id="cheia" title="Tela cheia (F)">⛶</button></div>'
            f'<script>{JS}</script></body></html>')


# Variáveis que o deck redefine em TOKENS (paleta e fontes do assunto). Estes valores são só o ponto de partida neutro.
TOKENS_PADRAO = """:root{--fundo:#F4F3F1;--tinta:#1E1E1E;--grafite:#555;--cinza:#9A9A9A;--nevoa:#D9D9D9;--trilho:#ECECEC;
--acento:#1F5C7A;--acento-esc:#123B4F;--acento-claro:#9CC3D5;--ok:#1E7B45;--aviso:#E0A100;--aviso-txt:#8A6200;--ruim:#B3261E;
--fonte-texto:Archivo,"Segoe UI",Arial,sans-serif;--fonte-num:Archivo,"Segoe UI",Arial,sans-serif}"""

CSS_BASE = r"""
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;background:#1B1B1B;overflow:hidden;font-family:var(--fonte-texto);color:var(--tinta);
font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased}
#palco{position:absolute;width:1600px;height:900px;transform-origin:0 0;overflow:hidden;background:var(--fundo)}
#trilho{display:flex;width:100%;height:100%;transition:transform .5s cubic-bezier(.4,0,.2,1)}
/* min-width:0: texto sem quebra não pode alargar o slide (desalinha os seguintes e esconde o vazamento) */
.slide{flex:0 0 1600px;min-width:0;height:900px;padding:50px 80px 0;display:flex;flex-direction:column;position:relative;background:var(--fundo)}
.slide>header{margin-bottom:26px}
.kicker{font-size:13px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--acento);display:flex;gap:14px;align-items:center}
.kicker b{color:#fff;background:var(--acento);font-weight:800;letter-spacing:.02em;padding:3px 8px}
h2{font-size:36px;font-weight:700;line-height:1.16;letter-spacing:-.015em;margin-top:12px;max-width:1440px;text-wrap:balance}
.corpo{flex:1;min-height:0}
.slide>footer{min-height:50px;padding:8px 0;display:flex;align-items:center;justify-content:space-between;gap:40px;
border-top:1px solid var(--nevoa);font-size:12px;line-height:1.4;color:var(--grafite)}
.slide>footer span:last-child{white-space:nowrap}
/* números */
.num{font-family:var(--fonte-num);font-weight:800;font-size:78px;line-height:.95;letter-spacing:-.01em;margin-top:6px;white-space:nowrap}
.num small{font-size:.45em}
.kpi{border-top:4px solid var(--tinta);padding-top:12px}
.kpi.destaque{border-color:var(--acento)}.kpi.destaque .num{color:var(--acento)}
.kpi.st-verde{border-color:var(--ok)}.kpi.st-verde .num{color:var(--ok)}
.kpi.st-amarelo{border-color:var(--aviso)}.kpi.st-amarelo .num{color:var(--aviso-txt)}
.kpi.st-vermelho{border-color:var(--ruim)}.kpi.st-vermelho .num{color:var(--ruim)}
.kpi-rot{font-size:15px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:var(--grafite)}
.kpi-sub{font-size:16px;color:var(--grafite);margin-top:7px;line-height:1.35}.kpi-sub b{color:var(--tinta)}
.kpis{display:grid;grid-template-columns:repeat(var(--n,4),1fr);gap:48px}
/* gráficos (SVG do graficos.py): cor por classe, geometria no Python */
.graf-tit{font-size:14px;font-weight:600;color:var(--grafite);margin-bottom:8px}
.graf{display:block;overflow:visible}
.graf .serie{fill:var(--acento);opacity:.45}.graf .serie.foco{opacity:1}.graf .apagado{fill:var(--nevoa)}
.graf .st-verde{fill:var(--ok)}.graf .st-amarelo{fill:var(--aviso)}.graf .st-vermelho{fill:var(--ruim)}
.graf .eixo{stroke:var(--cinza);stroke-width:1.2}
.graf .ref{stroke:var(--ok);stroke-width:1.5;stroke-dasharray:6 5}.graf .ref-txt{font-size:13px;font-weight:700;fill:var(--ok)}
.graf .val{font-size:15px;font-weight:600;fill:var(--grafite)}.graf .val.foco{font-size:19px;font-weight:800;fill:var(--tinta)}
.graf .rot{font-size:14px;fill:var(--grafite)}.graf .rot.foco{font-weight:800;fill:var(--tinta)}
/* tabela e ranking */
.tab{width:100%;border-collapse:collapse;font-size:16px}
.tab th{font-size:12.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--grafite);text-align:left;
padding:0 10px 8px;border-bottom:2px solid var(--tinta)}
.tab td{padding:9px 10px;border-bottom:1px solid var(--nevoa)}.tab .n{text-align:right;white-space:nowrap}
.tab-grande{font-size:20px}.tab-grande td{padding:16px 10px}.tab-grande .chip{font-size:18px}
.chip{display:inline-block;padding:2px 8px;font-weight:700;color:#fff}
.chip.st-verde{background:var(--ok)}.chip.st-amarelo{background:var(--aviso);color:#3A2A00}.chip.st-vermelho{background:var(--ruim)}
/* capa e encerramento: slide escuro */
.slide.escuro{background:var(--acento-esc);color:#fff;padding-bottom:50px}
.slide.escuro h1{font-family:var(--fonte-num);font-weight:800;font-size:150px;line-height:.9;letter-spacing:-.02em}
.slide.escuro h1 span{display:block;font-family:var(--fonte-texto);font-size:40px;font-weight:600;letter-spacing:0;color:var(--acento-claro);margin-top:26px}
.slide.escuro .num,.slide.escuro .kpi-sub b{color:#fff}.slide.escuro .kpi{border-color:#fff}
.slide.escuro .kpi-rot,.slide.escuro .kpi-sub{color:var(--acento-claro)}
.topo{display:flex;justify-content:space-between;align-items:center;font-size:14px;font-weight:700;letter-spacing:.16em;
text-transform:uppercase;color:var(--acento-claro)}
.logos{display:flex;align-items:center;gap:48px;height:90px}.logos .logo{display:block}
.logos-div{display:block;width:1px;height:64px;background:rgba(255,255,255,.35)}
.fontes{display:grid;grid-template-columns:repeat(var(--n,3),1fr);gap:36px}
.fonte-bloco{border-top:4px solid #fff;padding-top:14px}.fonte-bloco b{font-size:20px}
.fonte-bloco p{font-size:15.5px;line-height:1.5;color:var(--acento-claro);margin-top:10px}
/* animação ao entrar no slide */
@keyframes surge{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
.slide.ativo .anim{animation:surge .55s cubic-bezier(.2,.7,.2,1) both;animation-delay:calc(var(--d,0) * 90ms + 60ms)}
/* controles */
#controles{position:fixed;right:18px;top:14px;display:flex;gap:6px;align-items:center;z-index:9;transition:opacity .3s}
#controles button{font:600 15px var(--fonte-texto);background:#fff;border:0;width:38px;height:34px;cursor:pointer;color:var(--tinta)}
#controles button:hover{background:var(--acento);color:#fff}
#contador{color:#fff;font-size:13px;min-width:62px;text-align:center;background:var(--acento-esc);line-height:34px}
#progresso{position:fixed;left:0;bottom:0;height:3px;background:var(--acento);z-index:9;transition:width .5s}
body.parado #controles{opacity:0}body.parado{cursor:none}
"""

JS = r"""
(function(){
  var palco=document.getElementById('palco'),trilho=document.getElementById('trilho');
  var slides=trilho.children,total=slides.length,atual=0;
  function ajustar(){var s=Math.min(window.innerWidth/1600,window.innerHeight/900);
    palco.style.transform='scale('+s+')';palco.style.left=((window.innerWidth-1600*s)/2)+'px';palco.style.top=((window.innerHeight-900*s)/2)+'px';}
  function ir(i){atual=Math.max(0,Math.min(total-1,i));trilho.style.transform='translateX('+(-1600*atual)+'px)';
    for(var k=0;k<total;k++){slides[k].classList.toggle('ativo',k===atual);}
    document.getElementById('contador').textContent=(atual+1)+' / '+total;
    document.getElementById('progresso').style.width=((atual+1)/total*100)+'%';
    if(history.replaceState){history.replaceState(null,'','#'+(atual+1));}}
  function cheia(){var d=document,el=d.documentElement;
    if(d.fullscreenElement||d.webkitFullscreenElement){(d.exitFullscreen||d.webkitExitFullscreen).call(d);}
    else{(el.requestFullscreen||el.webkitRequestFullscreen).call(el);}}
  document.addEventListener('keydown',function(e){
    if(e.key==='ArrowRight'||e.key==='PageDown'||e.key===' '||e.key==='Enter'){e.preventDefault();ir(atual+1);}
    else if(e.key==='ArrowLeft'||e.key==='PageUp'||e.key==='Backspace'){e.preventDefault();ir(atual-1);}
    else if(e.key==='Home'){ir(0);}else if(e.key==='End'){ir(total-1);}
    else if(e.key==='f'||e.key==='F'){cheia();}});
  document.getElementById('ant').onclick=function(){ir(atual-1);};
  document.getElementById('prox').onclick=function(){ir(atual+1);};
  document.getElementById('cheia').onclick=cheia;
  var x0=null;
  document.addEventListener('touchstart',function(e){x0=e.touches[0].clientX;},{passive:true});
  document.addEventListener('touchend',function(e){if(x0===null)return;var dx=e.changedTouches[0].clientX-x0;
    if(Math.abs(dx)>60){ir(atual+(dx<0?1:-1));}x0=null;});
  var t=null;document.addEventListener('mousemove',function(){document.body.classList.remove('parado');clearTimeout(t);
    t=setTimeout(function(){document.body.classList.add('parado');},2500);});
  window.addEventListener('resize',ajustar);
  document.body.classList.add('parado');
  ajustar();var h=parseInt(location.hash.slice(1),10);ir(isNaN(h)?0:h-1);
})();
"""
