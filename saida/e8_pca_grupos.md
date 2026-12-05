# E8 — PCA em outros grupos de perguntas

Reconstrução da fase exploratória (ver `_exploracao.py`): não é o script original.

Referência: o ganho da PCA econômica na etapa 7 foi de +0,024 de CV (0,399 → 0,423) e +0,032 na CV repetida (0,388 → 0,420).

| Grupo | Variáveis (colunas) | CV (treino, 5 partes) | Teste (33 cursos) | CV repetida 10x5 (161) | Componentes (variância) | Ganho de CV | Ganho na CV repetida | Registro (ganho) |
|---|---|---|---|---|---|---|---|---|
| Base: 14 variáveis | 14 | 0,423 | 0,499 | 0,420 ± 0,143 | — | — | — | base 0,317 |
| Escolaridade dos pais | 14 | 0,422 | 0,497 | 0,417 ± 0,142 | 1 (88%) | -0,001 | -0,003 | +0,012 |
| Professores e didática | 14 | 0,412 | 0,509 | 0,419 ± 0,144 | 1 (81%) | -0,011 | -0,001 | −0,005 |
| Infraestrutura | 16 | 0,417 | 0,512 | 0,422 ± 0,141 | 2 (88%) | -0,006 | +0,002 | −0,002 |
| Formação e currículo | 15 | 0,430 | 0,490 | 0,420 ± 0,142 | 1 (86%) | +0,007 | +0,000 | +0,001 |
| Oportunidades extracurriculares | 16 | 0,438 | 0,501 | 0,423 ± 0,145 | 2 (87%) | +0,015 | +0,003 | +0,010 |
| Os cinco juntos | 19 | 0,430 | 0,517 | 0,422 ± 0,144 | 7 | +0,007 | +0,002 | +0,018 |
