# EA — Exploração das regras de associação

Reconstrução da fase exploratória (ver `_exploracao.py`): não é o script original.

Base: 4657 estudantes.

| Suporte / confiança (regras com o desempenho na conclusão) | Regras com desempenho | Lift médio | Registro |
|---|---|---|---|
| 0.03 / 0.3 | 400 | 1,287 | 241 (1,039) |
| 0.03 / 0.4 | 55 | 1,091 | 55 (1,091) |
| 0.03 / 0.5 | 10 | 1,299 | 10 (1,299) |
| 0.03 / 0.6 | 0 | — | 0 |
| 0.03 / 0.7 | 0 | — | 0 |
| 0.05 / 0.3 | 339 | 1,325 | — |
| 0.05 / 0.4 | 26 | 1,058 | — |
| 0.05 / 0.5 | 3 | 1,350 | 3 (1,350) |
| 0.05 / 0.6 | 0 | — | 0 |
| 0.05 / 0.7 | 0 | — | 0 |
| 0.08 / 0.3 | 226 | 1,266 | — |
| 0.08 / 0.4 | 18 | 1,016 | — |
| 0.08 / 0.5 | 0 | — | — |
| 0.08 / 0.6 | 0 | — | 0 |
| 0.08 / 0.7 | 0 | — | 0 |
| 0.1 / 0.3 | 104 | 1,230 | — |
| 0.1 / 0.4 | 16 | 1,018 | — |
| 0.1 / 0.5 | 0 | — | — |
| 0.1 / 0.6 | 0 | — | 0 |
| 0.1 / 0.7 | 0 | — | 0 |

Validação em duas metades:

| Configuração | Metade A | Metade B | Em comum | Em comum com oportunidades_ic_6 | Registro |
|---|---|---|---|---|---|
| 0,03 / 0,5 | 13 | 9 | 6 | 5 | 13 / 9 / 6 (5 com oportunidades_ic_6) |

| Regra | Antecedente | Consequente |
|---|---|---|
| 1 | infra_salas_5 + oportunidades_ic_6 | desempenho_desempenho_alto |
| 2 | formacao_critica_5 + oportunidades_ic_6 | desempenho_desempenho_alto |
| 3 | professores_dominio_6 + profs_disponibilidade_5 | desempenho_desempenho_alto |
| 4 | oportunidades_ic_6 + profs_disponibilidade_5 | desempenho_desempenho_alto |
| 5 | oportunidades_ic_6 + professores_dominio_5 | desempenho_desempenho_alto |
| 6 | metodologia_inovadora_4 + oportunidades_ic_6 | desempenho_desempenho_alto |

Funil da produção:

| Configuração | Regras | Até 3 itens | Publicadas | Publicadas com desempenho (em qualquer lado) | Registro |
|---|---|---|---|---|---|
| 0,03 / 0,5 | 2417 | 377 | 50 | 4 | 2,417 / 377 / 50 / 4 |
