"""
A1 — Clusters publicados × categoria administrativa (seção 4.3; L8 e C8).

- tabela cluster × CO_CATEGAD, × tipo (pública/privada), × área, × região, × modalidade;
- concordância entre a partição e "pública" (ARI, como no critério C6; também NMI);
- silhouette média e por cluster, no mesmo espaço padronizado do K-Means de produção,
  e a silhouette das partições simples "pública × privada" e "gratuito × pago"
  (QE_I11_A > 0,5), para comparar;
- NT_GER dentro de cada cluster (média simples dos cursos, ponderada por alunos,
  desvio) e por cluster × área;
- perfil para os nomes (critério C8): as variáveis de ENTRADA com maior diferença
  padronizada entre a média do cluster e a média geral. CO_CATEGAD não entra no nome.

Usa a partição corrigida do plano B7 (k = 3 confirmado no A2; semente 42, n_init = 50), em memória,
e compara com a partição publicada.
Só leitura. Saídas: a1_cluster_x_categoria.md, a1_perfil_clusters.csv
"""
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score, silhouette_samples, silhouette_score

import _comum as c

# Rótulos conferidos no dicionário do INEP (ENADE 2021, aba de variáveis do questionário)
ROTULO_ITENS = {
    **{f"QE_I63_{n}": f"QE_I63 = {n} (\"ambientes e equipamentos das aulas práticas foram adequados\"; "
                      f"1 = discordo totalmente, 6 = concordo totalmente)" for n in range(1, 7)},
    "QE_I15_A": "ingresso sem ação afirmativa",
    "QE_I15_B": "ação afirmativa: critério étnico-racial",
    "QE_I15_C": "ação afirmativa: critério de renda",
    "QE_I15_D": "ação afirmativa: ter estudado em escola pública ou particular com bolsa",
    "QE_I15_E": "ação afirmativa: dois ou mais critérios",
    "QE_I15_F": "ação afirmativa: outro sistema",
    "QE_I11_A": "nenhum financiamento, curso gratuito",
    "QE_I11_B": "nenhum financiamento, curso não gratuito",
    "QE_I11_C": "ProUni integral",
    "QE_I11_D": "ProUni parcial, apenas",
    "QE_I11_E": "FIES, apenas",
    "QE_I11_F": "ProUni parcial e FIES",
    "QE_I11_G": "bolsa de governo estadual, distrital ou municipal",
    "QE_I11_H": "bolsa da própria instituição",
    "QE_I11_I": "bolsa de outra entidade",
    "QE_I11_J": "financiamento da própria instituição",
    "QE_I11_K": "financiamento bancário",
}


