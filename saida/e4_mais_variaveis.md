# E4 — Mais dez variáveis

Reconstrução da fase exploratória (ver `_exploracao.py`): não é o script original.

| Cenário | Variáveis (colunas) | CV (treino, 5 partes) | Teste (33 cursos) | CV repetida 10x5 (161) | Registro (CV / teste) |
|---|---|---|---|---|---|
| Base da etapa 3 | 39 | 0,257 | 0,483 | 0,286 ± 0,126 | 0,256 / 0,486 |
| + 10 variáveis | 93 | 0,344 | 0,465 | 0,350 ± 0,145 | 0,345 / 0,463 |

Importâncias com as 93 colunas (registro: QE_I13_B 0,201; QE_I13_A 0,167; QE_I08 0,102).

| Variável | Importância |
|---|---|
| QE_I13_B | 0,121 |
| QE_I08_media | 0,092 |
| QE_I13_A | 0,082 |
| QE_I24_A | 0,081 |
| QE_I15_E | 0,052 |
| QE_I04_media | 0,048 |
| QE_I13_D | 0,047 |
| QE_I12_A | 0,040 |
| QE_I57 | 0,030 |
| QE_I11_A | 0,027 |
