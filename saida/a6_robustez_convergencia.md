# A6 — Robustez da convergência (alerta 1)

Resultado: **tudo conferido**

| Conferência | Status | Detalhe |
|---|---|---|
| Referência com QE_I11 = A1 (partição B7) | **OK** | ARI = 0.855 |

## (i) Agrupamento sem QE_I11 (k = 3, semente 42, n_init 50)

| variáveis | ARI com pública | ARI com a partição B7 | silhouette | estabilidade (20 sementes) | tamanhos |
|---|---|---|---|---|---|
| sem QE_I11 (QE_I63 + QE_I15, 12 variáveis) | 0.142 | 0.158 | 0.142 | 0.964 | 71/48/42 |
| só QE_I63 (aulas práticas, 6) | 0.059 | 0.066 | 0.3 | 0.995 | 88/39/34 |
| só QE_I15 (ação afirmativa, 6) | 0.11 | 0.145 | 0.265 | 1.0 | 73/66/22 |
| só QE_I11 (financiamento, 11) | 0.868 | 0.963 | 0.47 | 1.0 | 79/73/9 |
| todas (23, referência) | 0.855 | 1.0 | 0.212 | 1.0 | 79/74/8 |

**Critério C6:** ARI sem QE_I11 = 0.142 (referência com QE_I11 = 0.855) → **some** (< 0,20): a separação institucional nos perfis vem de um único item, o de financiamento (reforça o "qualifica": o eixo é estreito).


Composição dos grupos sem QE_I11:

| grupo (sem QE_I11) | Privada com fins lucrativos | Privada sem fins lucrativos | Pública Estadual | Pública Federal | Pública Municipal | CC | SI | NT_GER média |
|---|---|---|---|---|---|---|---|---|
| 0 | 15.0 | 1.0 | 11.0 | 15.0 | 0.0 | 21.0 | 21.0 | 36.19 |
| 1 | 21.0 | 6.0 | 6.0 | 37.0 | 1.0 | 28.0 | 43.0 | 38.36 |
| 2 | 35.0 | 9.0 | 1.0 | 3.0 | 0.0 | 21.0 | 27.0 | 36.79 |

| Critério C6 aplicado | **OK** | ARI = 0.142 |

## (ii) Regressão sem QE_I11_A (alvo NT_GER_c, 10 × 5)

| alvo | degrau | r2_media | r2_desvio | mae_media |
|---|---|---|---|---|
| NT_GER_c | 1 | 0.058 | 0.208 | 4.529 |
| NT_GER_c | 2 | 0.314 | 0.149 | 3.862 |
| NT_GER_c | 3 | 0.488 | 0.141 | 3.381 |
| NT_GER_c | 3-I11A | 0.49 | 0.142 | 3.379 |

O 3 ganha do modelo sem QE_I11_A? (critério C3)

| alvo | comparação | ΔR² médio | desvio | dobras com ganho | veredito |
|---|---|---|---|---|---|
| NT_GER_c | 3 vs 3-I11A | -0.002 | 0.006 | 20/50 | empate |


## (iii) Explicação dentro das públicas e dentro das privadas (alvo NT_GER_c, fora da dobra)

R² em torno da média do próprio grupo. O degrau 1 (só "pública") dá 0 por construção. A referência (média do grupo calculada com todos os cursos do grupo) é exigente: um modelo que erra o nível do grupo é penalizado, então este R² é conservador.

| modelo | grupo | cursos | R² dentro do grupo (média) | desvio | repetições > 0 |
|---|---|---|---|---|---|
| 2: "pública" + PCA_ECON_1/2 (linear) | pública | 74 | 0.359 | 0.023 | 10/10 |
| 2: "pública" + PCA_ECON_1/2 (linear) | privada | 87 | 0.094 | 0.025 | 10/10 |
| 3: 14 variáveis (Random Forest de produção) | pública | 74 | 0.588 | 0.027 | 10/10 |
| 3: 14 variáveis (Random Forest de produção) | privada | 87 | 0.262 | 0.035 | 10/10 |

