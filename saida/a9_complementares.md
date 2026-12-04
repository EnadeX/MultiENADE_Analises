# A9 — Complementares: trabalho e renda; valores ausentes

Resultado: **tudo conferido**

| Conferência | Status | Detalhe |
|---|---|---|
| Base com 161 cursos, idade e PCA_ECON_1 de produção | **OK** |  |

## 1. Trabalho e renda: correlação de Spearman com a nota centrada (NT_GER_c), por curso

| variável | todos (161) | públicas (74) | privadas (87) |
|---|---|---|---|
| índice de trabalho e renda (PCA_ECON_1) | 0.368 | 0.462 | 0.434 |
| renda familiar (QE_I08, média 0–6) | 0.455 | 0.649 | 0.385 |
| situação financeira (QE_I09, média 0–5) | 0.269 | 0.317 | 0.292 |
| trabalho (QE_I10, média 0–4) | 0.214 | 0.317 | 0.366 |
| idade média (NU_IDADE) | -0.05 | -0.182 | 0.056 |
| turno noturno (proporção) | -0.312 | -0.283 | 0.189 |

### Correlação de Spearman com o índice (PCA_ECON_1)

| variável | todos (161) | públicas (74) | privadas (87) |
|---|---|---|---|
| renda familiar (QE_I08, média 0–6) | 0.654 | 0.728 | 0.588 |
| situação financeira (QE_I09, média 0–5) | 0.919 | 0.937 | 0.911 |
| trabalho (QE_I10, média 0–4) | 0.912 | 0.936 | 0.89 |
| idade média (NU_IDADE) | 0.362 | 0.313 | 0.429 |
| turno noturno (proporção) | 0.129 | 0.078 | 0.168 |

### Médias por setor

| setor | PCA_ECON_1 | QE_I08_media | QE_I09_media | QE_I10_media | IDADE_media | CO_TURNO_GRADUACAO_4 | NT_GER_c |
|---|---|---|---|---|---|---|---|
| privadas | 0.13 | 1.96 | 2.71 | 2.72 | 26.45 | 0.87 | -1.78 |
| públicas | -0.15 | 1.94 | 2.7 | 2.42 | 26.63 | 0.22 | 3.03 |


## 2. Valores ausentes nos 161 cursos (linhas = inscritos dos cursos)

| arquivo | item | linhas | sem resposta | % sem resposta | 7 ou 8 (percepção) |
|---|---|---|---|---|---|
| arq17 | QE_I11 | 5848 | 846 | 14.5 | — |
| arq19 | QE_I13 | 5848 | 847 | 14.5 | — |
| arq21 | QE_I15 | 5848 | 846 | 14.5 | — |
| arq14 | QE_I08 | 5848 | 846 | 14.5 | — |
| arq15 | QE_I09 | 5848 | 847 | 14.5 | — |
| arq16 | QE_I10 | 5848 | 847 | 14.5 | — |
| arq10 | QE_I04 | 5848 | 847 | 14.5 | — |
| arq18 | QE_I12 | 5848 | 847 | 14.5 | — |
| arq25 | QE_I19 | 5848 | 846 | 14.5 | — |
| arq30 | QE_I24 | 5848 | 846 | 14.5 | — |
| arq2 | CO_TURNO_GRADUACAO | 5848 | 0 | 0.0 | — |
| arq4 | QE_I57 | 5848 | 846 | 14.5 | 52 |
| arq4 | QE_I63 | 5848 | 846 | 14.5 | 96 |

