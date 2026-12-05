"""
Módulo comum da RECONSTRUÇÃO da fase exploratória (scripts e*.py).

Por que existe: os scripts originais da fase exploratória (exploracao_*.py)
foram apagados sem nunca terem sido versionados. Só ficaram os registros
EnadeX_Backend/multi_enade/EXPLORACAO_MODELO_{REGRESSAO,CLUSTERS,ASSOCIACAO}.md.
Os scripts e*.py refazem cada etapa nas condições descritas nesses registros,
para conferir se as decisões tomadas na época se sustentam.

Condições da época, reproduzidas aqui:
- alvo: NT_GER bruta (média do curso, só NT_GER > 0); piso de 5 alunos;
- base por curso: ordinais viram média por curso, nominais viram a proporção
  de cada resposta, itens de concordância (1 a 6) viram média sem 7 e 8;
- divisão única 80/20 com random_state=42; treino ponderado por QT_ALUNOS;
- "CV" = validação cruzada de 5 partes, sem embaralhar, nos cursos de treino
  (o que o GridSearchCV mede);
- além disso, cada resultado traz a validação repetida da fase de verificação
  (5 partes x 10 repetições nos 161 cursos), só como referência de estabilidade.

Tudo é lido dos microdados brutos do INEP (só leitura), o que permite montar
também a base nacional da etapa 6.
"""
from __future__ import annotations

import warnings
from functools import lru_cache

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
from sklearn.model_selection import KFold, train_test_split

from _comum import MICRODADOS, SAIDA, tabela_md

warnings.filterwarnings("ignore")

GRUPOS = ("4004", "4006")
REGIOES_RECORTE = ("1", "2")
N_MINIMO = 5

# arquivo do INEP de cada variável
ARQ = {"CO_TURNO_GRADUACAO": 2, "TP_SEXO": 5, "NU_IDADE": 6, "QE_I01": 7, "QE_I02": 8,
       "QE_I04": 10, "QE_I05": 11, "QE_I06": 12, "QE_I08": 14, "QE_I09": 15, "QE_I10": 16,
       "QE_I11": 17, "QE_I12": 18, "QE_I13": 19, "QE_I15": 21, "QE_I17": 23, "QE_I19": 25,
       "QE_I21": 27, "QE_I22": 28, "QE_I23": 29, "QE_I24": 30}
LIKERT = {f"QE_I{n}" for n in range(27, 69)}  # arq4

MAPA_ORD = {
    "QE_I04": dict(zip("ABCDEF", range(6))), "QE_I05": dict(zip("ABCDEF", range(6))),
    "QE_I08": dict(zip("ABCDEFG", range(7))), "QE_I09": dict(zip("ABCDEF", range(6))),
    "QE_I10": dict(zip("ABCDE", range(5))), "QE_I22": dict(zip("ABCDE", range(5))),
    "QE_I23": dict(zip("ABCDE", range(1, 6))),
}

# hiperparâmetros do Random Forest: o da versão original e o achado na etapa 2
HP_ANTIGO = dict(n_estimators=200, max_depth=5, min_samples_split=10, min_samples_leaf=4, random_state=42)
HP_NOVO = dict(n_estimators=200, max_depth=5, min_samples_split=10, min_samples_leaf=2, random_state=42)


# ---------------------------------------------------------------- leitura
@lru_cache(maxsize=None)
def arq1() -> pd.DataFrame:
    df = pd.read_csv(MICRODADOS / "microdados2021_arq1.txt", sep=";", dtype=str, encoding="latin1")
    return df.drop_duplicates("CO_CURSO").reset_index(drop=True)


def cursos(nacional: bool = False) -> set:
    a = arq1()
    a = a[a["CO_GRUPO"].isin(GRUPOS)]
    if not nacional:
        a = a[a["CO_REGIAO_CURSO"].isin(REGIOES_RECORTE)]
    return set(a["CO_CURSO"])


@lru_cache(maxsize=None)
def _bruto(n: int, colunas: tuple) -> pd.DataFrame:
    return pd.read_csv(MICRODADOS / f"microdados2021_arq{n}.txt", sep=";", dtype=str,
                       encoding="latin1", usecols=["CO_CURSO", *colunas])


def bruto(n: int, colunas, cs: set) -> pd.DataFrame:
    df = _bruto(n, tuple(colunas))
    return df[df["CO_CURSO"].isin(cs)]


