"""
E2 — Etapa 2: bateria de nove algoritmos (reconstrução).

Registro (EXPLORACAO_MODELO_REGRESSAO.md, etapa 2): 9 algoritmos com GridSearchCV
de 5 partes sobre as 13 variáveis; Random Forest venceu com n_estimators=200,
max_depth=5, min_samples_leaf=2: CV 0,282 / teste 0,451 (com peso por QT_ALUNOS;
sem peso, CV 0,204); lineares com teste entre 0,11 e 0,32 e CV "chegando a negativo".

As grades originais não foram registradas; as grades abaixo são uma reconstrução
que contém os valores vencedores registrados. Modelos sensíveis à escala
(lineares, KNN, SVR) recebem padronização dentro do Pipeline. O KNN não aceita
peso por amostra e é treinado sem ele.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import ElasticNet, Lasso, LinearRegression, Ridge
from sklearn.base import clone
from sklearn.metrics import r2_score
from sklearn.model_selection import GridSearchCV, KFold
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor

import _exploracao as ex

ESCALA = {"Regressão linear", "Ridge", "Lasso", "Elastic Net", "KNN", "SVR"}
SEM_PESO = {"KNN"}
ALGORITMOS = {
    "Regressão linear": (LinearRegression(), {}),
    "Ridge": (Ridge(), {"alpha": [0.01, 0.1, 1, 10, 100]}),
    "Lasso": (Lasso(max_iter=50000), {"alpha": [0.001, 0.01, 0.1, 1]}),
    "Elastic Net": (ElasticNet(max_iter=50000), {"alpha": [0.01, 0.1, 1], "l1_ratio": [0.2, 0.5, 0.8]}),
    "Árvore de decisão": (DecisionTreeRegressor(random_state=42),
                          {"max_depth": [3, 5, 8, None], "min_samples_leaf": [2, 4, 8]}),
    "Random Forest": (RandomForestRegressor(min_samples_split=10, random_state=42),
                      {"n_estimators": [100, 200], "max_depth": [3, 5, None], "min_samples_leaf": [1, 2, 4]}),
    "Gradient Boosting": (GradientBoostingRegressor(random_state=42),
                          {"n_estimators": [100, 200], "learning_rate": [0.05, 0.1], "max_depth": [2, 3]}),
    "KNN": (KNeighborsRegressor(), {"n_neighbors": [3, 5, 10, 15], "weights": ["uniform", "distance"]}),
    "SVR": (SVR(), {"C": [0.1, 1, 10], "epsilon": [0.1, 1]}),
}


def montar_modelo(nome, est):
    return Pipeline([("esc", StandardScaler()), ("m", est)]) if nome in ESCALA else Pipeline([("m", est)])


def main():
    base = ex.montar(ex.ORIGINAIS + ex.NOVAS_ETAPA1)
    cols = ex.entradas(base)
    x, y, w = base[cols], base["NT_GER"], base["QT_ALUNOS"]
    tr, te = ex.dividir(base)

    linhas = []
    for nome, (est, grade) in ALGORITMOS.items():
        for peso in ([True, False] if nome == "Random Forest" else [nome not in SEM_PESO]):
            modelo = montar_modelo(nome, est)
            gs = GridSearchCV(modelo, {f"m__{k}": v for k, v in grade.items()}, cv=5, scoring="r2")
            fit_kw = {"m__sample_weight": w.iloc[tr].to_numpy()} if peso else {}
            gs.fit(x.iloc[tr], y.iloc[tr], **fit_kw)
            teste = r2_score(y.iloc[te], gs.predict(x.iloc[te]))
            # validação repetida da fase de verificação, com os melhores parâmetros
            r2 = []
            for s in range(10):
                for a, b in KFold(5, shuffle=True, random_state=s).split(x):
                    m = clone(gs.best_estimator_)
                    kw = {"m__sample_weight": w.iloc[a].to_numpy()} if peso else {}
                    m.fit(x.iloc[a], y.iloc[a], **kw)
                    r2.append(r2_score(y.iloc[b], m.predict(x.iloc[b])))
            params = {k.replace("m__", ""): v for k, v in gs.best_params_.items()}
            rotulo = nome + ("" if peso else " (sem peso)")
            linhas.append(pd.Series({"Peso por estudantes": "sim" if peso else "não",
                                     "CV (treino, GridSearchCV)": gs.best_score_,
                                     "Teste (33 cursos)": teste,
                                     "CV repetida 10x5 (161)": f"{np.mean(r2):.3f} ± {np.std(r2):.3f}",
                                     "Melhores parâmetros": ", ".join(f"{k}={v}" for k, v in params.items()) or "—"},
                                    name=rotulo))
            print(rotulo, round(gs.best_score_, 3), round(teste, 3), round(np.mean(r2), 3))

    tab = pd.DataFrame(linhas).sort_values("CV (treino, GridSearchCV)", ascending=False)
    tab.index.name = "Algoritmo"
    ex.gravar("e2_algoritmos.md", "E2 — Bateria de nove algoritmos", [
        (f"Base: {len(base)} cursos, {len(cols)} colunas (13 variáveis), NT_GER bruta. "
         "Registro: Random Forest CV 0,282 / teste 0,451 (sem peso: CV 0,204); lineares com teste entre 0,11 e 0,32.", tab),
    ])


if __name__ == "__main__":
    main()
