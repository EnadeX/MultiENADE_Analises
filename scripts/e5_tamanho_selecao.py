"""
E5 — Etapa 5: tamanho do conjunto de variáveis (reconstrução).

Registro: seleção por importância calculada só no treino; CV por tamanho:
8: 0,298 | 10: 0,354 | 12: 0,388 | 15: 0,399 | 20: 0,386 | 25: 0,377 | 30: 0,373 | 93: 0,342.
15 foi escolhido. Lista das 15 em _exploracao.SELECAO_15.
"""
import pandas as pd
import _exploracao as ex

REG = {8: "0,298 / 0,363", 10: "0,354 / 0,337", 12: "0,388 / 0,419", 15: "0,399 / 0,481",
       20: "0,386 / 0,481", 25: "0,377 / 0,470", 30: "0,373 / 0,487", 93: "0,342 / 0,463"}
b = ex.montar(ex.ORIGINAIS + ex.NOVAS_ETAPA1 + ex.NOVAS_ETAPA4, inst=True)
cols = ex.entradas(b)
tr, _ = ex.dividir(b)
m = ex.rf(ex.HP_NOVO)().fit(b[cols].iloc[tr], b["NT_GER"].iloc[tr], sample_weight=b["QT_ALUNOS"].iloc[tr])
ordem = list(pd.Series(m.feature_importances_, index=cols).sort_values(ascending=False).index)

linhas = []
for k in [8, 10, 12, 15, 20, 25, 30, len(cols)]:
    r = ex.avaliar(ex.rf(ex.HP_NOVO), b, colunas=ordem[:k])
    r["Registro (CV / teste)"] = REG.get(k, REG[93])
    linhas.append(pd.Series(r, name=str(k)))
tab = pd.DataFrame(linhas)
tab.index.name = "Nº de colunas"

top15 = ordem[:15]
comum = sorted(set(top15) & set(ex.SELECAO_15))
comp = pd.DataFrame({"Seleção reconstruída (15)": top15,
                     "Seleção do registro (15)": ex.SELECAO_15})
comp.index = range(1, 16)
comp.index.name = "Posição"
# as 15 do registro, avaliadas nesta base
r = ex.avaliar(ex.rf(ex.HP_NOVO), b, colunas=ex.SELECAO_15)
reg15 = pd.DataFrame([pd.Series(r, name="As 15 do registro")])
reg15.index.name = "Conjunto"
ex.gravar("e5_tamanho_selecao.md", "E5 — Tamanho do conjunto de variáveis", [
    (f"Base: {len(b)} cursos, {len(cols)} colunas.", tab),
    (f"Coincidência entre as 15 reconstruídas e as 15 do registro: {len(comum)} de 15.", comp),
    ("As 15 do registro avaliadas nesta mesma base:", reg15)])
