# A1 — Clusters (partição corrigida B7) × categoria administrativa

Resultado: **tudo conferido**

| Conferência | Status | Detalhe |
|---|---|---|
| Todos os 161 cursos têm categoria (saída do A5) | **OK** |  |
| Partição B7 = solução de menor inércia do A2 (grupos 74 / 8 / 79) | **OK** |  |

## Da partição publicada (semente 42, n_init 10) para a corrigida (B7, n_init 50)

ARI entre as duas: 0.898

| publicado ↓ / B7 → | Desempenho Alto | Desempenho Baixo | Desempenho Médio | Total |
|---|---|---|---|---|
| Desempenho Alto | 73 | 0 | 0 | 73 |
| Desempenho Baixo | 0 | 72 | 0 | 72 |
| Desempenho Médio | 1 | 7 | 8 | 16 |
| Total | 74 | 79 | 8 | 161 |


## Cluster × categoria administrativa

| categoria | Desempenho Alto | Desempenho Baixo | Desempenho Médio | Total |
|---|---|---|---|---|
| Privada com fins lucrativos | 1 | 65 | 5 | 71 |
| Privada sem fins lucrativos | 0 | 13 | 3 | 16 |
| Pública Estadual | 18 | 0 | 0 | 18 |
| Pública Federal | 55 | 0 | 0 | 55 |
| Pública Municipal | 0 | 1 | 0 | 1 |
| Total | 74 | 79 | 8 | 161 |


## Cluster × tipo de instituição

| tipo | Desempenho Alto | Desempenho Baixo | Desempenho Médio | Total |
|---|---|---|---|---|
| Privada | 1 | 78 | 8 | 87 |
| Pública | 73 | 1 | 0 | 74 |
| Total | 74 | 79 | 8 | 161 |


## Cluster × área

| area | Desempenho Alto | Desempenho Baixo | Desempenho Médio | Total |
|---|---|---|---|---|
| Ciência da Computação (bacharelado) | 40 | 30 | 0 | 70 |
| Sistemas de Informação | 34 | 49 | 8 | 91 |
| Total | 74 | 79 | 8 | 161 |


## Cluster × região

| regiao | Desempenho Alto | Desempenho Baixo | Desempenho Médio | Total |
|---|---|---|---|---|
| Nordeste | 60 | 62 | 8 | 130 |
| Norte | 14 | 17 | 0 | 31 |
| Total | 74 | 79 | 8 | 161 |


## Cluster × modalidade

| modalidade | Desempenho Alto | Desempenho Baixo | Desempenho Médio | Total |
|---|---|---|---|---|
| EaD | 3 | 0 | 0 | 3 |
| Presencial | 71 | 79 | 8 | 158 |
| Total | 74 | 79 | 8 | 161 |


## Concordância entre a partição e o tipo de instituição

- ARI (partição × pública): **0.855**; NMI: 0.807
- ARI (partição × gratuito, QE_I11_A > 0,5): 0.877
- ARI (pública × gratuito): 0.975
- "Alto" coincide com "pública" em 98.8% dos 161 cursos
- Correlação QE_I11_A × pública: 0.986

Leitura pelo critério C6 (ARI ≥ 0,50 continua; 0,20–0,50 parcial; < 0,20 some): este é o valor **com** QE_I11; é a referência para o teste sem QE_I11 (A6).

| Referência C6 calculada (ARI com QE_I11) | **OK** | ARI = 0.855 |

## Silhouette (espaço padronizado do K-Means de produção, 23 variáveis)

- Partição B7: **0.212**
- Partição pública × privada: 0.186
- Partição gratuito × pago: 0.189
- Cursos com silhouette negativa (mal encaixados): 4

| cluster | mean | min | size |
|---|---|---|---|
| Desempenho Alto | 0.33 | 0.066 | 74.0 |
| Desempenho Baixo | 0.101 | -0.012 | 79.0 |
| Desempenho Médio | 0.211 | 0.009 | 8.0 |


## NT_GER por cluster

| cluster | cursos | alunos | NT_GER média simples | NT_GER ponderada por alunos | desvio | mín | máx |
|---|---|---|---|---|---|---|---|
| Desempenho Alto | 74.0 | 2483.0 | 39.68 | 40.73 | 5.8 | 27.11 | 54.97 |
| Desempenho Baixo | 79.0 | 1864.0 | 35.25 | 34.28 | 5.94 | 24.53 | 50.27 |
| Desempenho Médio | 8.0 | 120.0 | 35.91 | 35.18 | 3.65 | 31.88 | 40.49 |

Por cluster × área:

| cluster | média — Ciência da Computação (bacharelado) | média — Sistemas de Informação | cursos — Ciência da Computação (bacharelado) | cursos — Sistemas de Informação |
|---|---|---|---|---|
| Desempenho Alto | 39.56 | 39.83 | 40.0 | 34.0 |
| Desempenho Baixo | 31.44 | 37.59 | 30.0 | 49.0 |
| Desempenho Médio | nan | 35.91 | nan | 8.0 |

Por cluster × tipo (média simples):

| cluster | Privada | Pública |
|---|---|---|
| Desempenho Alto | 31.06 | 39.8 |
| Desempenho Baixo | 35.35 | 27.83 |
| Desempenho Médio | 35.91 | nan |


## Perfil para os nomes (critério C8)

As 3 variáveis de entrada que mais distinguem cada cluster (média do cluster em desvios-padrão da média geral):

| cluster | variável | rótulo | diferença padronizada | média no cluster | média geral |
|---|---|---|---|---|---|
| Desempenho Alto | QE_I11_A | nenhum financiamento, curso gratuito | 1.07 | 0.959 | 0.443 |
| Desempenho Alto | QE_I11_B | nenhum financiamento, curso não gratuito | -0.77 | 0.003 | 0.152 |
| Desempenho Alto | QE_I11_E | FIES, apenas | -0.67 | 0.002 | 0.096 |
| Desempenho Baixo | QE_I11_A | nenhum financiamento, curso gratuito | -0.91 | 0.005 | 0.443 |
| Desempenho Baixo | QE_I11_B | nenhum financiamento, curso não gratuito | 0.78 | 0.303 | 0.152 |
| Desempenho Baixo | QE_I11_E | FIES, apenas | 0.64 | 0.185 | 0.096 |
| Desempenho Médio | QE_I11_D | ProUni parcial, apenas | 3.9 | 0.413 | 0.033 |
| Desempenho Médio | QE_I11_F | ProUni parcial e FIES | 3.41 | 0.289 | 0.021 |
| Desempenho Médio | QE_I15_D | ação afirmativa: ter estudado em escola pública ou particular com bolsa | 2.03 | 0.318 | 0.113 |

Variáveis de entrada (proporção de alunos do curso em cada resposta): QE_I63 = "Os ambientes e equipamentos destinados às aulas práticas foram adequados ao curso" (1 a 6); QE_I15 = ingresso por ação afirmativa; QE_I11 = bolsa ou financiamento das mensalidades. Rótulos do dicionário do INEP.

