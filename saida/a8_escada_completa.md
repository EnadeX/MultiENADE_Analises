# A8 — Escada completa e validação repetida

Resultado: **tudo conferido**

| Conferência | Status | Detalhe |
|---|---|---|
| Base com 161 cursos | **OK** |  |
| Degraus 0–3 iguais aos do A3 (mesmas dobras) | **OK** | 800 linhas |

## Escada completa (validação 10 × 5, mesmas dobras; PCA dentro da dobra; treino ponderado)

| alvo | degrau | r2_media | r2_desvio | mae_media |
|---|---|---|---|---|
| NT_FGCE_z | 0: média (nenhuma variável) | -0.076 | 0.1 | 0.743 |
| NT_FGCE_z | 1: só "pública" (linear) | 0.057 | 0.184 | 0.682 |
| NT_FGCE_z | 2: "pública" + PCA_ECON_1/2 (linear) | 0.297 | 0.148 | 0.573 |
| NT_FGCE_z | 3: 14 variáveis (Random Forest de produção) | 0.441 | 0.141 | 0.522 |
| NT_FGCE_z | 3L: 14 variáveis (linear) | 0.333 | 0.212 | 0.536 |
| NT_FGCE_z | 4: 14 variáveis + CO_CATEGAD (Random Forest) | 0.44 | 0.141 | 0.522 |
| NT_FGCE_z | 5: 14 sem as substitutas (Random Forest) | 0.301 | 0.158 | 0.582 |
| NT_GER | 0: média (nenhuma variável) | -0.07 | 0.093 | 4.966 |
| NT_GER | 1: só "pública" (linear) | 0.021 | 0.196 | 4.763 |
| NT_GER | 2: "pública" + PCA_ECON_1/2 (linear) | 0.231 | 0.167 | 4.174 |
| NT_GER | 3: 14 variáveis (Random Forest de produção) | 0.415 | 0.146 | 3.732 |
| NT_GER | 3L: 14 variáveis (linear) | 0.255 | 0.275 | 3.933 |
| NT_GER | 4: 14 variáveis + CO_CATEGAD (Random Forest) | 0.414 | 0.146 | 3.737 |
| NT_GER | 5: 14 sem as substitutas (Random Forest) | 0.293 | 0.171 | 4.069 |
| NT_GER_c | 0: média (nenhuma variável) | -0.083 | 0.115 | 4.922 |
| NT_GER_c | 1: só "pública" (linear) | 0.058 | 0.208 | 4.529 |
| NT_GER_c | 2: "pública" + PCA_ECON_1/2 (linear) | 0.314 | 0.149 | 3.862 |
| NT_GER_c | 3: 14 variáveis (Random Forest de produção) | 0.488 | 0.141 | 3.381 |
| NT_GER_c | 3L: 14 variáveis (linear) | 0.361 | 0.263 | 3.52 |
| NT_GER_c | 4: 14 variáveis + CO_CATEGAD (Random Forest) | 0.488 | 0.141 | 3.382 |
| NT_GER_c | 5: 14 sem as substitutas (Random Forest) | 0.344 | 0.154 | 3.795 |
| NT_GER_z | 0: média (nenhuma variável) | -0.077 | 0.102 | 0.788 |
| NT_GER_z | 1: só "pública" (linear) | 0.059 | 0.183 | 0.721 |
| NT_GER_z | 2: "pública" + PCA_ECON_1/2 (linear) | 0.294 | 0.148 | 0.606 |
| NT_GER_z | 3: 14 variáveis (Random Forest de produção) | 0.437 | 0.138 | 0.554 |
| NT_GER_z | 3L: 14 variáveis (linear) | 0.33 | 0.205 | 0.571 |
| NT_GER_z | 4: 14 variáveis + CO_CATEGAD (Random Forest) | 0.436 | 0.139 | 0.554 |
| NT_GER_z | 5: 14 sem as substitutas (Random Forest) | 0.3 | 0.161 | 0.615 |


## Vereditos (critério C3: ΔR² médio ≥ 0,05 e positivo em ≥ 40 de 50 dobras)

"para vs de": ΔR² = para − de.

