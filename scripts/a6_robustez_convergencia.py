"""
A6 — Robustez da convergência (alerta 1; critério C6; decisão D1).

(i) K-Means SEM QE_I11 (só QE_I63 e QE_I15, 12 variáveis), k = 3, semente 42, n_init = 50 (B7):
    a divisão público × privado ainda aparece? ARI com "pública" contra a referência com QE_I11 (A1).
    Também cada bloco sozinho (QE_I63; QE_I15; QE_I11) e a estabilidade em 20 sementes.
(ii) Regressão sem QE_I11_A (13 variáveis) na validação 10 × 5, contra as 14 (degrau 3). Os degraus
    4 (com CO_CATEGAD) e 5 (sem todas as substitutas) ficam no A8.
(iii) O modelo explica a nota DENTRO das públicas e DENTRO das privadas? R² dentro do grupo das previsões
    fora da dobra (soma dos erros² / variação em torno da média do grupo), por repetição.
    O degrau 1 (só "pública") tem R² dentro do grupo = 0 por construção; o que passar disso é
    explicação além da categoria.

Só leitura. Saídas: a6_robustez_convergencia.md
"""
import sys
from itertools import combinations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.model_selection import KFold
from sklearn.preprocessing import StandardScaler

import _alvo as al
import _comum as c
import _escada as es

def _leitura_c6(ari):
    if ari >= 0.50:
        return "**continua** (≥ 0,50): a divisão é robusta; aparece também por cotas e infraestrutura percebida"
    if ari >= 0.20:
        return "**parcial** (0,20–0,50): reportar como número contínuo e dizer quais blocos ainda separam"
    return ("**some** (< 0,20): a separação institucional nos perfis vem de um único item, o de financiamento "
            "(reforça o \"qualifica\": o eixo é estreito)")


def _kmeans(df, cols, semente=42):
    z = StandardScaler().fit_transform(df[cols])
    lab = KMeans(3, random_state=semente, n_init=c.N_INICIALIZACOES_KMEANS).fit_predict(z)
    return lab, z


