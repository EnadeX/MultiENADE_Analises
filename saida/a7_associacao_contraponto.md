# A7 — Associação como contraponto

Resultado: **tudo conferido**

| Conferência | Status | Detalhe |
|---|---|---|
| Pipeline reproduz as 50 regras publicadas | **OK** | 4657 alunos, 169 cursos; 2417 → 377 → 50 regras |
| 4 regras com desempenho na condição e 0 na conclusão | **OK** |  |

Em **todas** as 2417 regras: 10 com desempenho na conclusão; 1672 na condição.

## Regras com desempenho na CONCLUSÃO que o filtro de publicação corta

Entre as 377 regras simples (≤ 3 itens), 10 têm desempenho na conclusão. Nenhuma entra nas 50 publicadas porque o corte é por lift (menor lift publicado = 1.902). Proporção de alunos na faixa alta = 41.5%.

| condição | conclusão | suporte | confiança | lift |
|---|---|---|---|---|
| metodologia_inovadora_4, oportunidades_ic_6 | desempenho_desempenho_alto | 0.031 | 0.584 | 1.405 |
| oportunidades_ic_6, profs_disponibilidade_5 | desempenho_desempenho_alto | 0.052 | 0.581 | 1.4 |
| infra_salas_5, oportunidades_ic_6 | desempenho_desempenho_alto | 0.051 | 0.561 | 1.35 |
| professores_dominio_6, profs_disponibilidade_5 | desempenho_desempenho_alto | 0.046 | 0.546 | 1.315 |
| oportunidades_ic_6, professores_dominio_5 | desempenho_desempenho_alto | 0.057 | 0.54 | 1.3 |
| formacao_critica_5, oportunidades_ic_6 | desempenho_desempenho_alto | 0.047 | 0.535 | 1.289 |
| metodologia_inovadora_6, profs_disponibilidade_5 | desempenho_desempenho_alto | 0.039 | 0.524 | 1.263 |
| infra_salas_5, professores_dominio_6 | desempenho_desempenho_alto | 0.043 | 0.514 | 1.238 |
| metodologia_inovadora_5, oportunidades_ic_6 | desempenho_desempenho_alto | 0.048 | 0.508 | 1.223 |
| formacao_critica_6, profs_disponibilidade_5 | desempenho_desempenho_alto | 0.042 | 0.5 | 1.204 |


## Lift de cada item em cada faixa de desempenho do curso

Lift = proporção do nível dentro da faixa ÷ proporção geral (1 = sem associação).

| item | nível | proporção geral | lift em baixo | lift em medio | lift em alto |
|---|---|---|---|---|---|
| QE_I57: professores demonstraram domínio dos conteúdos | 5.0 | 0.296 | 0.979 | 0.959 | 1.043 |
| QE_I57: professores demonstraram domínio dos conteúdos | 6.0 | 0.501 | 0.939 | 1.016 | 1.034 |
| QE_I61: infraestrutura das salas de aula adequada | 5.0 | 0.251 | 1.012 | 0.951 | 1.025 |
| QE_I61: infraestrutura das salas de aula adequada | 6.0 | 0.482 | 1.033 | 1.096 | 0.91 |
| QE_I34: curso desenvolveu o pensamento crítico | 5.0 | 0.256 | 1.061 | 0.935 | 1.0 |
| QE_I34: curso desenvolveu o pensamento crítico | 6.0 | 0.488 | 0.934 | 1.079 | 0.994 |
| QE_I44: oportunidades de iniciação científica | 5.0 | 0.221 | 1.041 | 0.937 | 1.013 |
| QE_I44: oportunidades de iniciação científica | 6.0 | 0.506 | 0.839 | 1.014 | 1.107 |
| QE_I30: experiências de aprendizagem inovadoras | 5.0 | 0.237 | 1.012 | 1.008 | 0.986 |
| QE_I30: experiências de aprendizagem inovadoras | 6.0 | 0.438 | 0.946 | 1.037 | 1.014 |
| QE_I56: professores disponíveis fora do horário das aulas | 5.0 | 0.262 | 0.969 | 0.917 | 1.08 |
| QE_I56: professores disponíveis fora do horário das aulas | 6.0 | 0.47 | 1.009 | 1.073 | 0.944 |


