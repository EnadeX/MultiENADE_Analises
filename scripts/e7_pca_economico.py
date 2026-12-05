"""
E7 — Etapa 7: condensar as variáveis econômicas com PCA (reconstrução).

Registro:
1) produção, 15 variáveis: CV 0,400 / teste 0,482;
2) bloco econômico completo sem PCA (30 variáveis): 0,395 / 0,448;
3) PCA no bloco misto (ordinais + QE_I11 + QE_I12), 1 a 5 componentes: 0,365–0,403 / 0,417–0,469;
4) PCA só nas 3 ordinais (QE_I08, QE_I09, QE_I10), 1 a 3 componentes: 0,424–0,429 / 0,485–0,499;
   com 2 componentes: CV 0,424 / teste 0,499 (escolhido; 1º componente com 71% da variância).
Como na época, a PCA é ajustada com todos os cursos (o ajuste dentro de cada
divisão só veio na verificação, item B1).
"""
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
import _exploracao as ex

V = ["QE_I13", "QE_I08", "QE_I24", "QE_I15", "QE_I04", "QE_I12", "QE_I57", "QE_I11",
     "QE_I10", "QE_I19", "QE_I09", "CO_TURNO_GRADUACAO"]
b = ex.montar(V)
ORD = ["QE_I08_media", "QE_I09_media", "QE_I10_media"]
OUTRAS = [c for c in ex.SELECAO_15 if c not in ORD + ["QE_I11_A", "QE_I12_A"]]  # 10
I11 = [c for c in b.columns if c.startswith("QE_I11_")]
I12 = [c for c in b.columns if c.startswith("QE_I12_")]


def com_pca(colunas_bloco, k, prefixo):
    z = StandardScaler().fit_transform(b[colunas_bloco])
    p = PCA(n_components=k, random_state=42).fit(z)
    comp = pd.DataFrame(p.transform(z), columns=[f"{prefixo}{i + 1}" for i in range(k)])
    return comp, p.explained_variance_ratio_


linhas = []
def linha(nome, colunas, base, reg):
    r = ex.avaliar(ex.rf(ex.HP_NOVO), base, colunas=colunas)
    r["Registro (CV / teste)"] = reg
    linhas.append(pd.Series(r, name=nome))

linha("1) Produção: 15 variáveis", ex.SELECAO_15, b, "0,400 / 0,482")
linha("2) Bloco completo sem PCA", ORD + I11 + I12 + OUTRAS, b, "0,395 / 0,448")
for k in range(1, 6):
    comp, var = com_pca(ORD + I11 + I12, k, "MISTO_")
    bb = pd.concat([b, comp], axis=1)
    linha(f"3) PCA no bloco misto, {k} comp. (1º: {var[0]:.0%})", OUTRAS + list(comp.columns), bb,
          "0,365–0,403 / 0,417–0,469")
for k in range(1, 4):
    comp, var = com_pca(ORD, k, "PCA_ECON_")
    bb = pd.concat([b, comp], axis=1)
    linha(f"4) PCA só nas 3 ordinais, {k} comp. (1º: {var[0]:.1%})",
          OUTRAS + ["QE_I11_A", "QE_I12_A"] + list(comp.columns), bb,
          "0,424 / 0,499" if k == 2 else "0,424–0,429 / 0,485–0,499")
tab = pd.DataFrame(linhas)
tab.index.name = "Cenário"
ex.gravar("e7_pca_economico.md", "E7 — PCA econômica", [(None, tab)])
