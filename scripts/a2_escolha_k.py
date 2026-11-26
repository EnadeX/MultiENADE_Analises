"""
A2 — Escolha do número de grupos k (critério C5, decisão D5).

- k de 2 a 8, mesma padronização (StandardScaler nas 23 entradas) e mesmo K-Means
  de produção (n_init=10), com 20 sementes (0 a 19) por k.
- Estabilidade: ARI médio entre as partições das 20 sementes (190 pares).
- Elegível: estabilidade ≥ 0,80. Entre os elegíveis, maior silhouette média.
- Regra de permanência: se a silhouette de k = 3 ficar a menos de 0,02 da melhor, mantém k = 3.
- Para k = 2, 3, 4 e o k escolhido: cruzamento com o tipo de instituição e a área, ARI com "pública".

Só leitura. Saídas: a2_escolha_k.md, a2_escolha_k.csv
"""
import sys
from itertools import combinations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

import _comum as c

KS = range(2, 9)
SEMENTES = range(20)
ESTABILIDADE_MIN = 0.80
MARGEM_K3 = 0.02


def main() -> int:
    _, mc, _ = c.importar_backend()
    rel = c.Relatorio("A2 — Escolha do número de grupos (k)")

    base = c.base_clusters(mc)
    base["CO_CURSO"] = base["CO_CURSO"].astype(str)
    entradas = [col for col in base.columns if col not in ("CO_CURSO", "QT_ALUNOS", "NT_GER")]
    z = StandardScaler().fit_transform(base[entradas])
    cursos = pd.read_csv(c.SAIDA / "a5_cursos_modelados.csv", dtype=str)
    base = base.merge(cursos[["CO_CURSO", "tipo", "categoria", "area"]], on="CO_CURSO", how="left", validate="one_to_one")
    publica = (base["tipo"] == "Pública").astype(int)
    rel.checar("Base com 161 cursos, 23 entradas e tipo conhecido",
               len(base) == 161 and len(entradas) == 23 and base["tipo"].notna().all())

    # conferência: k = 3, semente 42 reproduz a partição publicada
    publicado = pd.read_csv(c.MDL_CLUSTERS / "dados_clusters_treinado.csv", dtype={"CO_CURSO": str})
    publicado = base[["CO_CURSO"]].merge(publicado, on="CO_CURSO", how="left")
    k3_42 = KMeans(3, random_state=42, n_init=10).fit_predict(z)
    rel.checar("k = 3, semente 42 reproduz os clusters publicados",
               adjusted_rand_score(k3_42, publicado["Cluster_ID"]) == 1.0)

    linhas, particoes = [], {}
    for k in KS:
        labs, sils, inercias = [], [], []
        for s in SEMENTES:
            km = KMeans(k, random_state=s, n_init=10).fit(z)
            labs.append(km.labels_)
            sils.append(silhouette_score(z, km.labels_))
            inercias.append(km.inertia_)
        estab = np.mean([adjusted_rand_score(a, b) for a, b in combinations(labs, 2)])
        melhor = labs[int(np.argmin(inercias))]
        particoes[k] = melhor
        linhas.append({"k": k, "estabilidade (ARI médio)": round(estab, 3), "silhouette média": round(np.mean(sils), 3),
                       "silhouette desvio": round(np.std(sils), 3), "ARI com pública": round(adjusted_rand_score(publica, melhor), 3),
                       "menor grupo (cursos)": int(np.bincount(melhor).min()), "elegível": estab >= ESTABILIDADE_MIN})
    t = pd.DataFrame(linhas).set_index("k")
    t.to_csv(c.SAIDA / "a2_escolha_k.csv")

    eleg = t[t["elegível"]]
    if eleg.empty:
        escolhido, motivo = None, "nenhum k atingiu a estabilidade mínima"
    else:
        melhor_k = int(eleg["silhouette média"].idxmax())
        sil_melhor = eleg.loc[melhor_k, "silhouette média"]
        if 3 in eleg.index and sil_melhor - eleg.loc[3, "silhouette média"] < MARGEM_K3:
            escolhido = 3
            motivo = (f"k = 3 é elegível e está a {sil_melhor - eleg.loc[3, 'silhouette média']:.3f} da melhor "
                      f"silhouette (k = {melhor_k}); regra de permanência → mantém k = 3")
        else:
            escolhido = melhor_k
            motivo = f"k = {melhor_k} tem a maior silhouette entre os elegíveis ({sil_melhor:.3f})"
    rel.info("## Resultado por k (20 sementes cada)\n\n"
             "Estabilidade = ARI médio entre as partições das 20 sementes; silhouette no espaço padronizado das 23 "
             "entradas; \"ARI com pública\" e \"menor grupo\" usam a partição de menor inércia entre as sementes.\n\n"
             + c.tabela_md(t))
    rel.info(f"## Escolha (critério C5)\n\n**k = {escolhido}** — {motivo}.")
    rel.checar("Critério C5 aplicado", escolhido is not None, f"k = {escolhido}")

    for k in sorted({2, 3, 4} | ({escolhido} if escolhido else set())):
        lab = pd.Series(particoes[k], name="grupo")
        nota = base.groupby(lab)["NT_GER"].mean().round(2)
        ct = pd.crosstab(lab, base["categoria"])
        ct["CC"] = pd.crosstab(lab, base["area"]).iloc[:, 0]
        ct["SI"] = pd.crosstab(lab, base["area"]).iloc[:, 1]
        ct["NT_GER média"] = nota
        ct.index.name = "grupo"
        rel.info(f"## k = {k}: grupos × categoria administrativa e área\n\n"
                 f"ARI com pública = {adjusted_rand_score(publica, lab):.3f}; ARI com a partição publicada = "
                 f"{adjusted_rand_score(publicado['Cluster_ID'], lab):.3f}\n\n" + c.tabela_md(ct))

    caminho = rel.gravar("a2_escolha_k.md")
    print(f"\nResumo gravado em {caminho}")
    return 1 if rel.falhas else 0


if __name__ == "__main__":
    sys.exit(main())
