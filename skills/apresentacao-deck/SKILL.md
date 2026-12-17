---
name: apresentacao-deck
description: Use quando pedirem uma apresentação, deck, slides ou "material para a diretoria / gerentes / reunião" feito a partir de dados, ou um ajuste num deck existente (pasta com apresentacao.py, conferir.py e MAX_SLIDES). Entrega um HTML de tela cheia e paginado, gerado por Python a partir da fonte, com cada número refeito por um segundo caminho e uma conferência de tela que reprova slide quebrado.
license: MIT
metadata:
  version: 1.0.0
  author: luca-neves
---

# Deck de dados conferido

Deck para quem decide: poucos slides, cada um com um achado e o número que o sustenta. O código gera o HTML a partir
da fonte, e um segundo script refaz cada número por outro caminho antes de o deck sair. Número que não bate não
chega à reunião.

`<skill>` = a pasta deste arquivo. A semente pronta está em `<skill>/modelo/` e já roda:
`python apresentacao.py` e depois `python conferir.py`.

## O que se entrega
1. **Um HTML só**, aberto direto no navegador e sem internet, com fontes e imagens em base64:
   - palco de 1600×900 que escala para qualquer tela;
   - setas, espaço, PageUp/PageDown e toque para passar de slide;
   - F ou botão ⛶ para tela cheia;
   - contador "n / total" e barra de progresso;
   - `#N` na URL, para recarregar e voltar ao mesmo slide;
   - controles que somem com o mouse parado.
2. **Numeração em dois lugares:** o kicker de cada slide leva o número com 2 dígitos (`02 · FATURAMENTO`) e o rodapé
   leva `nome do deck · n/total`.
3. **Fonte do dado no rodapé de todo slide**, à esquerda: arquivo, regra e período.
4. **Base em `base/*.csv`** com os números que sustentam a tela. É ela que o `conferir.py` refaz.
5. **Fotos em `conferencia/`** de cada slide em 1600×900 e 1920×1080, olhadas antes de entregar.
6. **Uma única entrega:** PDF, PPTX ou outra cópia só se pedirem.

## Pasta e arquivos
O deck fica na pasta do tema, com o nome `<assunto>_<AAAA-MM ou AAAA-MM-DD>.html`. Comece copiando `<skill>/modelo/`
para lá.

| Arquivo | Papel | O que muda por deck |
|---|---|---|
| `deck.py` | casca: `slide()`, `kpi()`, `numerar()`, `logos()`, `imagem_uri()`, `fonte_face()`, `montar_html()`, `CSS_BASE`, `JS` | nada (paleta e fonte vão em `TOKENS`, no deck) |
| `graficos.py` | SVG desenhado no Python (`colunas`, `barra`) e números em pt-BR (`br`, `rs`, `pct`, `var`) | gráfico novo no mesmo estilo |
| `conferir_tela.py` | régua de tela (Playwright) | nada (checagem própria entra por `extra=`) |
| `dados.py` | lê a fonte oficial e devolve o dicionário dos slides; grava `base/` | tudo |
| `apresentacao.py` | uma função por slide, `montar()` com a ordem, `MAX_SLIDES`, `TOKENS` | tudo |
| `conferir.py` | refaz os números por outro caminho + chama a régua de tela | tudo |
| `exemplo.csv`, `fontes/` | exemplo fictício e a fonte Archivo (OFL, licença em `fontes/OFL.txt`) | apague o csv; troque a fonte se o assunto pedir |

A regra do dado não fica nesta skill: fica com o assunto. Antes do `dados.py`, leia a documentação da fonte (o que
cada coluna é, o que entra como venda, como cancelamento) e o `dados.py` do deck mais parecido que já existir.

**Deck novo × ajuste:** se já existe deck do mesmo assunto e público, um período novo é ajuste: mesma pasta, data
nova no nome do HTML. Deck novo é outro público ou outro assunto, e vai em pasta nova.

## Processo
1. **Combine o roteiro antes do código.** Escreva o público, o número máximo de slides (vira `MAX_SLIDES`) e a lista
   de slides, cada um com o título-achado e o dado que o sustenta.
   - **O limite conta todos os slides, capa e encerramento inclusive.** É teto, não meta: slide sem achado próprio
     sai. Se o conteúdo pedido não couber, diga qual sai e por quê.
   - **Pergunte só o que muda a entrega, uma pergunta por vez, com a sua recomendação:** o público e o limite, quando
     não foram ditos; a métrica ambígua, como "mais vendidos" por unidades, por valor ou por pedidos. O que não
     depende da resposta você adianta.
   - **Comparação sem o período de referência** (o mês do ano anterior fora do export): não invente. Compare com o
     que existe e escreva no rodapé o que faltou.
2. **Escreva `dados.py` e confira o número contra a fonte** antes de desenhar.
3. **Escreva `apresentacao.py` slide a slide, na receita abaixo.**
4. **Escreva `conferir.py`:** cada número da tela refeito por um caminho diferente (openpyxl × DuckDB, csv ×
   pandas, API × export), comparado com o que está escrito no HTML, com o mesmo arredondamento da tela. Inclua o
   mesmo número em dois slides e cada título que afirma algo ("o maior mês", "maior nas 5 lojas").
