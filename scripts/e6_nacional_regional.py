"""
E6 — Etapa 6: treinar com o Brasil × só com Norte e Nordeste (reconstrução).

Registro: mesmo teste (33 cursos do Norte e Nordeste, fora de qualquer treino).
Regional: 128 cursos de treino, CV 0,397, teste 0,482.
Nacional: 635 cursos de treino, CV 0,445, teste 0,462. Treino regional mantido.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import r2_score
import _exploracao as ex

V = ["QE_I13", "QE_I08", "QE_I24", "QE_I15", "QE_I04", "QE_I12", "QE_I57", "QE_I11",
     "QE_I10", "QE_I19", "QE_I09", "CO_TURNO_GRADUACAO"]
COLS = ex.SELECAO_15
reg = ex.montar(V)
nac = ex.montar(V, nacional=True)
for c in COLS:
    for b in (reg, nac):
        if c not in b:
            b[c] = 0.0
tr, te = ex.dividir(reg)
teste_cursos = set(reg["CO_CURSO"].iloc[te])
treino_nac = nac[~nac["CO_CURSO"].isin(teste_cursos)].reset_index(drop=True)
treino_reg = reg.iloc[tr].reset_index(drop=True)
xte, yte = reg[COLS].iloc[te], reg["NT_GER"].iloc[te]

linhas = []
for nome, t, regis in [("Regional (Norte e Nordeste)", treino_reg, "0,397 / 0,482"),
                       ("Nacional (Brasil)", treino_nac, "0,445 / 0,462")]:
    fab = ex.rf(ex.HP_NOVO)
    m = fab().fit(t[COLS], t["NT_GER"], sample_weight=t["QT_ALUNOS"])
    linhas.append(pd.Series({"Cursos de treino": len(t),
                             "CV (próprio treino, 5 partes)": ex.cv5(fab, t[COLS], t["NT_GER"], t["QT_ALUNOS"]),
                             "Teste (33 do Norte e Nordeste)": r2_score(yte, m.predict(xte)),
                             "Registro (CV / teste)": regis}, name=nome))
tab = pd.DataFrame(linhas)
tab.index.name = "Treino"

# estabilidade: repete a comparação em 50 divisões (10 x 5) do recorte
dif = []
for s in range(10):
    from sklearn.model_selection import KFold
    for a, b in KFold(5, shuffle=True, random_state=s).split(reg):
        tc = set(reg["CO_CURSO"].iloc[b])
        tn = nac[~nac["CO_CURSO"].isin(tc)]
        tr_ = reg.iloc[a]
        r_reg = r2_score(reg["NT_GER"].iloc[b], ex.rf(ex.HP_NOVO)().fit(tr_[COLS], tr_["NT_GER"], sample_weight=tr_["QT_ALUNOS"]).predict(reg[COLS].iloc[b]))
        r_nac = r2_score(reg["NT_GER"].iloc[b], ex.rf(ex.HP_NOVO)().fit(tn[COLS], tn["NT_GER"], sample_weight=tn["QT_ALUNOS"]).predict(reg[COLS].iloc[b]))
        dif.append((r_reg, r_nac))
dif = np.array(dif)
est = pd.DataFrame([pd.Series({"R² regional (média)": dif[:, 0].mean(), "R² nacional (média)": dif[:, 1].mean(),
                               "Divisões em que o regional ganha": f"{int((dif[:, 0] > dif[:, 1]).sum())} de 50"},
                              name="50 divisões do recorte")])
est.index.name = "Avaliação"
ex.gravar("e6_nacional_regional.md", "E6 — Treino nacional × regional", [
    (f"Base nacional: {len(nac)} cursos; recorte: {len(reg)}.", tab),
    ("Mesma comparação repetida em 50 divisões (não fazia parte da etapa original):", est)])
