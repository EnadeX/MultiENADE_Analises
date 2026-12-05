# E2b — Os nove algoritmos nas condições finais

Reconstrução da fase exploratória (ver `_exploracao.py`): não é o script original.

Referência: Random Forest de produção (200 árvores, profundidade 5, folha 2) = 0,488 ± 0,140; modelo linear 3L do artigo = 0,36 ± 0,26.

| Algoritmo | R² médio (50 divisões) | Desvio | Melhores parâmetros |
|---|---|---|---|
| Random Forest | 0,490 | 0,138 | max_depth=5, min_samples_leaf=4, n_estimators=200 |
| KNN | 0,477 | 0,129 | n_neighbors=15, weights=distance |
| Gradient Boosting | 0,462 | 0,142 | learning_rate=0,05, max_depth=2, n_estimators=100 |
| SVR | 0,449 | 0,136 | C=0,1, epsilon=1 |
| Elastic Net | 0,435 | 0,139 | alpha=1, l1_ratio=0,2 |
| Lasso | 0,392 | 0,230 | alpha=0,1 |
| Ridge | 0,380 | 0,244 | alpha=100 |
| Regressão linear | 0,361 | 0,260 | — |
| Árvore de decisão | 0,230 | 0,241 | max_depth=5, min_samples_leaf=8 |

Random Forest contra cada algoritmo, pelo critério da seção 3.8 do artigo (ganho médio >= 0,05 e positivo em >= 40 das 50 divisões).

| Comparado com | Ganho médio do RF | Divisões em que o RF fica à frente | Pelo critério do artigo |
|---|---|---|---|
| KNN | 0,013 | 31 de 50 | empate |
| Gradient Boosting | 0,028 | 39 de 50 | empate |
| SVR | 0,041 | 38 de 50 | empate |
| Elastic Net | 0,054 | 38 de 50 | empate |
| Lasso | 0,098 | 34 de 50 | empate |
| Ridge | 0,110 | 35 de 50 | empate |
| Regressão linear | 0,129 | 36 de 50 | empate |
| Árvore de decisão | 0,260 | 49 de 50 | RF supera |