# ---------------------------------------------------------------- codificação
def alvo(cs: set) -> pd.DataFrame:
    d = bruto(3, ["NT_GER"], cs).copy()
    d["NT_GER"] = pd.to_numeric(d["NT_GER"].str.replace(",", "."), errors="coerce")
    d = d[d["NT_GER"].notna() & (d["NT_GER"] > 0)]
    return d.groupby("CO_CURSO").agg(NT_GER=("NT_GER", "mean"), QT_ALUNOS=("NT_GER", "count")).reset_index()


def likert(col: str, cs: set, desvio: bool = False) -> pd.DataFrame:
    d = bruto(4, [col], cs).copy()
    d[col] = pd.to_numeric(d[col], errors="coerce")
    d = d[d[col].between(1, 6)]
    g = d.groupby("CO_CURSO")[col]
    out = g.mean().reset_index()
    if desvio:
        out[f"{col}_dp"] = g.std().values
    return out


def likert_proporcao(col: str, cs: set) -> pd.DataFrame:
    d = bruto(4, [col], cs).copy()
    d[col] = pd.to_numeric(d[col], errors="coerce")
    d = d[d[col].between(1, 6)].copy()
    d[col] = d[col].astype(int)
    return pd.get_dummies(d, columns=[col], dtype=float).groupby("CO_CURSO").mean().reset_index()


def ordinal(col: str, cs: set, desvio: bool = False) -> pd.DataFrame:
    d = bruto(ARQ[col], [col], cs).dropna().copy()
    nome = f"{col}_media"
    d[nome] = d[col].astype(str).str.strip().str.upper().map(MAPA_ORD[col])
    d = d.dropna(subset=[nome])
    g = d.groupby("CO_CURSO")[nome]
    out = g.mean().reset_index()
    if desvio:
        out[f"{col}_dp"] = g.std().values
    return out


def numerica(col: str, cs: set, desvio: bool = False) -> pd.DataFrame:
    d = bruto(ARQ[col], [col], cs).copy()
    d[col] = pd.to_numeric(d[col], errors="coerce")
    g = d.dropna().groupby("CO_CURSO")[col]
    out = g.mean().reset_index()
    if desvio:
        out[f"{col}_dp"] = g.std().values
    return out


def proporcao(col: str, cs: set) -> pd.DataFrame:
    d = bruto(ARQ[col], [col], cs).dropna().copy()
    d[col] = d[col].astype(str).str.strip().str.upper()
    return pd.get_dummies(d, columns=[col], dtype=float).groupby("CO_CURSO").mean().reset_index()


def institucional(cs: set) -> pd.DataFrame:
    a = arq1()
    a = a[a["CO_CURSO"].isin(cs)][["CO_CURSO", "CO_CATEGAD", "CO_ORGACAD", "CO_MODALIDADE"]]
    return pd.get_dummies(a, columns=["CO_CATEGAD", "CO_ORGACAD", "CO_MODALIDADE"], dtype=float)


# Como cada variável vira coluna(s)
CODIFICACAO = {
    "QE_I63": "likert", "QE_I57": "likert", "QE_I15": "proporcao", "QE_I23": "ordinal",
    "NU_IDADE": "numerica", "TP_SEXO": "proporcao", "CO_TURNO_GRADUACAO": "proporcao",
    "QE_I04": "ordinal", "QE_I05": "ordinal", "QE_I08": "ordinal", "QE_I10": "ordinal",
    "QE_I17": "proporcao", "QE_I21": "proporcao",
    "QE_I01": "proporcao", "QE_I02": "proporcao", "QE_I06": "proporcao", "QE_I09": "ordinal",
    "QE_I11": "proporcao", "QE_I12": "proporcao", "QE_I13": "proporcao", "QE_I19": "proporcao",
    "QE_I22": "ordinal", "QE_I24": "proporcao",
}
ORIGINAIS = ["QE_I63", "QE_I57", "QE_I15", "QE_I23"]
NOVAS_ETAPA1 = ["NU_IDADE", "TP_SEXO", "CO_TURNO_GRADUACAO", "QE_I04", "QE_I05", "QE_I08",
                "QE_I10", "QE_I17", "QE_I21"]
NOVAS_ETAPA4 = ["QE_I01", "QE_I02", "QE_I06", "QE_I09", "QE_I11", "QE_I12", "QE_I13",
                "QE_I19", "QE_I22", "QE_I24"]
# as 15 da etapa 5, como estão no registro
SELECAO_15 = ["QE_I13_B", "QE_I08_media", "QE_I13_A", "QE_I24_A", "QE_I15_E", "QE_I04_media",
              "QE_I13_D", "QE_I12_A", "QE_I57", "QE_I11_A", "QE_I10_media", "QE_I19_B",
              "QE_I09_media", "QE_I15_C", "CO_TURNO_GRADUACAO_4"]


