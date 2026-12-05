# E6 — Treino nacional × regional

Reconstrução da fase exploratória (ver `_exploracao.py`): não é o script original.

Base nacional: 668 cursos; recorte: 161.

| Treino | Cursos de treino | CV (próprio treino, 5 partes) | Teste (33 do Norte e Nordeste) | Registro (CV / teste) |
|---|---|---|---|---|
| Regional (Norte e Nordeste) | 128 | 0,399 | 0,481 | 0,397 / 0,482 |
| Nacional (Brasil) | 635 | 0,445 | 0,462 | 0,445 / 0,462 |

Mesma comparação repetida em 50 divisões (não fazia parte da etapa original):

| Avaliação | R² regional (média) | R² nacional (média) | Divisões em que o regional ganha |
|---|---|---|---|
| 50 divisões do recorte | 0,388 | 0,418 | 17 de 50 |
