# A0 — Conferência da base

Resultado: **tudo conferido**

| Conferência | Status | Detalhe |
|---|---|---|

## Regressão

| Regressão: nº de cursos | **OK** | recalculado 161, publicado 161 |
| Regressão: mesmos cursos | **OK** |  |
| Regressão: mesmas colunas | **OK** |  |
| Regressão: base preparada igual à publicada | **OK** | maior diferença 7.11e-15 |
| Regressão: nº de alunos | **OK** | 4464 |
| Regressão: R² de teste reproduzido | **OK** | recalculado 0.4983, publicado 0.4983 (n teste = 33) |
| Regressão: MAE e RMSE reproduzidos | **OK** | MAE 3.033 / 3.033; RMSE 3.823 / 3.823 |
| Regressão: modelo salvo reproduz as previsões publicadas | **OK** | maior diferença 7.11e-15 |
| Regressão: reajuste com 100% da base reproduz o modelo salvo | **OK** | maior diferença 0.00e+00 |
| Regressão: importância SHAP reproduzida | **OK** | maior diferença 2.22e-16; maior = PCA_ECON_1 (1.735) |

## Agrupamento

| Clusters: nº de cursos | **OK** | recalculado 161, publicado 161 |
| Clusters: mesmas colunas | **OK** |  |
| Clusters: base preparada igual à publicada | **OK** | maior diferença 7.11e-15 |
| Clusters: nº de alunos | **OK** | 4467 |
| Clusters: modelo salvo reproduz os grupos publicados | **OK** |  |
| Clusters: reajuste em memória dá a mesma partição | **OK** | ARI = 1.0000 |

Grupos publicados (média simples da NT_GER dos cursos):

| Cluster_Nome | cursos | alunos | NT_GER_media |
|---|---|---|---|
| Desempenho Alto | 73.0 | 2461.0 | 39.8 |
| Desempenho Baixo | 72.0 | 1758.0 | 34.75 |
| Desempenho Médio | 16.0 | 248.0 | 37.57 |


## Associação

| Associação: nº de cursos com faixa de desempenho | **OK** | 169 |
| Associação: nº de alunos na base | **OK** | 4657 (em 169 cursos) |
| Associação: regras publicadas reproduzidas | **OK** | 2417 regras → 377 simples → 50 publicadas |

Regras publicadas com desempenho na conclusão: 0; com desempenho na condição: 4.


## Microdados nacionais (arq1)

| arq1: os 161 cursos estão no arq1 | **OK** | 161 |
| arq1: todos dentro do recorte (grupo 4004/4006, Norte/Nordeste) | **OK** |  |

Composição dos 161 cursos (CO_CATEGAD × CO_GRUPO):

| CO_CATEGAD | 4004 | 4006 | All |
|---|---|---|---|
| 1 | 28 | 27 | 55 |
| 2 | 12 | 6 | 18 |
| 3 | 1 | 0 | 1 |
| 4 | 24 | 47 | 71 |
| 5 | 5 | 11 | 16 |
| All | 70 | 91 | 161 |


Cursos no Brasil inteiro nos dois grupos (base da média nacional do critério C1): 4004: 329, 4006: 424

