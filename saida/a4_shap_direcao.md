# A4 — Direção, unidade e blocos do SHAP; PCA econômico

Resultado: **tudo conferido**

| Conferência | Status | Detalhe |
|---|---|---|
| Base com 161 cursos, alvo e cluster B7 | **OK** |  |

## PCA econômico (produção, 161 cursos)

Variância explicada: PCA_ECON_1 = 71.0%; PCA_ECON_2 = 23.7%. Cargas sobre as variáveis padronizadas:

| coluna | variável | PCA_ECON_1 | PCA_ECON_2 | PCA_ECON_1 (corr. com a variável) | PCA_ECON_2 (corr. com a variável) |
|---|---|---|---|---|---|
| QE_I08_media | renda familiar (0 = até 1,5 SM … 6 = acima de 30 SM) | 0.453 | 0.889 | 0.661 | 0.75 |
| QE_I09_media | situação financeira (0 = sem renda, gastos pagos por programas do governo … 5 = principal responsável pelo sustento da família) | 0.638 | -0.268 | 0.931 | -0.226 |
| QE_I10_media | trabalho (0 = não trabalha … 4 = 40 h semanais ou mais) | 0.623 | -0.371 | 0.91 | -0.313 |

**Critério C7 → PCA_ECON_1 = índice de trabalho e renda.** Valores altos de PCA_ECON_1 = cursos com mais trabalho e maior renda familiar (médias do curso, não do aluno).

Correlação com "pública" e com SI: PCA_ECON_1: pública -0.096, SI 0.131; PCA_ECON_2: pública 0.080, SI -0.480


## Correlação das 14 variáveis com "pública", SI e o alvo

| variável | rótulo | corr. com pública | corr. com SI | corr. com NT_GER_c | bloco |
|---|---|---|---|---|---|
| QE_I11_A | nenhum financiamento, curso gratuito (proporção) | 0.986 | -0.206 | 0.414 | substitutas do tipo de instituição |
| QE_I13_A | nenhuma bolsa acadêmica (proporção) | -0.765 | 0.295 | -0.558 | substitutas do tipo de instituição |
| CO_TURNO_GRADUACAO_4 | turno noturno (proporção) | -0.692 | 0.425 | -0.346 | substitutas do tipo de instituição |
| QE_I12_A | nenhum auxílio de permanência (proporção) | -0.688 | 0.054 | -0.239 | substitutas do tipo de instituição |
| QE_I13_B | bolsa de iniciação científica (proporção) | 0.595 | -0.325 | 0.52 | substitutas do tipo de instituição |
| QE_I13_D | bolsa de monitoria/tutoria (proporção) | 0.592 | -0.169 | 0.377 | substitutas do tipo de instituição |
| QE_I15_E | ingresso por cota com dois ou mais critérios (proporção) | 0.363 | -0.043 | 0.227 | demais |
| QE_I57 | professores demonstraram domínio dos conteúdos (média 1–6) | -0.275 | 0.171 | 0.139 | demais |
| QE_I24_A | idioma estrangeiro na instituição, só presencial (proporção) | 0.264 | 0.016 | 0.264 | demais |
| QE_I19_B | maior incentivo para cursar veio dos pais (proporção) | 0.147 | -0.248 | 0.223 | demais |
| QE_I15_C | ingresso por cota de renda (proporção) | -0.119 | 0.234 | -0.052 | demais |
| QE_I04_media | escolaridade do pai (média 0 = nenhuma … 5 = pós-graduação) | -0.114 | -0.253 | 0.319 | demais |
| PCA_ECON_1 | 1º componente econômico (renda, situação financeira, trabalho) | -0.096 | 0.131 | 0.351 | índice econômico |
| PCA_ECON_2 | 2º componente econômico | 0.08 | -0.48 | 0.33 | índice econômico |

| SHAP do modelo publicado reproduz dados_shap_importancia.csv | **OK** | maior diferença 2.22e-16 |

## SHAP por variável

Colunas principais = alvo NT_GER_c **fora da dobra** (10 × 5, PCA dentro da dobra). Direção > 0: valor maior da variável empurra a previsão para cima. Efeito típico: diferença de SHAP médio entre os cursos no quartil de cima e no de baixo da variável, em pontos da nota centrada. Para comparação: média |SHAP| com o alvo principal em 100% dos cursos e no modelo de produção.