| alvo | comparação | ΔR² médio | desvio | dobras com ganho | veredito |
|---|---|---|---|---|---|
| NT_GER_c | 1 vs 0 | 0.141 | 0.215 | 37/50 | empate |
| NT_GER_c | 2 vs 1 | 0.255 | 0.186 | 46/50 | ganho conta |
| NT_GER_c | 3 vs 2 | 0.175 | 0.113 | 46/50 | ganho conta |
| NT_GER_c | 3L vs 3 | -0.127 | 0.19 | 14/50 | empate |
| NT_GER_c | 4 vs 3 | -0.001 | 0.003 | 20/50 | empate |
| NT_GER_c | 3 vs 5 | 0.144 | 0.123 | 45/50 | ganho conta |
| NT_GER_z | 1 vs 0 | 0.136 | 0.193 | 36/50 | empate |
| NT_GER_z | 2 vs 1 | 0.235 | 0.162 | 48/50 | ganho conta |
| NT_GER_z | 3 vs 2 | 0.143 | 0.111 | 44/50 | ganho conta |
| NT_GER_z | 3L vs 3 | -0.107 | 0.13 | 11/50 | empate |
| NT_GER_z | 4 vs 3 | -0.001 | 0.003 | 20/50 | empate |
| NT_GER_z | 3 vs 5 | 0.137 | 0.124 | 44/50 | ganho conta |
| NT_FGCE_z | 1 vs 0 | 0.133 | 0.195 | 36/50 | empate |
| NT_FGCE_z | 2 vs 1 | 0.24 | 0.164 | 48/50 | ganho conta |
| NT_FGCE_z | 3 vs 2 | 0.143 | 0.111 | 44/50 | ganho conta |
| NT_FGCE_z | 3L vs 3 | -0.108 | 0.136 | 11/50 | empate |
| NT_FGCE_z | 4 vs 3 | -0.0 | 0.002 | 22/50 | empate |
| NT_FGCE_z | 3 vs 5 | 0.14 | 0.121 | 45/50 | ganho conta |
| NT_GER | 1 vs 0 | 0.091 | 0.204 | 34/50 | empate |
| NT_GER | 2 vs 1 | 0.211 | 0.178 | 45/50 | ganho conta |
| NT_GER | 3 vs 2 | 0.184 | 0.114 | 49/50 | ganho conta |
| NT_GER | 3L vs 3 | -0.16 | 0.198 | 9/50 | perda conta |
| NT_GER | 4 vs 3 | -0.001 | 0.003 | 18/50 | empate |
| NT_GER | 3 vs 5 | 0.122 | 0.102 | 44/50 | ganho conta |


## Leituras do critério C4 (alvo principal)

- **3L vs 3** = empate: empate pelo C3 (C4: "o Random Forest não é necessário"), mas a média favorece o Random Forest e o linear oscila muito mais entre as dobras: ver ΔR² e desvios na tabela
- **4 vs 3** = empate: confirma o alerta 1: as variáveis substitutas já carregam a categoria
- **3 vs 5** = ganho conta: o modelo depende das substitutas: tirá-las custa R²

Os vereditos são iguais nos 4 alvos? **não (ver tabela)**.

| Semente 42, nota bruta, PCA global reproduz o 0,498 publicado | **OK** | 0.4983 |

## D2: R² do Random Forest em 100 divisões 80/20 diferentes

| alvo — PCA | mean | std | min | 5% | 25% | 50% | 75% | 95% | max |
|---|---|---|---|---|---|---|---|---|---|
| NT_GER — PCA global | 0.443 | 0.105 | 0.097 | 0.245 | 0.378 | 0.459 | 0.519 | 0.564 | 0.654 |
| NT_GER — PCA no treino | 0.443 | 0.106 | 0.103 | 0.259 | 0.376 | 0.466 | 0.516 | 0.569 | 0.663 |
| NT_GER_c — PCA global | 0.503 | 0.114 | 0.068 | 0.332 | 0.446 | 0.511 | 0.589 | 0.647 | 0.745 |
| NT_GER_c — PCA no treino | 0.503 | 0.114 | 0.078 | 0.328 | 0.441 | 0.515 | 0.586 | 0.648 | 0.745 |

- O 0,498 publicado (semente 42) fica acima de **69%** das 100 divisões da mesma configuração.
- Efeito médio da B1 (PCA no treino − PCA global): NT_GER: +0.0005; NT_GER_c: -0.0002

