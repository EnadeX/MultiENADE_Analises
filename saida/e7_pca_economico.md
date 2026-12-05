# E7 — PCA econômica

Reconstrução da fase exploratória (ver `_exploracao.py`): não é o script original.

| Cenário | Variáveis (colunas) | CV (treino, 5 partes) | Teste (33 cursos) | CV repetida 10x5 (161) | Registro (CV / teste) |
|---|---|---|---|---|---|
| 1) Produção: 15 variáveis | 15 | 0,399 | 0,481 | 0,388 ± 0,145 | 0,400 / 0,482 |
| 2) Bloco completo sem PCA | 30 | 0,395 | 0,450 | 0,373 ± 0,144 | 0,395 / 0,448 |
| 3) PCA no bloco misto, 1 comp. (1º: 25%) | 11 | 0,364 | 0,416 | 0,349 ± 0,158 | 0,365–0,403 / 0,417–0,469 |
| 3) PCA no bloco misto, 2 comp. (1º: 25%) | 12 | 0,382 | 0,456 | 0,391 ± 0,137 | 0,365–0,403 / 0,417–0,469 |
| 3) PCA no bloco misto, 3 comp. (1º: 25%) | 13 | 0,393 | 0,471 | 0,403 ± 0,140 | 0,365–0,403 / 0,417–0,469 |
| 3) PCA no bloco misto, 4 comp. (1º: 25%) | 14 | 0,402 | 0,459 | 0,407 ± 0,136 | 0,365–0,403 / 0,417–0,469 |
| 3) PCA no bloco misto, 5 comp. (1º: 25%) | 15 | 0,396 | 0,458 | 0,402 ± 0,137 | 0,365–0,403 / 0,417–0,469 |
| 4) PCA só nas 3 ordinais, 1 comp. (1º: 71.0%) | 13 | 0,423 | 0,487 | 0,418 ± 0,142 | 0,424–0,429 / 0,485–0,499 |
| 4) PCA só nas 3 ordinais, 2 comp. (1º: 71.0%) | 14 | 0,423 | 0,499 | 0,420 ± 0,143 | 0,424 / 0,499 |
| 4) PCA só nas 3 ordinais, 3 comp. (1º: 71.0%) | 15 | 0,429 | 0,499 | 0,421 ± 0,142 | 0,424–0,429 / 0,485–0,499 |