5. **Rode `python conferir.py --defeito`.** Ele planta um erro em cada parte e TEM de dar REPROVADO. Depois rode
   `python conferir.py` normal (o `--defeito` regrava as fotos com os erros) até dar APROVADO.
6. **Olhe as fotos** de `conferencia/` nos dois tamanhos. O que estiver feio, apertado ou vazio demais se corrige e
   volta ao passo 5. A régua não vê tudo: o número grande colado na borda só foi pego porque a foto mostrou, e a
   régua ganhou a checagem de margem lateral depois disso.
7. **Na entrega**, dê o caminho completo do HTML, o comando que refaz o deck e o que ficou de fora.

## Receita de cada slide
- **Kicker:** o tema em 1 a 3 palavras.
- **Título (`h2`):** o achado com o número ("Novembro fechou em R$ 224,9 mil, o maior mês do ano"). Título que
  afirma algo vem do dado, com condição no código (`"dentro da" if ... else "acima da"`), e o `conferir.py` testa a
  frase.
- **Corpo:** um desenho principal (gráfico SVG, tabela ou ranking) e uma pilha de 2 ou 3 KPIs ao lado:
  - grade `900px 1fr` ou `1000px 1fr`;
  - KPI = rótulo, número grande e uma ou duas linhas de comparação na mesma régua (mês anterior, mesmo mês do ano
    anterior).
- **Rodapé:** a fonte e a regra da conta, em uma ou duas linhas.
- **Capa (`slide escuro`):** logos no topo e o público à direita; título grande e subtítulo com o período; 3 a 5 KPIs
  na base, com o mesmo número dos slides de dentro.
- **Encerramento (`slide escuro`):** "Obrigado" e um bloco por fonte (de onde vem cada número, com a data do arquivo
  e o último dia do dado).
- **Gráfico:** valor escrito em cada barra, legível sem passar o mouse; o mês ou item em destaque com cor cheia, os
  outros apagados; meta como linha tracejada; período em andamento hachurado ou escrito "em andamento".
- **Texto:** pouco. Número grande e legenda curta; nota longa vai para o rodapé.
- **Paleta e fonte do assunto,** definidas uma vez em `TOKENS`. Marca da empresa, quando houver, sai do guia dela;
  cor de status (verde, vermelho) em tons próprios, nunca no vermelho da marca. Para repetir a paleta de um deck
  anterior do mesmo público, copie o `:root` do CSS dele para `TOKENS`.
- **Logos:** direto sobre o fundo, sem caixa branca, na cor original; logo preto sobre fundo escuro vai no negativo
  branco; `logos(..., divisa_apos=1)` centra todos na mesma linha. Procure antes a versão oficial com fundo
  transparente (site da marca).

## Regras que vieram de decks reais
| Situação | Como fica |
|---|---|
| Fim do deck | slide de obrigado com a fonte de cada dado; fim sem fonte fica vago |
| Limite de slides | `MAX_SLIDES` com `assert`; quando o limite aperta, resultado do todo + ranking em vez de uma página por unidade |
| Mês em destaque, mês aberto | panorama do ano com o mês fechado em destaque; mês em andamento fora ou marcado |
| Taxa em série | só no período com volume comparável: taxa de um ano com poucos pedidos parece estável e engana |
| Número relativo | valor por dia ou média lado a lado; "% do pico" ninguém entende na reunião |
| Assunto do deck | só dado do tema do deck; se a resposta não está nele, diga e pergunte antes de trazer outra fonte |
| Comparação | mesma régua dos dois lados: mesma unidade, mesmos dias, unidade contra ela mesma |
| Unidade nova (loja, filial) | entra na conta, estimada e marcada |
| Exemplo com nome | o título depende do número; trava no `dados.py` (assert) |
| Conclusão | o deck mostra o dado; próximos passos só se pedirem, curtos e tirados do próprio dado |
| Pedido de corte | tirar exatamente o que foi nomeado; listar "sai / fica" em uma linha |
| Reformulação grande | a versão anterior vai para `anteriores/<descrição>/` antes de reescrever |

## Armadilhas da casca
- `.slide{min-width:0}` já vem no `CSS_BASE`: sem isso, texto sem quebra alarga o slide e desalinha os seguintes.
- `.num` não quebra linha. Se o número não couber, a régua acusa "texto na margem lateral": estreite a grade ou
  diminua o número. Não deixe quebrar.
- Grade com o gráfico mais largo que `1000px` empurra a pilha de KPIs para a margem.
- PNG grande embutido engorda o HTML: `imagem_uri(arq, altura)` reduz para 2× a altura de uso.
- A régua usa o Playwright com o Chrome instalado (`channel="chrome"`). Se falhar ao abrir, a conferência não
  aprova: conserte o ambiente, não pule a tela.
- Windows: rode com `python -X utf8` e rode os scripts como arquivo; caminho do Windows dentro de script vai com
  barra normal (`C:/pasta`).
