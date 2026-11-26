"""
Escada de modelos (critério C3, decisão L3) e validação cruzada repetida (C2).

- 10 × 5 dobras (KFold com shuffle, sementes 0 a 9); as MESMAS dobras para
  todos os degraus e alvos, para que as diferenças de R² sejam pareadas.
- O PCA econômico (QE_I08/09/10 → PCA_ECON_1/2) é ajustado DENTRO de cada dobra,
  só com os cursos de treino (correção B1, medida sem mexer em produção).
- Treino com pesos = número de alunos do curso, como em produção.
- Métrica: R² fora da dobra (não ponderado, como o R² publicado) e MAE.

Os degraus estão em DEGRAUS. O A3 roda a linha de base (0 a 2) e o 3 como
referência; o A8 roda a escada inteira.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import KFold
from sklearn.preprocessing import StandardScaler

import _comum as c

SEMENTES = range(10)
N_DOBRAS = 5
COLUNAS_ECON = ["QE_I08_media", "QE_I09_media", "QE_I10_media"]
SUBSTITUTAS = ["QE_I13_A", "QE_I13_B", "QE_I13_D", "CO_TURNO_GRADUACAO_4", "QE_I11_A", "QE_I12_A"]

# critério C3: um ganho conta se a média da diferença pareada for ≥ 0,05
# e a diferença for positiva em pelo menos 40 das 50 dobras
GANHO_MINIMO = 0.05
DOBRAS_MINIMAS = 40


def base_escada(mr) -> pd.DataFrame:
    """
    Base da regressão de produção (161 cursos) + as 3 variáveis econômicas
    ANTES do PCA (para refazer o PCA dentro de cada dobra) + "pública" e CO_CATEGAD.
    """
    base = c.base_regressao(mr)
    base["CO_CURSO"] = base["CO_CURSO"].astype(str)
    econ = None
    for arq, col, mapa in [(14, "QE_I08", mr._MAPA_QE_I08), (15, "QE_I09", mr._MAPA_QE_I09),
                           (16, "QE_I10", mr._MAPA_QE_I10)]:
        e = mr._media_ordinal(c.ler_refinado(arq), col, mapa, f"{col}_media")
        econ = e if econ is None else econ.merge(e, on="CO_CURSO", how="inner")
    base = base.merge(econ, on="CO_CURSO", how="left", validate="one_to_one")
    cursos = pd.read_csv(c.SAIDA / "a5_cursos_modelados.csv", dtype=str)
    base = base.merge(cursos[["CO_CURSO", "CO_CATEGAD", "tipo", "area", "regiao"]],
                      on="CO_CURSO", how="left", validate="one_to_one")
    base["publica"] = (base["tipo"] == "Pública").astype(int)
    return base


def _pca_na_dobra(treino: pd.DataFrame, teste: pd.DataFrame):
    """Ajusta padronização + PCA econômico só no treino e aplica nos dois."""
    sc = StandardScaler().fit(treino[COLUNAS_ECON])
    pca = PCA(n_components=2, random_state=42).fit(sc.transform(treino[COLUNAS_ECON]))
    saida = []
    for d in (treino, teste):
        d = d.copy()
        comp = pca.transform(sc.transform(d[COLUNAS_ECON]))
        d["PCA_ECON_1"], d["PCA_ECON_2"] = comp[:, 0], comp[:, 1]
        saida.append(d)
    return saida


def _dummies_categad(treino, teste):
    cats = sorted(treino["CO_CATEGAD"].unique())
    f = lambda d: pd.DataFrame({f"CATEGAD_{k}": (d["CO_CATEGAD"] == k).astype(int) for k in cats}, index=d.index)
    return f(treino), f(teste)


@dataclass
class Degrau:
    codigo: str
    descricao: str
    ajustar_prever: Callable  # (treino, teste, alvo, pesos) -> previsão no teste


def _media(tr, te, y, w):
    return np.full(len(te), np.average(tr[y], weights=tr[w]))


def _linear(colunas):
    def f(tr, te, y, w):
        m = LinearRegression().fit(tr[colunas], tr[y], sample_weight=tr[w])
        return m.predict(te[colunas])
    return f


def _rf(colunas, com_categad=False):
    def f(tr, te, y, w):
        xtr, xte = tr[colunas], te[colunas]
        if com_categad:
            dtr, dte = _dummies_categad(tr, te)
            xtr, xte = pd.concat([xtr, dtr], axis=1), pd.concat([xte, dte], axis=1)
        m = _MR._criar_random_forest().fit(xtr, tr[y], sample_weight=tr[w])
        return m.predict(xte)
    return f


_MR = None  # módulo de regressão do backend (hiperparâmetros de produção), definido em degraus()


def degraus(mr) -> dict[str, Degrau]:
    global _MR
    _MR = mr
    f14 = list(mr.COLUNAS_FEATURES)
    sem_subst = [v for v in f14 if v not in SUBSTITUTAS]
    lista = [
        Degrau("0", "média (nenhuma variável)", _media),
        Degrau("1", "só \"pública\" (linear)", _linear(["publica"])),
        Degrau("2", "\"pública\" + PCA_ECON_1/2 (linear)", _linear(["publica", "PCA_ECON_1", "PCA_ECON_2"])),
        Degrau("3", "14 variáveis (Random Forest de produção)", _rf(f14)),
        Degrau("3L", "14 variáveis (linear)", _linear(f14)),
        Degrau("4", "14 variáveis + CO_CATEGAD (Random Forest)", _rf(f14, com_categad=True)),
        Degrau("5", "14 sem as substitutas (Random Forest)", _rf(sem_subst)),
    ]
    return {d.codigo: d for d in lista}


def validar(base: pd.DataFrame, lista: list[Degrau], alvos: list[str], pesos="QT_ALUNOS") -> pd.DataFrame:
    """Uma linha por (semente, dobra, alvo, degrau) com R² e MAE fora da dobra."""
    linhas = []
    for s in SEMENTES:
        for k, (itr, ite) in enumerate(KFold(N_DOBRAS, shuffle=True, random_state=s).split(base)):
            tr, te = _pca_na_dobra(base.iloc[itr], base.iloc[ite])
            for alvo in alvos:
                for d in lista:
                    prev = d.ajustar_prever(tr, te, alvo, pesos)
                    linhas.append({"semente": s, "dobra": k, "alvo": alvo, "degrau": d.codigo,
                                   "r2": r2_score(te[alvo], prev), "mae": mean_absolute_error(te[alvo], prev)})
    return pd.DataFrame(linhas)


def resumo(res: pd.DataFrame) -> pd.DataFrame:
    r = res.groupby(["alvo", "degrau"]).agg(r2_media=("r2", "mean"), r2_desvio=("r2", "std"),
                                            mae_media=("mae", "mean")).round(3)
    return r


def comparar(res: pd.DataFrame, alvo: str, de: str, para: str) -> dict:
    """Diferença pareada de R² (para − de) nas 50 dobras e o veredito do critério C3."""
    r = res[res["alvo"] == alvo].pivot_table(index=["semente", "dobra"], columns="degrau", values="r2")
    dif = r[para] - r[de]
    conta = dif.mean() >= GANHO_MINIMO and (dif > 0).sum() >= DOBRAS_MINIMAS
    piora = dif.mean() <= -GANHO_MINIMO and (dif < 0).sum() >= DOBRAS_MINIMAS
    return {"alvo": alvo, "comparação": f"{para} vs {de}", "ΔR² médio": round(dif.mean(), 3),
            "desvio": round(dif.std(), 3), "dobras com ganho": f"{int((dif > 0).sum())}/{len(dif)}",
            "veredito": "ganho conta" if conta else ("perda conta" if piora else "empate")}


def teto_ruido(y: pd.Series, ruido: pd.Series) -> float:
    """
    R² máximo alcançável: 1 − (variância de amostragem média das médias dos cursos) / (variância do alvo).
    `ruido` = variância dentro do curso / n de alunos, já na unidade do alvo.
    """
    return 1 - ruido.mean() / y.var(ddof=1)
