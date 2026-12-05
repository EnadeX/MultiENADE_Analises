# E1 — Ponto de partida, etapa 1 e decomposição

Reconstrução da fase exploratória (ver `_exploracao.py`): não é o script original.

Bases: 4 originais = 161 cursos; 9 novas = 161; 13 = 161.

| Cenário | Variáveis (colunas) | CV (treino, 5 partes) | Teste (33 cursos) | CV repetida 10x5 (161) | Registro (CV / teste) |
|---|---|---|---|---|---|
| A) 4 originais, hiperparâmetro antigo | 9 | 0,120 | 0,032 | 0,032 ± 0,219 | −0,139 / 0,261 |
| B) 4 originais, hiperparâmetro novo | 9 | 0,129 | 0,040 | 0,040 ± 0,217 | −0,104 / 0,267 |
| C) 9 novas, hiperparâmetro novo | 19 | 0,177 | 0,494 | 0,240 ± 0,168 | 0,134 / 0,450 |
| D) 13 variáveis, hiperparâmetro novo | 28 | 0,221 | 0,488 | 0,269 ± 0,126 | 0,178 / 0,443 |
| Etapa 1: 13 variáveis, hiperparâmetro antigo | 28 | 0,222 | 0,479 | 0,269 ± 0,126 | teste 0,501 |
| A') 4 originais, hiperparâmetro antigo, FILTRO ANTIGO (151 cursos) | 9 | -0,155 | 0,207 | 0,036 ± 0,187 | −0,139 / 0,261 |
| B') 4 originais, hiperparâmetro novo, FILTRO ANTIGO (151 cursos) | 9 | -0,148 | 0,211 | 0,035 ± 0,186 | −0,104 / 0,267 |

Importâncias da etapa 1 (registro: QE_I08 com 0,369, disparada).

| Variável | Importância |
|---|---|
| QE_I08_media | 0,217 |
| QE_I15_E | 0,190 |
| QE_I23_media | 0,071 |
| CO_TURNO_GRADUACAO_4 | 0,059 |
| QE_I04_media | 0,053 |
| QE_I10_media | 0,046 |
| CO_TURNO_GRADUACAO_1 | 0,042 |
| QE_I57 | 0,038 |
