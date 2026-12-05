"""
E1 — Ponto de partida e etapa 1 (reconstrução).

Registro (EXPLORACAO_MODELO_REGRESSAO.md):
- seção 3: 4 variáveis originais, CV 5 partes: R² = −0,139;
- etapa 1: + 9 variáveis novas, Random Forest fixo, 1 divisão: teste 0,501;
  QE_I08 com importância 0,369;
- etapa 2, decomposição: A) 4 originais + hiperparâmetro antigo: CV −0,139 / teste 0,261;
  B) 4 originais + novo: −0,104 / 0,267; C) 9 novas + novo: 0,134 / 0,450;
  D) 13 + novo: 0,178 / 0,443.
"""
import pandas as pd
import _exploracao as ex

orig = ex.montar(ex.ORIGINAIS)
novas = ex.montar(ex.NOVAS_ETAPA1)
todas = ex.montar(ex.ORIGINAIS + ex.NOVAS_ETAPA1)

cen = {
    "A) 4 originais, hiperparâmetro antigo": (ex.rf(ex.HP_ANTIGO), orig, "−0,139 / 0,261"),
    "B) 4 originais, hiperparâmetro novo": (ex.rf(ex.HP_NOVO), orig, "−0,104 / 0,267"),
    "C) 9 novas, hiperparâmetro novo": (ex.rf(ex.HP_NOVO), novas, "0,134 / 0,450"),
    "D) 13 variáveis, hiperparâmetro novo": (ex.rf(ex.HP_NOVO), todas, "0,178 / 0,443"),
    "Etapa 1: 13 variáveis, hiperparâmetro antigo": (ex.rf(ex.HP_ANTIGO), todas, "teste 0,501"),
}
linhas = []
for nome, (fab, base, reg) in cen.items():
    r = ex.avaliar(fab, base)
    r["Registro (CV / teste)"] = reg
    linhas.append(pd.Series(r, name=nome))
# Hipótese para o −0,139: medido ainda com o filtro antigo de QE_I63/QE_I57,
# que descartava a resposta 6 ("concordo totalmente") junto com 7 e 8.
_likert_correto = ex.likert
def _likert_filtro_antigo(col, cs, desvio=False):
    d = ex.bruto(4, [col], cs).copy()
    d[col] = pd.to_numeric(d[col], errors="coerce")
    d = d[d[col].between(1, 5)]
    return d.groupby("CO_CURSO")[col].mean().reset_index()
ex.likert = _likert_filtro_antigo
orig_bug = ex.montar(ex.ORIGINAIS)
ex.likert = _likert_correto
for nome, hp, reg in [("A') 4 originais, hiperparâmetro antigo, FILTRO ANTIGO", ex.HP_ANTIGO, "−0,139 / 0,261"),
                      ("B') 4 originais, hiperparâmetro novo, FILTRO ANTIGO", ex.HP_NOVO, "−0,104 / 0,267")]:
    r = ex.avaliar(ex.rf(hp), orig_bug)
    r["Registro (CV / teste)"] = reg
    linhas.append(pd.Series(r, name=f"{nome} ({len(orig_bug)} cursos)"))
tab = pd.DataFrame(linhas)
tab.index.name = "Cenário"

# importâncias da etapa 1 (modelo no treino)
tr, _ = ex.dividir(todas)
cols = ex.entradas(todas)
m = ex.rf(ex.HP_ANTIGO)().fit(todas[cols].iloc[tr], todas["NT_GER"].iloc[tr],
                               sample_weight=todas["QT_ALUNOS"].iloc[tr])
imp = pd.Series(m.feature_importances_, index=cols).sort_values(ascending=False).head(8).to_frame("Importância")
imp.index.name = "Variável"

ex.gravar("e1_ponto_de_partida.md", "E1 — Ponto de partida, etapa 1 e decomposição", [
    (f"Bases: 4 originais = {len(orig)} cursos; 9 novas = {len(novas)}; 13 = {len(todas)}.", tab),
    ("Importâncias da etapa 1 (registro: QE_I08 com 0,369, disparada).", imp),
])
