"""
E3 — Etapa 3: dispersão por curso × variáveis institucionais (reconstrução).

Registro: E1) médias + proporções, 28 variáveis: CV 0,221 / teste 0,492;
E2) + desvio-padrão, 36: 0,229 / 0,466; E3) + institucional, 39: 0,256 / 0,486;
E4) tudo, 47: 0,259 / 0,470. Conclusão: institucional ajuda (+0,035 de CV),
desvio-padrão não; desvio descartado.
"""
import pandas as pd
import _exploracao as ex

V = ex.ORIGINAIS + ex.NOVAS_ETAPA1
cen = {
    "E1) médias + proporções": (ex.montar(V), "0,221 / 0,492"),
    "E2) + desvio-padrão": (ex.montar(V, desvio=True), "0,229 / 0,466"),
    "E3) + institucional": (ex.montar(V, inst=True), "0,256 / 0,486"),
    "E4) + desvio + institucional": (ex.montar(V, desvio=True, inst=True), "0,259 / 0,470"),
}
linhas = []
for nome, (b, reg) in cen.items():
    r = ex.avaliar(ex.rf(ex.HP_NOVO), b)
    r["Registro (CV / teste)"] = reg
    linhas.append(pd.Series(r, name=nome))
tab = pd.DataFrame(linhas)
tab.index.name = "Cenário"
ex.gravar("e3_dispersao_institucional.md", "E3 — Dispersão por curso × variáveis institucionais", [(None, tab)])
