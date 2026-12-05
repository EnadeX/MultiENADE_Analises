"""
E2b — Os nove algoritmos nas condições finais (não é reconstrução: é complemento).

Mesmas grades do E2, mas com o que o artigo usa hoje: as 14 variáveis do sistema
(PCA econômica ajustada dentro de cada divisão), alvo NT_GER_c (nota centrada pela
média nacional da área), treino ponderado por QT_ALUNOS e as mesmas 50 divisões
da validação do sistema (5 partes x 10 repetições, sementes 0 a 9).
A grade é escolhida nas mesmas 50 divisões, o que favorece igualmente todos os
algoritmos; serve para comparar, não para estimar o R² de um deles.
"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.model_selection import GridSearchCV, KFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

import _comum as c
import _exploracao as ex
from e2_algoritmos import ALGORITMOS, ESCALA, SEM_PESO  # noqa: E402  (só as grades)

mr, _, _ = c.importar_backend()
df = c.base_regressao(mr)
x, y, _ = mr._entradas_e_alvo(df)
w = df["QT_ALUNOS"].to_numpy()
divisoes = [s for r in range(10) for s in KFold(5, shuffle=True, random_state=r).split(x)]

linhas = []
por_divisao = {}
for nome, (est, grade) in ALGORITMOS.items():
    econ = Pipeline([("padroniza", StandardScaler()), ("pca", PCA(n_components=2, random_state=42))])
    pre = ColumnTransformer([("direto", "passthrough", mr.COLUNAS_DIRETAS), ("econ", econ, mr.COLUNAS_ECONOMICAS)])
    passos = [("pre", pre)] + ([("esc", StandardScaler())] if nome in ESCALA else []) + [("m", est)]
    gs = GridSearchCV(Pipeline(passos), {f"m__{k}": v for k, v in grade.items()}, cv=divisoes, scoring="r2")
    kw = {} if nome in SEM_PESO else {"m__sample_weight": w}
    gs.fit(x, y, **kw)
    i = gs.best_index_
    notas = np.array([gs.cv_results_[f"split{k}_test_score"][i] for k in range(len(divisoes))])
    por_divisao[nome] = notas
    params = {k.replace("m__", ""): v for k, v in gs.best_params_.items()}
    linhas.append(pd.Series({"R² médio (50 divisões)": notas.mean(), "Desvio": notas.std(),
                             "Melhores parâmetros": ", ".join(f"{k}={v}" for k, v in params.items()) or "—"},
                            name=nome))
    print(nome, round(notas.mean(), 3), round(notas.std(), 3), params)

tab = pd.DataFrame(linhas).sort_values("R² médio (50 divisões)", ascending=False)
tab.index.name = "Algoritmo"

# Critério da seção 3.8 do artigo: A supera B se o ganho médio for >= 0,05
# e positivo em pelo menos 40 das 50 divisões; senão, empate.
rf = por_divisao["Random Forest"]
pares = []
for nome, notas in por_divisao.items():
    if nome == "Random Forest":
        continue
    ganho = rf - notas
    supera = ganho.mean() >= 0.05 and (ganho > 0).sum() >= 40
    pares.append(pd.Series({"Ganho médio do RF": ganho.mean(),
                            "Divisões em que o RF fica à frente": f"{(ganho > 0).sum()} de 50",
                            "Pelo critério do artigo": "RF supera" if supera else "empate"}, name=nome))
pares = pd.DataFrame(pares).sort_values("Ganho médio do RF")
pares.index.name = "Comparado com"
print(pares)
ex.gravar("e2b_algoritmos_condicoes_finais.md", "E2b — Os nove algoritmos nas condições finais", [
    ("Referência: Random Forest de produção (200 árvores, profundidade 5, folha 2) = 0,488 ± 0,140; "
     "modelo linear 3L do artigo = 0,36 ± 0,26.", tab),
    ("Random Forest contra cada algoritmo, pelo critério da seção 3.8 do artigo "
     "(ganho médio >= 0,05 e positivo em >= 40 das 50 divisões).", pares)])
