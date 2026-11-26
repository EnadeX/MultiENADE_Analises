# A2 — Escolha do número de grupos (k)

Resultado: **tudo conferido**

| Conferência | Status | Detalhe |
|---|---|---|
| Base com 161 cursos, 23 entradas e tipo conhecido | **OK** |  |
| k = 3, semente 42 reproduz os clusters publicados | **OK** |  |

## Resultado por k (20 sementes cada)

Estabilidade = ARI médio entre as partições das 20 sementes; silhouette no espaço padronizado das 23 entradas; "ARI com pública" e "menor grupo" usam a partição de menor inércia entre as sementes.

| k | estabilidade (ARI médio) | silhouette média | silhouette desvio | ARI com pública | menor grupo (cursos) | elegível |
|---|---|---|---|---|---|---|
| 2 | 0.98 | 0.191 | 0.0 | 0.951 | 74 | True |
| 3 | 0.971 | 0.212 | 0.0 | 0.855 | 8 | True |
| 4 | 0.75 | 0.187 | 0.022 | 0.652 | 7 | False |
| 5 | 0.676 | 0.13 | 0.014 | 0.493 | 8 | False |
| 6 | 0.626 | 0.127 | 0.015 | 0.417 | 7 | False |
| 7 | 0.584 | 0.126 | 0.011 | 0.39 | 4 | False |
| 8 | 0.587 | 0.127 | 0.011 | 0.304 | 3 | False |


## Escolha (critério C5)

**k = 3** — k = 3 é elegível e está a 0.000 da melhor silhouette (k = 3); regra de permanência → mantém k = 3.

| Critério C5 aplicado | **OK** | k = 3 |

## k = 2: grupos × categoria administrativa e área

ARI com pública = 0.951; ARI com a partição publicada = 0.819

| grupo | Privada com fins lucrativos | Privada sem fins lucrativos | Pública Estadual | Pública Federal | Pública Municipal | CC | SI | NT_GER média |
|---|---|---|---|---|---|---|---|---|
| 0 | 1.0 | 0.0 | 18.0 | 55.0 | 0.0 | 40.0 | 34.0 | 39.81 |
| 1 | 70.0 | 16.0 | 0.0 | 0.0 | 1.0 | 30.0 | 57.0 | 35.21 |


## k = 3: grupos × categoria administrativa e área

ARI com pública = 0.855; ARI com a partição publicada = 0.898

| grupo | Privada com fins lucrativos | Privada sem fins lucrativos | Pública Estadual | Pública Federal | Pública Municipal | CC | SI | NT_GER média |
|---|---|---|---|---|---|---|---|---|
| 0 | 5.0 | 3.0 | 0.0 | 0.0 | 0.0 | 0.0 | 8.0 | 35.91 |
| 1 | 65.0 | 13.0 | 0.0 | 0.0 | 1.0 | 30.0 | 49.0 | 35.25 |
| 2 | 1.0 | 0.0 | 18.0 | 55.0 | 0.0 | 40.0 | 34.0 | 39.68 |


## k = 4: grupos × categoria administrativa e área

ARI com pública = 0.652; ARI com a partição publicada = 0.759

| grupo | Privada com fins lucrativos | Privada sem fins lucrativos | Pública Estadual | Pública Federal | Pública Municipal | CC | SI | NT_GER média |
|---|---|---|---|---|---|---|---|---|
| 0 | 36.0 | 10.0 | 0.0 | 0.0 | 1.0 | 24.0 | 23.0 | 33.85 |
| 1 | 30.0 | 4.0 | 0.0 | 0.0 | 0.0 | 6.0 | 28.0 | 36.99 |
| 2 | 0.0 | 0.0 | 18.0 | 55.0 | 0.0 | 40.0 | 33.0 | 39.8 |
| 3 | 5.0 | 2.0 | 0.0 | 0.0 | 0.0 | 0.0 | 7.0 | 36.42 |