def bloco(var: str, cs: set, desvio: bool = False) -> pd.DataFrame:
    tipo = CODIFICACAO[var]
    if tipo == "likert":
        return likert(var, cs, desvio)
    if tipo == "ordinal":
        return ordinal(var, cs, desvio)
    if tipo == "numerica":
        return numerica(var, cs, desvio)
    return proporcao(var, cs)


def montar(variaveis, nacional: bool = False, desvio: bool = False, inst: bool = False,
           extras=()) -> pd.DataFrame:
    """Base por curso: alvo + blocos de variáveis, junção interna e piso de 5 alunos."""
    cs = cursos(nacional)
    base = alvo(cs)
    partes = [bloco(v, cs, desvio) for v in variaveis] + [f(cs) for f in extras]
    if inst:
        partes.append(institucional(cs))
    for p in partes:
        base = base.merge(p, on="CO_CURSO", how="inner")
    base = base[base["QT_ALUNOS"] >= N_MINIMO].reset_index(drop=True)
    return base.fillna(0)


def entradas(base: pd.DataFrame) -> list:
    return [c for c in base.columns if c not in ("CO_CURSO", "NT_GER", "QT_ALUNOS")]


# ---------------------------------------------------------------- avaliação
def rf(hp=None):
    hp = hp or HP_NOVO
    return lambda: RandomForestRegressor(**hp)


def _fit(m, x, y, w):
    if w is None:
        m.fit(x, y)
    else:
        try:
            m.fit(x, y, sample_weight=np.asarray(w))
        except TypeError:
            m.fit(x, y)
    return m


def cv5(fabrica, x, y, w):
    r2 = []
    for tr, te in KFold(5).split(x):
        m = _fit(fabrica(), x.iloc[tr], y.iloc[tr], None if w is None else w.iloc[tr])
        r2.append(r2_score(y.iloc[te], m.predict(x.iloc[te])))
    return float(np.mean(r2))


def cv_repetida(fabrica, x, y, w, repeticoes=10):
    r2 = []
    for s in range(repeticoes):
        for tr, te in KFold(5, shuffle=True, random_state=s).split(x):
            m = _fit(fabrica(), x.iloc[tr], y.iloc[tr], None if w is None else w.iloc[tr])
            r2.append(r2_score(y.iloc[te], m.predict(x.iloc[te])))
    return float(np.mean(r2)), float(np.std(r2))


def dividir(base: pd.DataFrame):
    """Mesma divisão 80/20 (semente 42) para todas as comparações de uma base."""
    idx = np.arange(len(base))
    tr, te = train_test_split(idx, test_size=0.2, random_state=42)
    return tr, te


def avaliar(fabrica, base: pd.DataFrame, colunas=None, peso=True, repetida=True) -> dict:
    colunas = colunas or entradas(base)
    x, y = base[colunas].reset_index(drop=True), base["NT_GER"].reset_index(drop=True)
    w = base["QT_ALUNOS"].reset_index(drop=True) if peso else None
    tr, te = dividir(base)
    xtr, ytr = x.iloc[tr].reset_index(drop=True), y.iloc[tr].reset_index(drop=True)
    wtr = None if w is None else w.iloc[tr].reset_index(drop=True)
    m = _fit(fabrica(), xtr, ytr, wtr)
    res = {"Variáveis (colunas)": len(colunas),
           "CV (treino, 5 partes)": cv5(fabrica, xtr, ytr, wtr),
           "Teste (33 cursos)": r2_score(y.iloc[te], m.predict(x.iloc[te]))}
    if repetida:
        media, dp = cv_repetida(fabrica, x, y, w)
        res["CV repetida 10x5 (161)"] = f"{media:.3f} ± {dp:.3f}"
    return res


# ---------------------------------------------------------------- relatório
def fmt(v):
    if isinstance(v, float):
        return f"{v:.3f}".replace(".", ",")
    return str(v).replace(".", ",")


def gravar(nome: str, titulo: str, blocos: list[tuple[str, object]]):
    """blocos: lista de (texto, DataFrame ou None)."""
    partes = [f"# {titulo}", "",
              "Reconstrução da fase exploratória (ver `_exploracao.py`): não é o script original.", ""]
    for texto, df in blocos:
        if texto:
            partes += [texto, ""]
        if df is not None:
            partes += [tabela_md(df.map(fmt)), ""]
    SAIDA.mkdir(exist_ok=True)
    (SAIDA / nome).write_text("\n".join(partes), encoding="utf-8")
    print("\n".join(partes))