def main() -> int:
    rel = c.Relatorio("A1 — Clusters (partição corrigida B7) × categoria administrativa")
    _, mc, _ = c.importar_backend()
    treinado, entradas, z = c.clusters_b7(mc)
    cursos = pd.read_csv(c.SAIDA / "a5_cursos_modelados.csv", dtype={"CO_CURSO": str, "CO_CATEGAD": str})
    df = treinado.merge(cursos[["CO_CURSO", "area", "categoria", "tipo", "regiao", "modalidade", "CO_CATEGAD"]],
                        on="CO_CURSO", how="left", validate="one_to_one")
    rel.checar("Todos os 161 cursos têm categoria (saída do A5)", df["tipo"].notna().all() and len(df) == 161)
    rel.checar("Partição B7 = solução de menor inércia do A2 (grupos 74 / 8 / 79)",
               sorted(df["Cluster_ID"].value_counts()) == [8, 74, 79])

    publicado = pd.read_csv(c.MDL_CLUSTERS / "dados_clusters_treinado.csv", dtype={"CO_CURSO": str})
    pub = df[["CO_CURSO", "Cluster_Nome"]].merge(publicado[["CO_CURSO", "Cluster_ID", "Cluster_Nome"]],
                                                 on="CO_CURSO", suffixes=("_B7", "_publicado"))
    mig = pd.crosstab(pub["Cluster_Nome_publicado"], pub["Cluster_Nome_B7"], margins=True, margins_name="Total")
    mig.index.name = "publicado ↓ / B7 →"
    rel.info("## Da partição publicada (semente 42, n_init 10) para a corrigida (B7, n_init 50)\n\n"
             f"ARI entre as duas: {adjusted_rand_score(pub['Cluster_ID'], df['Cluster_ID']):.3f}\n\n" + c.tabela_md(mig))

    nome = df["Cluster_Nome"]
    publica = (df["tipo"] == "Pública").astype(int)
    gratuito = (df["QE_I11_A"] > 0.5).astype(int)

    # ---------- tabelas de cruzamento
    for col, titulo in [("categoria", "categoria administrativa"), ("tipo", "tipo de instituição"),
                        ("area", "área"), ("regiao", "região"), ("modalidade", "modalidade")]:
        t = pd.crosstab(df[col], nome, margins=True, margins_name="Total")
        t.index.name = col
        rel.info(f"## Cluster × {titulo}\n\n" + c.tabela_md(t))

    # ---------- concordância
    ari_pub = adjusted_rand_score(publica, df["Cluster_ID"])
    ari_grat = adjusted_rand_score(gratuito, df["Cluster_ID"])
    nmi_pub = normalized_mutual_info_score(publica, df["Cluster_ID"])
    alto_pub = ((nome == "Desempenho Alto") == (publica == 1)).mean()
    rel.info("## Concordância entre a partição e o tipo de instituição\n\n"
             f"- ARI (partição × pública): **{ari_pub:.3f}**; NMI: {nmi_pub:.3f}\n"
             f"- ARI (partição × gratuito, QE_I11_A > 0,5): {ari_grat:.3f}\n"
             f"- ARI (pública × gratuito): {adjusted_rand_score(publica, gratuito):.3f}\n"
             f"- \"Alto\" coincide com \"pública\" em {alto_pub:.1%} dos 161 cursos\n"
             f"- Correlação QE_I11_A × pública: {np.corrcoef(df['QE_I11_A'], publica)[0, 1]:.3f}\n\n"
             "Leitura pelo critério C6 (ARI ≥ 0,50 continua; 0,20–0,50 parcial; < 0,20 some): este é o valor "
             "**com** QE_I11; é a referência para o teste sem QE_I11 (A6).")
    rel.checar("Referência C6 calculada (ARI com QE_I11)", True, f"ARI = {ari_pub:.3f}")

    # ---------- silhouette
    sil = silhouette_samples(z, df["Cluster_ID"])
    por = pd.Series(sil).groupby(nome.values).agg(["mean", "min", "size"]).round(3)
    por.index.name = "cluster"
    rel.info("## Silhouette (espaço padronizado do K-Means de produção, 23 variáveis)\n\n"
             f"- Partição B7: **{sil.mean():.3f}**\n"
             f"- Partição pública × privada: {silhouette_score(z, publica):.3f}\n"
             f"- Partição gratuito × pago: {silhouette_score(z, gratuito):.3f}\n"
             f"- Cursos com silhouette negativa (mal encaixados): {(sil < 0).sum()}\n\n" + c.tabela_md(por))

    # ---------- nota dentro de cada cluster
    def resumo(g):
        return pd.Series({"cursos": len(g), "alunos": int(g["QT_ALUNOS"].sum()),
                          "NT_GER média simples": round(g["NT_GER"].mean(), 2),
                          "NT_GER ponderada por alunos": round(np.average(g["NT_GER"], weights=g["QT_ALUNOS"]), 2),
                          "desvio": round(g["NT_GER"].std(), 2),
                          "mín": round(g["NT_GER"].min(), 2), "máx": round(g["NT_GER"].max(), 2)})
    nota = df.groupby("Cluster_Nome").apply(resumo, include_groups=False)
    nota.index.name = "cluster"
    na = df.pivot_table(index="Cluster_Nome", columns="area", values="NT_GER", aggfunc=["mean", "size"]).round(2)
    na.columns = [f"{'média' if a == 'mean' else 'cursos'} — {b}" for a, b in na.columns]
    na.index.name = "cluster"
    nt = df.pivot_table(index="Cluster_Nome", columns="tipo", values="NT_GER", aggfunc="mean").round(2)
    nt.index.name = "cluster"
    rel.info("## NT_GER por cluster\n\n" + c.tabela_md(nota) + "\n\nPor cluster × área:\n\n" + c.tabela_md(na)
             + "\n\nPor cluster × tipo (média simples):\n\n" + c.tabela_md(nt))

    # ---------- perfil para os nomes (C8)
    zdf = pd.DataFrame(z, columns=entradas)
    perfil = zdf.groupby(nome.values).mean().T  # média padronizada (desvios da média geral)
    bruto = df.groupby("Cluster_Nome")[entradas].mean().T
    geral = df[entradas].mean()
    linhas = []
    for cl in perfil.columns:
        top = perfil[cl].abs().sort_values(ascending=False).head(3).index
        for v in top:
            linhas.append({"cluster": cl, "variável": v, "rótulo": ROTULO_ITENS[v],
                           "diferença padronizada": round(perfil.loc[v, cl], 2),
                           "média no cluster": round(bruto.loc[v, cl], 3), "média geral": round(geral[v], 3)})
    top = pd.DataFrame(linhas).set_index("cluster")
    rel.info("## Perfil para os nomes (critério C8)\n\nAs 3 variáveis de entrada que mais distinguem cada "
             "cluster (média do cluster em desvios-padrão da média geral):\n\n" + c.tabela_md(top)
             + "\n\nVariáveis de entrada (proporção de alunos do curso em cada resposta): QE_I63 = \"Os ambientes e "
               "equipamentos destinados às aulas práticas foram adequados ao curso\" (1 a 6); QE_I15 = ingresso por "
               "ação afirmativa; QE_I11 = bolsa ou financiamento das mensalidades. Rótulos do dicionário do INEP.")

    perfil.round(3).to_csv(c.SAIDA / "a1_perfil_clusters.csv")
    caminho = rel.gravar("a1_cluster_x_categoria.md")
    print(f"\nResumo gravado em {caminho}")
    return 1 if rel.falhas else 0


if __name__ == "__main__":
    sys.exit(main())
