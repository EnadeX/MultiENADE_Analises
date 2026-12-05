"""
EC — Exploração do agrupamento (reconstrução).

Registro (EXPLORACAO_MODELO_CLUSTERS.md), K-Means com k = 3:
- com NT_GER como entrada: silhouette 0,133; sem: 0,142 (infraestrutura + cotas, 12 variáveis);
- + renda (13): 0,136; + bolsa/financiamento QE_I11 (23): 0,211, grupos 73/16/72,
  NT_GER média 34,75 a 39,80 (diferença 5,0); + renda + bolsa (24): 0,201, um grupo com 8 cursos.
Como na época: K-Means com random_state=42 e n_init=10, padronização das entradas.
Também mostra n_init=50 (correção B7 da verificação) para a configuração escolhida.
"""
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
import _exploracao as ex

cs = ex.cursos()
base = ex.alvo(cs)
for p in [ex.likert_proporcao("QE_I63", cs), ex.proporcao("QE_I15", cs)]:
    base = base.merge(p, on="CO_CURSO", how="inner")
base = base[base["QT_ALUNOS"] >= 5]
renda = ex.ordinal("QE_I08", cs)
bolsa = ex.proporcao("QE_I11", cs)
base = base.merge(renda, on="CO_CURSO", how="left").merge(bolsa, on="CO_CURSO", how="left").fillna(0).reset_index(drop=True)
INFRA_COTAS = [c for c in base.columns if c.startswith("QE_I63_") or c.startswith("QE_I15_")]
BOLSA = [c for c in base.columns if c.startswith("QE_I11_")]


def rodar(nome, cols, reg, n_init=10):
    z = StandardScaler().fit_transform(base[cols])
    rot = KMeans(3, random_state=42, n_init=n_init).fit_predict(z)
    notas = base.groupby(rot)["NT_GER"].mean()
    tam = pd.Series(rot).value_counts().sort_index()
    return pd.Series({"Entradas": len(cols), "Silhouette": silhouette_score(z, rot),
                      "Cursos por grupo": "/".join(str(tam[i]) for i in notas.sort_values(ascending=False).index),
                      "NT_GER média por grupo": " / ".join(f"{v:.2f}" for v in notas.sort_values(ascending=False)),
                      "Diferença máx. − mín.": notas.max() - notas.min(), "Registro": reg}, name=nome)


linhas = [
    rodar("Infraestrutura + cotas, COM a nota", INFRA_COTAS + ["NT_GER"], "0,133; 39,14 / 35,84 / 35,22"),
    rodar("Infraestrutura + cotas, sem a nota", INFRA_COTAS, "0,142; 38,36 / 36,79 / 36,19 (dif. 2,2)"),
    rodar("+ renda", INFRA_COTAS + ["QE_I08_media"], "0,136; diferença quase igual"),
    rodar("+ bolsa/financiamento (escolhido)", INFRA_COTAS + BOLSA, "0,211; 73/16/72; 39,80 / 37,57 / 34,75 (dif. 5,0)"),
    rodar("+ renda + bolsa", INFRA_COTAS + ["QE_I08_media"] + BOLSA, "0,201; um grupo com 8 cursos"),
    rodar("+ bolsa/financiamento, n_init = 50 (correção da verificação)", INFRA_COTAS + BOLSA, "artigo: 74/79/8", n_init=50),
]
tab = pd.DataFrame(linhas)
tab.index.name = "Entradas do K-Means"
ex.gravar("ec_exploracao_clusters.md", "EC — Exploração do agrupamento", [(f"Base: {len(base)} cursos.", tab)])
