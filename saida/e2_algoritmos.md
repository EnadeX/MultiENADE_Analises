# E2 — Bateria de nove algoritmos

Reconstrução da fase exploratória (ver `_exploracao.py`): não é o script original.

Base: 161 cursos, 28 colunas (13 variáveis), NT_GER bruta. Registro: Random Forest CV 0,282 / teste 0,451 (sem peso: CV 0,204); lineares com teste entre 0,11 e 0,32.

| Algoritmo | Peso por estudantes | CV (treino, GridSearchCV) | Teste (33 cursos) | CV repetida 10x5 (161) | Melhores parâmetros |
|---|---|---|---|---|---|
| KNN (sem peso) | não | 0,280 | 0,408 | 0,298 ± 0,103 | n_neighbors=10, weights=distance |
| Random Forest | sim | 0,222 | 0,481 | 0,269 ± 0,127 | max_depth=None, min_samples_leaf=4, n_estimators=200 |
| SVR | sim | 0,207 | 0,398 | 0,264 ± 0,104 | C=0,1, epsilon=0,1 |
| Random Forest (sem peso) | não | 0,202 | 0,433 | 0,241 ± 0,112 | max_depth=3, min_samples_leaf=4, n_estimators=100 |
| Elastic Net | sim | 0,198 | 0,403 | 0,261 ± 0,083 | alpha=1, l1_ratio=0,5 |
| Lasso | sim | 0,150 | 0,379 | 0,199 ± 0,079 | alpha=1 |
| Gradient Boosting | sim | 0,033 | 0,492 | 0,249 ± 0,157 | learning_rate=0,05, max_depth=2, n_estimators=100 |
| Ridge | sim | -0,040 | 0,355 | 0,029 ± 0,333 | alpha=100 |
| Regressão linear | sim | -0,094 | 0,342 | -0,018 ± 0,372 | — |
| Árvore de decisão | sim | -0,115 | -0,124 | -0,036 ± 0,255 | max_depth=3, min_samples_leaf=8 |
