# apresentacao-deck

Skill de agente para montar apresentações executivas a partir de dados. O agente escreve um script Python que lê a fonte e gera o deck como um HTML único, e escreve um segundo script que refaz cada número por outro caminho e fotografa cada slide antes da entrega. Se um número da tela não bate com a recontagem, ou se um texto vaza do slide, o deck é reprovado.

Funciona no Claude Code e em qualquer agente que leia o formato [Agent Skills](https://agentskills.io) (`SKILL.md`).

![Os quatro slides do deck de exemplo: capa, faturamento por mês, cancelamento contra a meta e encerramento com as fontes](docs/slides.png)

O deck de exemplo está em [`docs/exemplo.html`](docs/exemplo.html), feito com os dados fictícios de `exemplo.csv`: baixe e abra no navegador. Setas ou espaço passam de slide e F entra em tela cheia.

## Como o deck se confere

A semente em `skills/apresentacao-deck/modelo/` traz três camadas de conferência, e todo deck novo nasce com elas:

1. **Base:** o `conferir.py` relê a fonte bruta com outra ferramenta (no exemplo, o módulo `csv` no lugar do pandas) e compara com a tabela que o `dados.py` gravou.
2. **Texto da tela:** o mesmo número na capa e no slide dele, cada linha da tabela com o arredondamento da tela, e cada título que afirma algo ("o maior mês do ano") testado contra os dados.
3. **Tela:** o Chrome sem janela abre o deck em 1600×900 e 1920×1080, passa por todos os slides, confere tela cheia e navegação, procura texto fora da área e grava uma foto de cada slide.

O `conferir.py --defeito` planta um erro em cada camada e tem de reprovar:

```
REPROVADO (4):
 - base 2026-11: faturamento 225030.4 × 224930.4 recontado
 - capa: faturamento de novembro R$ 224,9 mil não aparece
 - 1600×900 slide 2: texto fora da página: Novembro fechou em R$ 224,9 mil, o maior
 - 1920×1080 slide 2: texto fora da página: Novembro fechou em R$ 224,9 mil, o maior
```

## O que a skill ensina ao agente

- combinar o roteiro antes do código: público, limite de slides (capa e encerramento contam) e o achado de cada slide;
- título com o achado e o número, gerado por condição no código para não mentir quando o dado muda;
- um desenho principal e 2 ou 3 KPIs por slide, com comparação na mesma régua;
- fonte e regra da conta no rodapé de todo slide e um encerramento que diz de onde vem cada número;
- doze regras que vieram de decks reais, como não comparar taxa entre períodos de volume muito diferente.

## Rodar o exemplo

Precisa de Python, pandas, playwright e do Google Chrome instalado (a régua usa `channel="chrome"`, sem baixar outro navegador).

```
pip install -r requirements.txt
cd skills/apresentacao-deck/modelo
python apresentacao.py          # gera apresentacao-exemplo_2026-11.html
python conferir.py              # APROVADO
python conferir.py --defeito    # REPROVADO, com um erro de cada camada
```

O teste do repositório faz o ciclo inteiro: `python -m unittest discover -s testes -v`.

## Instalação

Pelo CLI [`skills`](https://skills.sh), em qualquer agente compatível:

```
npx skills add luca-neves/apresentacao-deck
```

No Claude Code, como plugin:

```
/plugin marketplace add luca-neves/apresentacao-deck
/plugin install apresentacao-deck@apresentacao-deck
```

Ou copie `skills/apresentacao-deck/` para `~/.claude/skills/`.

## Licença

Código sob MIT. A fonte Archivo, embutida no deck, é distribuída sob a SIL Open Font License 1.1 (`skills/apresentacao-deck/modelo/fontes/OFL.txt`).
