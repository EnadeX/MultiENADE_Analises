"""
E8 — Etapa 8: PCA em outros grupos de perguntas (reconstrução).

Registro (ganho de CV sobre a base de 0,317, medida de forma não descrita):
pais (QE_I04+QE_I05) +0,012; professores (37,38,39,41,56,57,58) −0,005;
infraestrutura (59,61,62,63,64,65,68) −0,002; formação (27,29–36,47,48,49) +0,001;
oportunidades (43,44,45,46,52,53,60) +0,010; os cinco juntos +0,018.
Nenhum chegou ao ganho do econômico (+0,024 a +0,029); todos descartados.

Aqui a base é o modelo de 14 variáveis da etapa 7 (PCA econômica com 2 componentes).
Cada grupo entra com os componentes que somam pelo menos 80% da variância;
variáveis do grupo que já estavam na base (QE_I04_media, QE_I57) saem.
"""
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
import _exploracao as ex

V = ["QE_I13", "QE_I08", "QE_I24", "QE_I15", "QE_I04", "QE_I05", "QE_I12", "QE_I57", "QE_I11",
     "QE_I10", "QE_I19", "QE_I09", "CO_TURNO_GRADUACAO"]
GRUPOS = {
    "Escolaridade dos pais": ["QE_I04", "QE_I05"],
    "Professores e didática": [37, 38, 39, 41, 56, 57, 58],
    "Infraestrutura": [59, 61, 62, 63, 64, 65, 68],
    "Formação e currículo": [27, 29, 30, 31, 32, 33, 34, 35, 36, 47, 48, 49],
    "Oportunidades extracurriculares": [43, 44, 45, 46, 52, 53, 60],
}
cs = ex.cursos()
b = ex.montar(V)
for g, itens in GRUPOS.items():
    if g == "Escolaridade dos pais":
        continue
    for n in itens:
        col = f"QE_I{n}"
        if col not in b:
            b = b.merge(ex.likert(col, cs).rename(columns={col: f"L_{col}"}), on="CO_CURSO", how="left")
b = b.fillna(b.mean(numeric_only=True)).reset_index(drop=True)
if "L_QE_I57" not in b:
    b["L_QE_I57"] = b["QE_I57"]

ORD = ["QE_I08_media", "QE_I09_media", "QE_I10_media"]
z = StandardScaler().fit_transform(b[ORD])
econ = PCA(2, random_state=42).fit_transform(z)
b["PCA_ECON_1"], b["PCA_ECON_2"] = econ[:, 0], econ[:, 1]
BASE14 = [c for c in ex.SELECAO_15 if c not in ORD] + ["PCA_ECON_1", "PCA_ECON_2"]


def cols_grupo(g):
    if g == "Escolaridade dos pais":
        return ["QE_I04_media", "QE_I05_media"]
    return [f"L_QE_I{n}" for n in GRUPOS[g]]


def componentes(g, prefixo):
    z = StandardScaler().fit_transform(b[cols_grupo(g)])
    p = PCA(random_state=42).fit(z)
    k = int(np.searchsorted(np.cumsum(p.explained_variance_ratio_), 0.80) + 1)
    comp = PCA(k, random_state=42).fit_transform(z)
    nomes = [f"{prefixo}{i + 1}" for i in range(k)]
    for i, n in enumerate(nomes):
        b[n] = comp[:, i]
    return nomes, float(np.cumsum(p.explained_variance_ratio_)[k - 1])


REMOVER = {"Escolaridade dos pais": ["QE_I04_media"], "Professores e didática": ["QE_I57"]}
REG = {"Escolaridade dos pais": "+0,012", "Professores e didática": "−0,005", "Infraestrutura": "−0,002",
       "Formação e currículo": "+0,001", "Oportunidades extracurriculares": "+0,010"}
base_r = ex.avaliar(ex.rf(ex.HP_NOVO), b, colunas=BASE14)
cv0 = base_r["CV (treino, 5 partes)"]
rep0 = float(base_r["CV repetida 10x5 (161)"].split(" ")[0])
linhas = [pd.Series({**base_r, "Componentes (variância)": "—", "Ganho de CV": "—",
                     "Ganho na CV repetida": "—", "Registro (ganho)": "base 0,317"}, name="Base: 14 variáveis")]
todas, todas_rem = [], []
for i, g in enumerate(GRUPOS):
    nomes, var = componentes(g, f"G{i}_")
    todas += nomes
    todas_rem += REMOVER.get(g, [])
    cols = [c for c in BASE14 if c not in REMOVER.get(g, [])] + nomes
    r = ex.avaliar(ex.rf(ex.HP_NOVO), b, colunas=cols)
    rep = float(r["CV repetida 10x5 (161)"].split(" ")[0])
    linhas.append(pd.Series({**r, "Componentes (variância)": f"{len(nomes)} ({var:.0%})",
                             "Ganho de CV": f"{r['CV (treino, 5 partes)'] - cv0:+.3f}",
                             "Ganho na CV repetida": f"{rep - rep0:+.3f}", "Registro (ganho)": REG[g]}, name=g))
cols = [c for c in BASE14 if c not in todas_rem] + todas
r = ex.avaliar(ex.rf(ex.HP_NOVO), b, colunas=cols)
rep = float(r["CV repetida 10x5 (161)"].split(" ")[0])
linhas.append(pd.Series({**r, "Componentes (variância)": str(len(todas)),
                         "Ganho de CV": f"{r['CV (treino, 5 partes)'] - cv0:+.3f}",
                         "Ganho na CV repetida": f"{rep - rep0:+.3f}", "Registro (ganho)": "+0,018"},
                        name="Os cinco juntos"))
tab = pd.DataFrame(linhas)
tab.index.name = "Grupo"
ex.gravar("e8_pca_grupos.md", "E8 — PCA em outros grupos de perguntas", [
    ("Referência: o ganho da PCA econômica na etapa 7 foi de +0,024 de CV (0,399 → 0,423) e "
     "+0,032 na CV repetida (0,388 → 0,420).", tab)])