## As 4 regras com "desempenho_baixo" na condição: a faixa acrescenta algo?

Confiança = P(conclusão | condição). Se a confiança é parecida nas três faixas, a faixa acrescenta pouco: a regra é sobre a relação entre os itens. A faixa baixa só empurra a confiança um pouco acima do corte de 0,5, e por isso a regra aparece com ela.

| regra | lift publicado | confiança sem a faixa | lift sem a faixa | confiança em baixo | confiança em medio | confiança em alto |
|---|---|---|---|---|---|---|
| metodologia_inovadora_5 → formacao_critica_5 | 2.127 | 0.471 | 1.84 | 0.544 | 0.451 | 0.43 |
| oportunidades_ic_5 → profs_disponibilidade_5 | 1.997 | 0.472 | 1.803 | 0.523 | 0.463 | 0.44 |
| profs_disponibilidade_5 → professores_dominio_5 | 1.957 | 0.538 | 1.815 | 0.58 | 0.551 | 0.503 |
| professores_dominio_5 → profs_disponibilidade_5 | 1.937 | 0.475 | 1.815 | 0.507 | 0.465 | 0.46 |

Alunos por faixa: desempenho_baixo: 1407; desempenho_medio: 1316; desempenho_alto: 1934


## Alunos com a mesma resposta nos 6 itens

- 24.8% dos 4657 alunos (1154)
- Resposta repetida (proporção entre eles): 1 = 1.7%, 2 = 0.3%, 3 = 1.7%, 4 = 5.3%, 5 = 8.6%, 6 = 82.3%
- Por faixa: desempenho_baixo 28.2%, desempenho_medio 28.6%, desempenho_alto 19.7%

| Faixas por área para os 169 cursos | **OK** |  |

## Critério C9: faixas de desempenho calculadas dentro de cada área (NT_GER_c)

Cursos por faixa, atual × por área:

| faixa atual ↓ / por área → | desempenho_alto | desempenho_baixo | desempenho_medio | Total |
|---|---|---|---|---|
| desempenho_alto | 52 | 0 | 4 | 56 |
| desempenho_baixo | 0 | 46 | 11 | 57 |
| desempenho_medio | 4 | 11 | 41 | 56 |
| Total | 56 | 57 | 56 | 169 |

Regras: 2413 → 377 → 50. Com desempenho na conclusão: 0 nas 50 publicáveis (9 em todas). Regras publicáveis com desempenho na condição:

- desempenho_desempenho_baixo, metodologia_inovadora_5 → formacao_critica_5
- desempenho_desempenho_baixo, oportunidades_ic_5 → profs_disponibilidade_5
- desempenho_desempenho_baixo, professores_dominio_5 → profs_disponibilidade_5
- desempenho_desempenho_baixo, profs_disponibilidade_5 → professores_dominio_5

**O resultado não mudou** → a produção fica como está (L6).

| Critério C9 aplicado | **OK** | não mudou |

## Nível do curso (163 cursos com ≥ 5 respondentes)

Correlação de Spearman entre a proporção de alunos que concordam (5 ou 6) e a nota centrada do curso.

| item | Spearman com NT_GER_c |
|---|---|
| QE_I57: professores demonstraram domínio dos conteúdos | 0.117 |
| QE_I61: infraestrutura das salas de aula adequada | 0.019 |
| QE_I34: curso desenvolveu o pensamento crítico | 0.038 |
| QE_I44: oportunidades de iniciação científica | 0.315 |
| QE_I30: experiências de aprendizagem inovadoras | 0.011 |
| QE_I56: professores disponíveis fora do horário das aulas | 0.005 |

