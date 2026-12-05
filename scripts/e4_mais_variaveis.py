"""
E4 — Etapa 4: mais dez variáveis (reconstrução).

Registro: base E3 (39 colunas) CV 0,256 / teste 0,486 → + 10 variáveis (93 colunas):
CV 0,345 / teste 0,463. QE_I13_B (bolsa de IC) com importância 0,201 e QE_I13_A
(sem bolsa) com 0,167, juntas acima de QE_I08 (0,102).
"""
import pandas as pd
import _exploracao as ex

V = ex.ORIGINAIS + ex.NOVAS_ETAPA1
b39 = ex.montar(V, inst=True)
b93 = ex.montar(V + ex.NOVAS_ETAPA4, inst=True)
linhas = []
for nome, b, reg in [("Base da etapa 3", b39, "0,256 / 0,486"), ("+ 10 variáveis", b93, "0,345 / 0,463")]:
    r = ex.avaliar(ex.rf(ex.HP_NOVO), b)
    r["Registro (CV / teste)"] = reg
    linhas.append(pd.Series(r, name=nome))
tab = pd.DataFrame(linhas)
tab.index.name = "Cenário"

tr, _ = ex.dividir(b93)
cols = ex.entradas(b93)
m = ex.rf(ex.HP_NOVO)().fit(b93[cols].iloc[tr], b93["NT_GER"].iloc[tr], sample_weight=b93["QT_ALUNOS"].iloc[tr])
imp = pd.Series(m.feature_importances_, index=cols).sort_values(ascending=False).head(10).to_frame("Importância")
imp.index.name = "Variável"
ex.gravar("e4_mais_variaveis.md", "E4 — Mais dez variáveis", [
    (None, tab), ("Importâncias com as 93 colunas (registro: QE_I13_B 0,201; QE_I13_A 0,167; QE_I08 0,102).", imp)])
