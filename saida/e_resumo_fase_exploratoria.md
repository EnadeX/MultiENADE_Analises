# Reconstrução da fase exploratória — resumo (2026-12-05)

Os scripts originais da fase exploratória (`exploracao_*.py`) foram apagados sem nunca terem sido versionados. Os scripts `e*.py` refazem cada etapa nas condições descritas nos registros `EnadeX_Backend/multi_enade/EXPLORACAO_MODELO_{REGRESSAO,CLUSTERS,ASSOCIACAO}.md` (módulo comum: `scripts/_exploracao.py`). Cada saída traz, ao lado, o número do registro e, quando cabe, a validação repetida da fase de verificação (5 partes × 10 repetições), que a fase exploratória não usava.

Ambiente: Python 3.15, numpy 2.4.2, pandas 3.0.1, scikit-learn 1.9.1, mlxtend 0.25.0 (`.venv` do backend recriado; o antigo, do Python 3.14, ficou em `.venv_py314_antigo`). Conferência do ambiente: o modelo de produção reproduz 0,488 ± 0,139.

## Fidelidade da reconstrução

| Etapa | Script | Bate com o registro? |
|---|---|---|
| Ponto de partida (4 variáveis) | `e1_ponto_de_partida.py` | **Não** com o filtro corrigido (CV 0,12; teste 0,03). **Sim, aproximadamente,** com o filtro antigo, que descartava o "concordo totalmente" (CV −0,155; teste 0,207 × registro −0,139; 0,261) |
| Etapa 1 e decomposição C/D | `e1_ponto_de_partida.py` | Não exatamente (D: 0,221 / 0,488 × 0,178 / 0,443) |
| Etapa 2, nove algoritmos | `e2_algoritmos.py` | Não (RF: 0,222 / 0,481 × 0,282 / 0,451) |
| Etapa 3, dispersão × institucional | `e3_dispersao_institucional.py` | **Sim**, na terceira casa decimal |
| Etapa 4, mais dez variáveis | `e4_mais_variaveis.py` | **Sim** (0,344 / 0,465 × 0,345 / 0,463) |
| Etapa 5, tamanho do conjunto | `e5_tamanho_selecao.py` | **Sim**; as 15 variáveis saem idênticas e na mesma ordem |
| Etapa 6, nacional × regional | `e6_nacional_regional.py` | **Sim** (0,399 / 0,481 e 0,445 / 0,462) |
| Etapa 7, PCA econômica | `e7_pca_economico.py` | **Sim** |
| Etapa 8, PCA em outros grupos | `e8_pca_grupos.py` | **Sim** nos componentes e na variância; ganhos pequenos como no registro |
| Agrupamento | `ec_exploracao_clusters.py` | **Sim** (silhouettes idênticos) |
| Associação | `ea_exploracao_associacao.py` | **Sim** (grade, metades 13/9/6 e funil 2.417/377/50/4); só a célula 0,03/0,3 difere (400 × 241) |

Leitura: da etapa 3 em diante a base é a mesma da época. As etapas 1 e 2 e o ponto de partida foram medidos numa base anterior, provavelmente ainda com o filtro antigo de `QE_I63`/`QE_I57` (hipótese sustentada pelo cenário A').

## As decisões se sustentam?

| Decisão | Resultado | Situação |
|---|---|---|
| O ganho veio das variáveis, não dos hiperparâmetros | Hiperparâmetro: +0,009 de CV; trocar as variáveis: de 0,12 para 0,18–0,22 de CV e de 0,03 para 0,49 de teste | **Se sustenta** |
| Random Forest entre nove algoritmos | Com as 13 variáveis da época, KNN, SVR e Elastic Net ficaram no mesmo nível ou acima na CV. Nas condições finais (`e2b`), o RF fica em 1º (0,490), mas pelo critério do artigo **só supera a árvore isolada** (0,23; à frente em 49 de 50). Contra KNN (0,477), Gradient Boosting (0,462), SVR e os lineares (0,36–0,44), é empate: fica à frente em 31 a 39 das 50 divisões, como o 3L da seção 4.4 | **Se sustenta só em parte**: o RF tem a maior média, mas não se distingue dos outros pelo critério. Mantido pela média, por ser o algoritmo do sistema e pelo SHAP para árvores |
| 15 variáveis | Idêntico ao registro; 15 é o melhor tamanho também na CV repetida (0,388) | **Se sustenta** |
| Treinar só com Norte e Nordeste | Na divisão única, o regional ganha (0,481 × 0,462). Em 50 divisões, o **nacional é melhor** (0,418 × 0,388; o regional ganha em 17 de 50) | **Não se sustenta** (decisão de escopo; não está no artigo) |
| PCA só nas 3 econômicas, 2 componentes | 0,420 na CV repetida, contra 0,388 da produção e no máximo 0,407 do bloco misto | **Se sustenta** |
| Não condensar outros grupos | Ganhos entre −0,003 e +0,003 na CV repetida | **Se sustenta** |
| Tirar a nota do agrupamento; acrescentar o financiamento | Idêntico ao registro (0,133 → 0,142 → 0,211). A diferença de nota 2,2 → 5,0 é da partição de ótimo local; com 50 inicializações, a diferença é de 4,4 | **Se sustenta** |
| Associação: 0,03 / 0,5 e validação em metades | Idêntico ao registro | **Se sustenta** |