def main() -> int:
    mr, mc, _ = c.importar_backend()
    rel = c.Relatorio("A6 — Robustez da convergência (alerta 1)")

    # ------------------------------------------------------------ (i) clusters sem QE_I11
    clu, entradas, z_full = c.clusters_b7(mc)
    cursos = pd.read_csv(c.SAIDA / "a5_cursos_modelados.csv", dtype=str)
    clu = clu.merge(cursos[["CO_CURSO", "tipo", "categoria", "area"]], on="CO_CURSO", how="left", validate="one_to_one")
    publica = (clu["tipo"] == "Pública").astype(int)
    ref = adjusted_rand_score(publica, clu["Cluster_ID"])
    rel.checar("Referência com QE_I11 = A1 (partição B7)", abs(ref - 0.855) < 5e-4, f"ARI = {ref:.3f}")

    blocos = {"sem QE_I11 (QE_I63 + QE_I15, 12 variáveis)": [v for v in entradas if not v.startswith("QE_I11")],
              "só QE_I63 (aulas práticas, 6)": [v for v in entradas if v.startswith("QE_I63")],
              "só QE_I15 (ação afirmativa, 6)": [v for v in entradas if v.startswith("QE_I15")],
              "só QE_I11 (financiamento, 11)": [v for v in entradas if v.startswith("QE_I11")],
              "todas (23, referência)": entradas}
    linhas, parts = [], {}
    for nome, cols in blocos.items():
        lab, z = _kmeans(clu, cols)
        parts[nome] = lab
        labs = [_kmeans(clu, cols, s)[0] for s in range(20)]
        estab = np.mean([adjusted_rand_score(a, b) for a, b in combinations(labs, 2)])
        linhas.append({"variáveis": nome, "ARI com pública": round(adjusted_rand_score(publica, lab), 3),
                       "ARI com a partição B7": round(adjusted_rand_score(clu["Cluster_ID"], lab), 3),
                       "silhouette": round(silhouette_score(z, lab), 3), "estabilidade (20 sementes)": round(estab, 3),
                       "tamanhos": "/".join(map(str, sorted(np.bincount(lab), reverse=True)))})
    t = pd.DataFrame(linhas).set_index("variáveis")
    ari_sem = t.iloc[0]["ARI com pública"]
    rel.info("## (i) Agrupamento sem QE_I11 (k = 3, semente 42, n_init 50)\n\n" + c.tabela_md(t)
             + f"\n\n**Critério C6:** ARI sem QE_I11 = {ari_sem:.3f} (referência com QE_I11 = {ref:.3f}) → "
             + _leitura_c6(ari_sem) + ".")
    lab = pd.Series(parts[list(blocos)[0]], name="grupo (sem QE_I11)")
    ct = pd.crosstab(lab, clu["categoria"])
    ct["CC"] = pd.crosstab(lab, clu["area"]).iloc[:, 0]
    ct["SI"] = pd.crosstab(lab, clu["area"]).iloc[:, 1]
    ct["NT_GER média"] = clu.groupby(lab)["NT_GER"].mean().round(2)
    ct.index.name = "grupo (sem QE_I11)"
    rel.info("Composição dos grupos sem QE_I11:\n\n" + c.tabela_md(ct))
    rel.checar("Critério C6 aplicado", True, f"ARI = {ari_sem:.3f}")

    # ------------------------------------------------------------ (ii) regressão sem QE_I11_A
    base = al.adicionar_alvos(es.base_escada(mr))
    todos = es.degraus(mr)
    sem_a = [v for v in mr.COLUNAS_FEATURES if v != "QE_I11_A"]
    lista = [todos["1"], todos["2"], todos["3"], es.Degrau("3-I11A", "13 variáveis, sem QE_I11_A (RF)", es._rf(sem_a))]
    res = es.validar(base, lista, ["NT_GER_c"])
    rs = es.resumo(res).reset_index().set_index("alvo")
    cmp = pd.DataFrame([es.comparar(res, "NT_GER_c", "3-I11A", "3")]).set_index("alvo")
    rel.info("## (ii) Regressão sem QE_I11_A (alvo NT_GER_c, 10 × 5)\n\n" + c.tabela_md(rs)
             + "\n\nO 3 ganha do modelo sem QE_I11_A? (critério C3)\n\n" + c.tabela_md(cmp))

    # ------------------------------------------------------------ (iii) dentro das públicas e das privadas
    pub = base["publica"].values
    y = base["NT_GER_c"].values
    regs = {"2": todos["2"], "3": todos["3"]}
    r2g = {(d, g): [] for d in regs for g in ("pública", "privada")}
    for s in es.SEMENTES:
        prev = {d: np.zeros(len(base)) for d in regs}
        for itr, ite in KFold(es.N_DOBRAS, shuffle=True, random_state=s).split(base):
            tr, te = es._pca_na_dobra(base.iloc[itr], base.iloc[ite])
            for d, deg in regs.items():
                prev[d][ite] = deg.ajustar_prever(tr, te, "NT_GER_c", "QT_ALUNOS")
        for d in regs:
            for g, m in (("pública", pub == 1), ("privada", pub == 0)):
                sse = ((y[m] - prev[d][m]) ** 2).sum()
                sst = ((y[m] - y[m].mean()) ** 2).sum()
                r2g[(d, g)].append(1 - sse / sst)
    tg = pd.DataFrame([{"modelo": f"{d}: {todos[d].descricao}", "grupo": g, "cursos": int((pub == (g == "pública")).sum()),
                        "R² dentro do grupo (média)": round(np.mean(v), 3), "desvio": round(np.std(v), 3),
                        "repetições > 0": f"{int((np.array(v) > 0).sum())}/10"}
                       for (d, g), v in r2g.items()]).set_index("modelo")
    rel.info("## (iii) Explicação dentro das públicas e dentro das privadas (alvo NT_GER_c, fora da dobra)\n\n"
             "R² em torno da média do próprio grupo. O degrau 1 (só \"pública\") dá 0 por construção. "
             "A referência (média do grupo calculada com todos os cursos do grupo) é exigente: um modelo que erra "
             "o nível do grupo é penalizado, então este R² é conservador.\n\n" + c.tabela_md(tg))

    caminho = rel.gravar("a6_robustez_convergencia.md")
    print(f"\nResumo gravado em {caminho}")
    return 1 if rel.falhas else 0


if __name__ == "__main__":
    sys.exit(main())
