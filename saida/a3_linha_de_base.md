# A3 — Linha de base (análise tradicional na mesma validação da escada)

Resultado: **tudo conferido**

| Conferência | Status | Detalhe |
|---|---|---|
| Base com 161 cursos e as 3 variáveis econômicas brutas | **OK** |  |
| Microdados nacionais reproduzem NT_GER e QT_ALUNOS dos 161 cursos | **OK** | maior diferença: nota 0.00e+00, alunos 0 |
| PCA refeito das variáveis brutas reproduz PCA_ECON_1/2 de produção | **OK** | |correlação| = 1.000000, 1.000000 |
| Todos os cursos com área e tipo | **OK** |  |

## Parâmetros nacionais por área (C1)

Brasil inteiro, cursos com ≥ 5 alunos com NT_GER > 0. Média e desvio são das **médias dos cursos** (como no Conceito Enade). A média ponderada por alunos aparece só para comparação.

| CO_GRUPO | cursos | alunos | media_NT_GER | desvio_NT_GER | media_NT_GER_ponderada_alunos | media_NT_FG | desvio_NT_FG | media_NT_CE | desvio_NT_CE |
|---|---|---|---|---|---|---|---|---|---|
| 4004 (CC) | 304.0 | 9938.0 | 35.61 | 7.72 | 36.95 | 36.8 | 6.39 | 35.2 | 8.53 |
| 4006 (SI) | 364.0 | 8501.0 | 37.91 | 5.05 | 38.29 | 34.3 | 5.87 | 39.1 | 5.31 |


## Análise tradicional (alvo principal NT_GER_c, em pontos acima/abaixo da média nacional da área)

Por tipo de instituição:

| tipo | cursos | media | desvio |
|---|---|---|---|
| Privada | 87.0 | -1.78 | 5.29 |
| Pública | 74.0 | 3.03 | 5.89 |

Por área:

| area | cursos | media | desvio |
|---|---|---|---|
| Ciência da Computação (bacharelado) | 70.0 | 0.49 | 7.38 |
| Sistemas de Informação | 91.0 | 0.38 | 4.84 |

Por área × tipo:

| area_tipo | cursos | media | desvio |
|---|---|---|---|
| Ciência — Privada | 29.0 | -4.05 | 5.91 |
| Ciência — Pública | 41.0 | 3.71 | 6.62 |
| Sistemas — Privada | 58.0 | -0.64 | 4.59 |
| Sistemas — Pública | 33.0 | 2.19 | 4.8 |

Por turno:

| turno | cursos | media | desvio |
|---|---|---|---|
| noturno (maioria) | 93.0 | -1.25 | 5.14 |
| não noturno | 68.0 | 2.72 | 6.48 |

Por região:

| regiao | cursos | media | desvio |
|---|---|---|---|
| Nordeste | 130.0 | 0.86 | 5.97 |
| Norte | 31.0 | -1.37 | 6.18 |

Parte da variação explicada só por "pública" na amostra inteira (η², dentro da amostra; o número comparável com o modelo é o da validação cruzada, abaixo):

- NT_GER_c (principal: pontos acima/abaixo da média nacional da área): 0.158
- NT_GER_z (R1: z-score nacional por área): 0.142
- NT_FGCE_z (R2: FG e CE padronizados separadamente, 25% / 75%): 0.140
- NT_GER (R3: nota bruta): 0.122


## Efeito público × privado por área, na formação geral e no componente específico (C10, G2)

Média simples das médias dos cursos, em pontos.

Amostra (161 cursos, Norte + Nordeste):

| área | nota | pública | privada | diferença | n púb/priv |
|---|---|---|---|---|---|
| CC | NT_GER | 39.32 | 31.56 | 7.76 | 41/29 |
| CC | NT_FG | 39.76 | 35.02 | 4.74 | 41/29 |
| CC | NT_CE | 39.16 | 30.4 | 8.76 | 41/29 |
| SI | NT_GER | 40.1 | 37.27 | 2.83 | 33/58 |
| SI | NT_FG | 36.9 | 32.09 | 4.81 | 33/58 |
| SI | NT_CE | 41.15 | 38.98 | 2.17 | 33/58 |

Brasil (668 cursos de CC e SI com ≥ 5 alunos):

| área | nota | pública | privada | diferença | n púb/priv |
|---|---|---|---|---|---|
| CC | NT_GER | 40.83 | 32.12 | 8.71 | 122/182 |
| CC | NT_FG | 40.51 | 34.31 | 6.2 | 122/182 |
| CC | NT_CE | 40.92 | 31.37 | 9.55 | 122/182 |
| SI | NT_GER | 39.91 | 37.06 | 2.85 | 109/255 |
| SI | NT_FG | 37.07 | 33.11 | 3.96 | 109/255 |
| SI | NT_CE | 40.84 | 38.36 | 2.47 | 109/255 |


## Escada, degraus 0 a 3 (validação cruzada 10 × 5, mesmas dobras)

R² e MAE fora da dobra; PCA econômico ajustado dentro de cada dobra; treino ponderado por alunos. MAE na unidade do alvo (pontos para NT_GER_c e NT_GER; desvios para os z).

