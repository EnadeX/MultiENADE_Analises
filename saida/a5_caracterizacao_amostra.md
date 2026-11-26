# A5 — Caracterização da amostra

Resultado: **tudo conferido**

| Conferência | Status | Detalhe |
|---|---|---|
| Funil: regressão = 161 cursos e 4.464 alunos | **OK** | (4464, 161) |
| Funil: agrupamento = 161 cursos e 4.467 alunos | **OK** | (4467, 161) |
| Funil: associação = 169 cursos e 4.657 alunos | **OK** | (4657, 169) |
| Composição: todos os 161 cursos encontrados no arq1 | **OK** |  |

## Funil de alunos e cursos

| etapa | alunos | cursos |
|---|---|---|
| Inscritos nos grupos 4004 e 4006, Brasil (arq1) | 25522 | 753 |
| Inscritos no recorte Norte + Nordeste (arq1) | 6303 | 190 |
| Presentes com resultado válido (TP_PRES = 555) | 4498 | 176 |
| Com NT_GER preenchida | 4491 | 169 |
| Com NT_GER > 0 | 4488 | 169 |
| Regressão: cursos com ≥ 5 alunos (NT_GER > 0) | 4464 | 161 |
| Agrupamento: cursos com ≥ 5 alunos (NT_GER preenchida, inclui zeros) | 4467 | 161 |
| Associação: alunos com os 6 itens válidos, em cursos com faixa de desempenho (sem piso) | 4657 | 169 |


Presença no exame, recorte Norte + Nordeste (arq3):

| TP_PRES | alunos |
|---|---|
| 555 = Presente com resultado válido | 4498 |
| 222 = Ausente | 1376 |
| 556 = Presente com resultado desconsiderado pela Aplicadora | 402 |
| 334 = Eliminado por participação indevida | 21 |
| 444 = Ausente devido a dupla graduação | 6 |


## Composição dos 161 cursos modelados

Por categoria administrativa:

| categoria | Ciência da Computação (bacharelado) | Sistemas de Informação | Total |
|---|---|---|---|
| Privada com fins lucrativos | 24 | 47 | 71 |
| Privada sem fins lucrativos | 5 | 11 | 16 |
| Pública Estadual | 12 | 6 | 18 |
| Pública Federal | 28 | 27 | 55 |
| Pública Municipal | 1 | 0 | 1 |
| Total | 70 | 91 | 161 |


Por tipo de instituição:

| tipo | Ciência da Computação (bacharelado) | Sistemas de Informação | Total |
|---|---|---|---|
| Privada | 29 | 58 | 87 |
| Pública | 41 | 33 | 74 |
| Total | 70 | 91 | 161 |


Por organização acadêmica:

| organizacao | Ciência da Computação (bacharelado) | Sistemas de Informação | Total |
|---|---|---|---|
| Centro Universitário | 14 | 34 | 48 |
| Faculdade | 10 | 17 | 27 |
| Instituto Federal de Educação, Ciência e Tecnologia | 5 | 8 | 13 |
| Universidade | 41 | 32 | 73 |
| Total | 70 | 91 | 161 |


Por região:

| regiao | Ciência da Computação (bacharelado) | Sistemas de Informação | Total |
|---|---|---|---|
| Nordeste | 57 | 73 | 130 |
| Norte | 13 | 18 | 31 |
| Total | 70 | 91 | 161 |


Por UF:

| uf | Ciência da Computação (bacharelado) | Sistemas de Informação | Total |
|---|---|---|---|
| AC | 0 | 2 | 2 |
| AL | 4 | 5 | 9 |
| AM | 4 | 4 | 8 |
| AP | 2 | 0 | 2 |
| BA | 4 | 21 | 25 |
| CE | 12 | 14 | 26 |
| MA | 4 | 6 | 10 |
| PA | 1 | 2 | 3 |
| PB | 7 | 3 | 10 |
| PE | 13 | 10 | 23 |
| PI | 6 | 7 | 13 |
| RN | 5 | 3 | 8 |
| RO | 1 | 4 | 5 |
| RR | 2 | 1 | 3 |
| SE | 2 | 4 | 6 |
| TO | 3 | 5 | 8 |
| Total | 70 | 91 | 161 |


Por modalidade:

| modalidade | Ciência da Computação (bacharelado) | Sistemas de Informação | Total |
|---|---|---|---|
| EaD | 0 | 3 | 3 |
| Presencial | 70 | 88 | 158 |
| Total | 70 | 91 | 161 |


## Alunos por curso (161 cursos da regressão)

|  | count | mean | std | min | 25% | 50% | 75% | max |
|---|---|---|---|---|---|---|---|---|
| alunos por curso | 161.0 | 27.7 | 22.1 | 5.0 | 13.0 | 20.0 | 36.0 | 123.0 |


## NT_GER por área e tipo de instituição (média simples das médias dos cursos)

| área — tipo | cursos | media | desvio |
|---|---|---|---|
| Ciência da Computação (bacharelado) — Privada | 29.0 | 31.56 | 5.91 |
| Ciência da Computação (bacharelado) — Pública | 41.0 | 39.32 | 6.62 |
| Sistemas de Informação — Privada | 58.0 | 37.27 | 4.59 |
| Sistemas de Informação — Pública | 33.0 | 40.1 | 4.8 |

| área | Privada | Pública | diferença (pública − privada) |
|---|---|---|---|
| Ciência da Computação (bacharelado) | 31.56 | 39.32 | 7.76 |
| Sistemas de Informação | 37.27 | 40.1 | 2.83 |

