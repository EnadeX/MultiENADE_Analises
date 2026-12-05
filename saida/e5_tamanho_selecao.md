# E5 — Tamanho do conjunto de variáveis

Reconstrução da fase exploratória (ver `_exploracao.py`): não é o script original.

Base: 161 cursos, 93 colunas.

| Nº de colunas | Variáveis (colunas) | CV (treino, 5 partes) | Teste (33 cursos) | CV repetida 10x5 (161) | Registro (CV / teste) |
|---|---|---|---|---|---|
| 8 | 8 | 0,298 | 0,363 | 0,280 ± 0,197 | 0,298 / 0,363 |
| 10 | 10 | 0,354 | 0,337 | 0,312 ± 0,180 | 0,354 / 0,337 |
| 12 | 12 | 0,388 | 0,419 | 0,364 ± 0,161 | 0,388 / 0,419 |
| 15 | 15 | 0,399 | 0,481 | 0,388 ± 0,145 | 0,399 / 0,481 |
| 20 | 20 | 0,386 | 0,481 | 0,386 ± 0,145 | 0,386 / 0,481 |
| 25 | 25 | 0,378 | 0,471 | 0,380 ± 0,142 | 0,377 / 0,470 |
| 30 | 30 | 0,372 | 0,487 | 0,377 ± 0,142 | 0,373 / 0,487 |
| 93 | 93 | 0,341 | 0,459 | 0,350 ± 0,146 | 0,342 / 0,463 |

Coincidência entre as 15 reconstruídas e as 15 do registro: 15 de 15.

| Posição | Seleção reconstruída (15) | Seleção do registro (15) |
|---|---|---|
| 1 | QE_I13_B | QE_I13_B |
| 2 | QE_I08_media | QE_I08_media |
| 3 | QE_I13_A | QE_I13_A |
| 4 | QE_I24_A | QE_I24_A |
| 5 | QE_I15_E | QE_I15_E |
| 6 | QE_I04_media | QE_I04_media |
| 7 | QE_I13_D | QE_I13_D |
| 8 | QE_I12_A | QE_I12_A |
| 9 | QE_I57 | QE_I57 |
| 10 | QE_I11_A | QE_I11_A |
| 11 | QE_I10_media | QE_I10_media |
| 12 | QE_I19_B | QE_I19_B |
| 13 | QE_I09_media | QE_I09_media |
| 14 | QE_I15_C | QE_I15_C |
| 15 | CO_TURNO_GRADUACAO_4 | CO_TURNO_GRADUACAO_4 |

As 15 do registro avaliadas nesta mesma base:

| Conjunto | Variáveis (colunas) | CV (treino, 5 partes) | Teste (33 cursos) | CV repetida 10x5 (161) |
|---|---|---|---|---|
| As 15 do registro | 15 | 0,399 | 0,481 | 0,388 ± 0,145 |