| alvo | degrau | r2_media | r2_desvio | mae_media |
|---|---|---|---|---|
| NT_FGCE_z | 0: média (nenhuma variável) | -0.076 | 0.1 | 0.743 |
| NT_FGCE_z | 1: só "pública" (linear) | 0.057 | 0.184 | 0.682 |
| NT_FGCE_z | 2: "pública" + PCA_ECON_1/2 (linear) | 0.297 | 0.148 | 0.573 |
| NT_FGCE_z | 3: 14 variáveis (Random Forest de produção) | 0.441 | 0.141 | 0.522 |
| NT_GER | 0: média (nenhuma variável) | -0.07 | 0.093 | 4.966 |
| NT_GER | 1: só "pública" (linear) | 0.021 | 0.196 | 4.763 |
| NT_GER | 2: "pública" + PCA_ECON_1/2 (linear) | 0.231 | 0.167 | 4.174 |
| NT_GER | 3: 14 variáveis (Random Forest de produção) | 0.415 | 0.146 | 3.732 |
| NT_GER_c | 0: média (nenhuma variável) | -0.083 | 0.115 | 4.922 |
| NT_GER_c | 1: só "pública" (linear) | 0.058 | 0.208 | 4.529 |
| NT_GER_c | 2: "pública" + PCA_ECON_1/2 (linear) | 0.314 | 0.149 | 3.862 |
| NT_GER_c | 3: 14 variáveis (Random Forest de produção) | 0.488 | 0.141 | 3.381 |
| NT_GER_z | 0: média (nenhuma variável) | -0.077 | 0.102 | 0.788 |
| NT_GER_z | 1: só "pública" (linear) | 0.059 | 0.183 | 0.721 |
| NT_GER_z | 2: "pública" + PCA_ECON_1/2 (linear) | 0.294 | 0.148 | 0.606 |
| NT_GER_z | 3: 14 variáveis (Random Forest de produção) | 0.437 | 0.138 | 0.554 |


## Vereditos (critério C3: ΔR² médio ≥ 0,05 e positivo em ≥ 40 de 50 dobras)

| alvo | comparação | ΔR² médio | desvio | dobras com ganho | veredito |
|---|---|---|---|---|---|
| NT_GER_c | 1 vs 0 | 0.141 | 0.215 | 37/50 | empate |
| NT_GER_c | 2 vs 1 | 0.255 | 0.186 | 46/50 | ganho conta |
| NT_GER_c | 3 vs 2 | 0.175 | 0.113 | 46/50 | ganho conta |
| NT_GER_c | 3 vs 1 | 0.43 | 0.171 | 50/50 | ganho conta |
| NT_GER_z | 1 vs 0 | 0.136 | 0.193 | 36/50 | empate |
| NT_GER_z | 2 vs 1 | 0.235 | 0.162 | 48/50 | ganho conta |
| NT_GER_z | 3 vs 2 | 0.143 | 0.111 | 44/50 | ganho conta |
| NT_GER_z | 3 vs 1 | 0.378 | 0.152 | 50/50 | ganho conta |
| NT_FGCE_z | 1 vs 0 | 0.133 | 0.195 | 36/50 | empate |
| NT_FGCE_z | 2 vs 1 | 0.24 | 0.164 | 48/50 | ganho conta |
| NT_FGCE_z | 3 vs 2 | 0.143 | 0.111 | 44/50 | ganho conta |
| NT_FGCE_z | 3 vs 1 | 0.384 | 0.154 | 50/50 | ganho conta |
| NT_GER | 1 vs 0 | 0.091 | 0.204 | 34/50 | empate |
| NT_GER | 2 vs 1 | 0.211 | 0.178 | 45/50 | ganho conta |
| NT_GER | 3 vs 2 | 0.184 | 0.114 | 49/50 | ganho conta |
| NT_GER | 3 vs 1 | 0.394 | 0.157 | 50/50 | ganho conta |


## Cenário do critério C4 (alvo principal)

**não previsto no C4**: pelo critério C3, a categoria sozinha empata com a média (ganho médio de R² acima de 0,05, mas instável entre as dobras). Os degraus seguintes: 2 vs 1 = ganho conta; 3 vs 2 = ganho conta; 3 vs 1 = ganho conta

Os degraus 3L, 4 e 5 (efeito do modelo, de CO_CATEGAD e das substitutas) ficam para o A8.


Critério C10 (o veredito do degrau 1 muda entre o alvo principal e R1/R2?): **não muda**.


## Sensibilidade: degraus 0 e 1 treinados SEM pesos (só leitura; o critério C2 continua com pesos)

| alvo | degrau | r2_media | r2_desvio | mae_media |
|---|---|---|---|---|
| NT_GER_c | 0u | -0.053 | 0.072 | 4.842 |
| NT_GER_c | 1u | 0.088 | 0.148 | 4.433 |

| alvo | comparação | ΔR² médio | desvio | dobras com ganho | veredito |
|---|---|---|---|---|---|
| NT_GER_c | 1u vs 0u | 0.141 | 0.144 | 42/50 | ganho conta |


## Teto de ruído (C2)

Parte da variância das médias dos cursos que é só ruído de amostragem (variância dentro do curso / n de alunos). R² máximo alcançável:

- NT_GER_c: 0.820
- NT_GER_z: 0.776
- NT_GER: 0.826
- NT_FGCE_z: não calculado (exigiria a covariância entre FG e CE dentro do curso); deve ficar próximo do NT_GER_z.

| Ponte: o RF reproduz o R² publicado no teste de 33 cursos | **OK** |  |

## Ponte com o número publicado (um único teste de 33 cursos, semente 42, nota bruta)

Só para ligar ao 0,498 do artigo atual; o número principal passa a ser o da validação repetida.

| previsão | R² | MAE (pontos) |
|---|---|---|
| média geral do treino | -0.008 | 4.36 |
| média do tipo de instituição (treino) | 0.129 | 3.81 |
| Random Forest de produção (14 variáveis) | 0.498 | 3.03 |