| variável | rótulo | média |SHAP| (pts) | direção (corr valor × SHAP) | efeito típico Q4 − Q1 (pts) | média |SHAP| 100% (alvo c) | média |SHAP| produção (nota bruta) | direção produção |
|---|---|---|---|---|---|---|---|
| QE_I13_B | bolsa de iniciação científica (proporção) | 1.923 | 0.777 | 4.125 | 2.177 | 1.514 | 0.72 |
| QE_I13_A | nenhuma bolsa acadêmica (proporção) | 1.112 | -0.917 | -2.66 | 1.175 | 1.072 | -0.891 |
| PCA_ECON_1 | 1º componente econômico (renda, situação financeira, trabalho) | 1.111 | 0.862 | 2.673 | 1.219 | 1.735 | 0.835 |
| QE_I04_media | escolaridade do pai (média 0 = nenhuma … 5 = pós-graduação) | 0.61 | 0.888 | 1.719 | 0.596 | 0.449 | 0.869 |
| PCA_ECON_2 | 2º componente econômico | 0.499 | 0.802 | 1.228 | 0.501 | 0.265 | 0.628 |
| QE_I24_A | idioma estrangeiro na instituição, só presencial (proporção) | 0.366 | 0.735 | 0.99 | 0.327 | 0.503 | 0.782 |
| QE_I57 | professores demonstraram domínio dos conteúdos (média 1–6) | 0.321 | 0.879 | 1.002 | 0.342 | 0.352 | 0.875 |
| QE_I13_D | bolsa de monitoria/tutoria (proporção) | 0.261 | 0.757 | 0.59 | 0.191 | 0.237 | 0.76 |
| QE_I19_B | maior incentivo para cursar veio dos pais (proporção) | 0.241 | 0.757 | 0.584 | 0.23 | 0.28 | 0.725 |
| QE_I15_E | ingresso por cota com dois ou mais critérios (proporção) | 0.231 | 0.749 | 0.486 | 0.333 | 0.358 | 0.7 |
| CO_TURNO_GRADUACAO_4 | turno noturno (proporção) | 0.175 | 0.33 | 0.169 | 0.179 | 0.354 | 0.561 |
| QE_I11_A | nenhum financiamento, curso gratuito (proporção) | 0.133 | 0.834 | 0.286 | 0.097 | 0.173 | 0.825 |
| QE_I15_C | ingresso por cota de renda (proporção) | 0.062 | -0.446 | -0.098 | 0.078 | 0.078 | 0.058 |
| QE_I12_A | nenhum auxílio de permanência (proporção) | 0.055 | -0.379 | -0.082 | 0.058 | 0.113 | -0.696 |


## SHAP por bloco (alerta 2)

Média do |soma dos SHAP do bloco| por curso, em pontos (parte do total). Substitutas = QE_I13_A, QE_I13_B, QE_I13_D, CO_TURNO_GRADUACAO_4, QE_I11_A, QE_I12_A.

| bloco | fora da dobra (alvo c) | 100% (alvo c) | produção (nota bruta) |
|---|---|---|---|
| substitutas do tipo de instituição | 3.085 (59%) | 3.327 (59%) | 2.687 (49%) |
| índice econômico | 1.229 (23%) | 1.342 (24%) | 1.788 (33%) |
| demais | 0.929 (18%) | 0.998 (18%) | 1.013 (18%) |


## Por cluster (partição B7, alvo NT_GER_c fora da dobra, em pontos)

| cluster (B7) | cursos | NT_GER_c média | previsto fora da dobra | erro médio (previsto − real) | |erro| médio | SHAP substitutas do tipo de instituição | SHAP índice econômico | SHAP demais |
|---|---|---|---|---|---|---|---|---|
| Desempenho Alto | 74.0 | 3.04 | 2.89 | -0.16 | 2.92 | 2.23 | -0.36 | -0.2 |
| Desempenho Baixo | 79.0 | -1.77 | -1.86 | -0.09 | 3.7 | -2.98 | -0.03 | -0.11 |
| Desempenho Médio | 8.0 | -2.01 | -1.97 | 0.04 | 3.02 | -2.82 | -0.09 | -0.29 |

