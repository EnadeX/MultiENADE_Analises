"""
EA — Exploração das regras de associação (reconstrução).

Registro (EXPLORACAO_MODELO_ASSOCIACAO.md), 6 itens + faixa de desempenho do curso:
- grade suporte × confiança, regras ligadas ao desempenho (lift médio):
  0,03/0,3: 241 (1,039); 0,03/0,4: 55 (1,091); 0,03/0,5: 10 (1,299); 0,05/0,5: 3 (1,350);
  confiança ≥ 0,6: nenhuma, em qualquer suporte;
- duas metades aleatórias (random_state=42): 13 e 9 regras com desempenho, 6 em comum,
  5 delas com oportunidades_ic_6;
- produção (0,03/0,5): 2.417 regras → 377 com até 3 itens → 50 publicadas, 4 com desempenho.
Usa a mesma preparação do backend (modelo_associacao.py) sobre os CSVs refinados.
"""
import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules
import _comum as c
import _exploracao as ex

_, _, ma = c.importar_backend()
arq4, arq3 = c.ler_refinado(4), c.ler_refinado(3)
nomes = list(ma.ITENS_ASSOCIACAO.values())
base = arq4[["CO_CURSO"]].copy()
base["CO_CURSO"] = base["CO_CURSO"].astype(str)
for col, nome in ma.ITENS_ASSOCIACAO.items():
    base[nome] = ma._filtrar_likert(arq4, col)
base = base.dropna(subset=nomes).copy()
base[nomes] = base[nomes].astype(int)
base["desempenho"] = base["CO_CURSO"].map(ma.montar_banda_desempenho(arq3))
base = base.dropna(subset=["desempenho"])
binario = pd.get_dummies(base, columns=nomes + ["desempenho"], dtype=bool).drop(columns=["CO_CURSO"])


def regras(df, sup, conf):
    it = apriori(df, min_support=sup, use_colnames=True)
    if it.empty:
        return pd.DataFrame(columns=["antecedents", "consequents", "lift"])
    return association_rules(it, metric="confidence", min_threshold=conf)


def com_desempenho(r):
    """Regras com a faixa de desempenho na CONCLUSÃO (percepção → desempenho),
    critério do registro: com confiança >= 0,6 nenhuma existe."""
    if r.empty:
        return r
    return r[r["consequents"].map(lambda c: any(str(i).startswith("desempenho_") for i in c))]


def desempenho_em_qualquer_lado(r):
    if r.empty:
        return r
    return r[r.apply(lambda x: any(str(i).startswith("desempenho_") for i in x["antecedents"] | x["consequents"]), axis=1)]


REG = {(0.03, 0.3): "241 (1,039)", (0.03, 0.4): "55 (1,091)", (0.03, 0.5): "10 (1,299)",
       (0.05, 0.5): "3 (1,350)"}
linhas = []
for sup in [0.03, 0.05, 0.08, 0.10]:
    for conf in [0.3, 0.4, 0.5, 0.6, 0.7]:
        d = com_desempenho(regras(binario, sup, conf))
        linhas.append({"Suporte": sup, "Confiança": conf, "Regras com desempenho": len(d),
                       "Lift médio": round(d["lift"].mean(), 3) if len(d) else "—",
                       "Registro": REG.get((sup, conf), "0" if conf >= 0.6 else "—")})
grade = pd.DataFrame(linhas).set_index(["Suporte", "Confiança"])
grade.index = [f"{s} / {c}" for s, c in grade.index]
grade.index.name = "Suporte / confiança (regras com o desempenho na conclusão)"

# metades
a = binario.sample(frac=0.5, random_state=42)
b = binario.drop(a.index)
chave = lambda r: set(zip(r["antecedents"].map(frozenset), r["consequents"].map(frozenset)))
ra, rb = com_desempenho(regras(a, 0.03, 0.5)), com_desempenho(regras(b, 0.03, 0.5))
comuns = chave(ra) & chave(rb)
met = pd.DataFrame([{"Metade A": len(ra), "Metade B": len(rb), "Em comum": len(comuns),
                     "Em comum com oportunidades_ic_6": sum(any("oportunidades_ic_6" in str(i) for i in x | y) for x, y in comuns),
                     "Registro": "13 / 9 / 6 (5 com oportunidades_ic_6)"}], index=["0,03 / 0,5"])
met.index.name = "Configuração"
lista = pd.DataFrame([{"Antecedente": " + ".join(sorted(x)), "Consequente": " + ".join(sorted(y))} for x, y in comuns])
lista.index = range(1, len(lista) + 1)
lista.index.name = "Regra"

# funil da produção
todas = regras(binario, 0.03, 0.5)
simples = todas[(todas["antecedents"].map(len) + todas["consequents"].map(len)) <= 3]
pub = simples.sort_values("lift", ascending=False).head(50)
funil = pd.DataFrame([{"Regras": len(todas), "Até 3 itens": len(simples), "Publicadas": len(pub),
                       "Publicadas com desempenho (em qualquer lado)": len(desempenho_em_qualquer_lado(pub)),
                       "Registro": "2.417 / 377 / 50 / 4"}], index=["0,03 / 0,5"])
funil.index.name = "Configuração"
ex.gravar("ea_exploracao_associacao.md", "EA — Exploração das regras de associação", [
    (f"Base: {len(binario)} estudantes.", grade), ("Validação em duas metades:", met), (None, lista),
    ("Funil da produção:", funil)])
