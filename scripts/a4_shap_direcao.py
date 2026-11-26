"""
A4 — Direção, unidade e blocos do SHAP; cargas do PCA econômico (seção 4.2; C7, D6; alerta 2).

1. PCA econômico (o de produção, nos 161 cursos): cargas, variância explicada e regra C7 para o nome
   de PCA_ECON_1; correlação dos componentes com "pública" e com SI.
2. Correlação das 14 variáveis com "pública" e com SI.
3. SHAP em três versões:
   (a) produção: modelo publicado (rf_regressor.joblib, só leitura), nota bruta, nos próprios cursos de ajuste
       — deve reproduzir o publicado (PCA_ECON_1 = 1,735);
   (b) alvo principal NT_GER_c, modelo ajustado em 100% dos cursos (como o publicado seria após L2);
   (c) alvo principal, FORA DA DOBRA: validação 10 × 5 com PCA dentro da dobra; cada curso recebe o SHAP de
       modelos que não o viram (média das 10 repetições).
   Para cada variável: média |SHAP| em pontos, direção (correlação valor × SHAP) e efeito típico
   (SHAP médio no quartil de cima − no quartil de baixo da variável).
4. Blocos (alerta 2): substitutas do tipo de instituição × índice econômico × demais, como média do
   |soma dos SHAP do bloco| por curso.
5. Por cluster (partição B7): erro fora da dobra e SHAP médio de cada bloco.

Só leitura. Saídas: a4_shap_direcao.md, a4_shap_variaveis.csv
"""
import sys

import joblib
import numpy as np
import pandas as pd
import shap
from sklearn.decomposition import PCA
from sklearn.model_selection import KFold
from sklearn.preprocessing import StandardScaler

import _alvo as al
import _comum as c
import _escada as es

# Rótulos conferidos no dicionário do INEP (ENADE 2021)
ROTULO = {
    "QE_I57": "professores demonstraram domínio dos conteúdos (média 1–6)",
    "QE_I15_C": "ingresso por cota de renda (proporção)",
    "QE_I15_E": "ingresso por cota com dois ou mais critérios (proporção)",
    "QE_I04_media": "escolaridade do pai (média 0 = nenhuma … 5 = pós-graduação)",
    "CO_TURNO_GRADUACAO_4": "turno noturno (proporção)",
    "QE_I13_A": "nenhuma bolsa acadêmica (proporção)",
    "QE_I13_B": "bolsa de iniciação científica (proporção)",
    "QE_I13_D": "bolsa de monitoria/tutoria (proporção)",
    "QE_I24_A": "idioma estrangeiro na instituição, só presencial (proporção)",
    "QE_I12_A": "nenhum auxílio de permanência (proporção)",
    "QE_I11_A": "nenhum financiamento, curso gratuito (proporção)",
    "QE_I19_B": "maior incentivo para cursar veio dos pais (proporção)",
    "PCA_ECON_1": "1º componente econômico (renda, situação financeira, trabalho)",
    "PCA_ECON_2": "2º componente econômico",
}
ROTULO_ECON = {
    "QE_I08_media": "renda familiar (0 = até 1,5 SM … 6 = acima de 30 SM)",
    "QE_I09_media": "situação financeira (0 = sem renda, gastos pagos por programas do governo … "
                    "5 = principal responsável pelo sustento da família)",
    "QE_I10_media": "trabalho (0 = não trabalha … 4 = 40 h semanais ou mais)",
}
BLOCOS = {
    "substitutas do tipo de instituição": es.SUBSTITUTAS,
    "índice econômico": ["PCA_ECON_1", "PCA_ECON_2"],
    "demais": ["QE_I57", "QE_I15_C", "QE_I15_E", "QE_I04_media", "QE_I24_A", "QE_I19_B"],
}


def _pca_orientado(tr, te, cargas_ref):
    """PCA econômico ajustado no treino, com o sinal de cada componente alinhado às cargas globais."""
    sc = StandardScaler().fit(tr[es.COLUNAS_ECON])
    pca = PCA(n_components=2, random_state=42).fit(sc.transform(tr[es.COLUNAS_ECON]))
    sinal = np.sign((pca.components_ * cargas_ref).sum(axis=1))
    out = []
    for d in (tr, te):
        d = d.copy()
        comp = pca.transform(sc.transform(d[es.COLUNAS_ECON])) * sinal
        d["PCA_ECON_1"], d["PCA_ECON_2"] = comp[:, 0], comp[:, 1]
        out.append(d)
    return out


def _por_variavel(sv: np.ndarray, x: pd.DataFrame) -> pd.DataFrame:
    linhas = []
    for j, v in enumerate(x.columns):
        q1, q3 = x[v].quantile([0.25, 0.75])
        baixo, cima = sv[(x[v] <= q1).values, j], sv[(x[v] >= q3).values, j]
        dirc = np.corrcoef(x[v], sv[:, j])[0, 1] if x[v].std() > 0 else np.nan
        linhas.append({"variável": v, "média |SHAP| (pts)": np.abs(sv[:, j]).mean(), "direção (corr valor × SHAP)": dirc,
                       "efeito típico Q4 − Q1 (pts)": cima.mean() - baixo.mean()})
    return pd.DataFrame(linhas).set_index("variável").sort_values("média |SHAP| (pts)", ascending=False)


def _blocos(sv: np.ndarray, cols: list) -> pd.Series:
    idx = {v: i for i, v in enumerate(cols)}
    return pd.Series({b: np.abs(sv[:, [idx[v] for v in vs]].sum(axis=1)).mean() for b, vs in BLOCOS.items()})


def main() -> int:
    mr, mc, _ = c.importar_backend()
    rel = c.Relatorio("A4 — Direção, unidade e blocos do SHAP; PCA econômico")
    f14 = list(mr.COLUNAS_FEATURES)

    base = al.adicionar_alvos(es.base_escada(mr))
    clu, _, _ = c.clusters_b7(mc)
    base = base.merge(clu[["CO_CURSO", "Cluster_Nome"]], on="CO_CURSO", how="left", validate="one_to_one")
    base["SI"] = (base["CO_GRUPO"] == "4006").astype(int)
    rel.checar("Base com 161 cursos, alvo e cluster B7", len(base) == 161 and base["Cluster_Nome"].notna().all())

    # ------------------------------------------------------------ 1. PCA econômico (produção)
    sc = StandardScaler().fit(base[es.COLUNAS_ECON])
    pca = PCA(n_components=2, random_state=42).fit(sc.transform(base[es.COLUNAS_ECON]))
    comp = pca.transform(sc.transform(base[es.COLUNAS_ECON]))
    for i in range(2):  # mesmo sinal da coluna de produção
        if np.corrcoef(comp[:, i], base[f"PCA_ECON_{i + 1}"])[0, 1] < 0:
            pca.components_[i] *= -1
    cargas = pd.DataFrame(pca.components_.T, index=es.COLUNAS_ECON, columns=["PCA_ECON_1", "PCA_ECON_2"])
    corr_bruta = pd.DataFrame({p: [np.corrcoef(base[p], base[v])[0, 1] for v in es.COLUNAS_ECON]
                               for p in ("PCA_ECON_1", "PCA_ECON_2")}, index=es.COLUNAS_ECON)
    tab = cargas.round(3).join(corr_bruta.round(3), rsuffix=" (corr. com a variável)")
    tab.insert(0, "variável", [ROTULO_ECON[v] for v in tab.index])
    tab.index.name = "coluna"
    l1 = cargas["PCA_ECON_1"].abs()
    if l1["QE_I09_media"] > l1["QE_I08_media"] and l1["QE_I10_media"] > l1["QE_I08_media"]:
        nome = "índice de trabalho e renda"
    elif l1["QE_I08_media"] > l1["QE_I09_media"] and l1["QE_I08_media"] > l1["QE_I10_media"]:
        nome = "índice socioeconômico"
    else:
        nome = "caso misto (QE_I08 não domina nem é superada pelas duas): decisão do autor"
    sinal_renda = "maior renda familiar" if corr_bruta.loc["QE_I08_media", "PCA_ECON_1"] > 0 else "menor renda familiar"
    sinal_trab = "mais trabalho" if corr_bruta.loc["QE_I10_media", "PCA_ECON_1"] > 0 else "menos trabalho"
    rel.info("## PCA econômico (produção, 161 cursos)\n\n"
             f"Variância explicada: PCA_ECON_1 = {pca.explained_variance_ratio_[0]:.1%}; "
             f"PCA_ECON_2 = {pca.explained_variance_ratio_[1]:.1%}. Cargas sobre as variáveis padronizadas:\n\n"
             + c.tabela_md(tab)
             + f"\n\n**Critério C7 → PCA_ECON_1 = {nome}.** Valores altos de PCA_ECON_1 = cursos com {sinal_trab} "
               f"e {sinal_renda} (médias do curso, não do aluno).\n\n"
             + "Correlação com \"pública\" e com SI: "
             + "; ".join(f"{p}: pública {np.corrcoef(base[p], base['publica'])[0, 1]:.3f}, "
                         f"SI {np.corrcoef(base[p], base['SI'])[0, 1]:.3f}" for p in ("PCA_ECON_1", "PCA_ECON_2")))
    cargas_ref = pca.components_.copy()

    # ------------------------------------------------------------ 2. correlações das 14 variáveis
    cor = pd.DataFrame({"rótulo": [ROTULO[v] for v in f14],
                        "corr. com pública": [round(np.corrcoef(base[v], base["publica"])[0, 1], 3) for v in f14],
                        "corr. com SI": [round(np.corrcoef(base[v], base["SI"])[0, 1], 3) for v in f14],
                        "corr. com NT_GER_c": [round(np.corrcoef(base[v], base["NT_GER_c"])[0, 1], 3) for v in f14]},
                       index=pd.Index(f14, name="variável"))
    cor["bloco"] = [next(b for b, vs in BLOCOS.items() if v in vs) for v in f14]
    rel.info("## Correlação das 14 variáveis com \"pública\", SI e o alvo\n\n"
             + c.tabela_md(cor.sort_values("corr. com pública", key=abs, ascending=False)))

    # ------------------------------------------------------------ 3a. SHAP de produção
    rf_pub = joblib.load(c.MDL_REGRESSAO / "rf_regressor.joblib")
    x = base[f14]
    sv_pub = shap.TreeExplainer(rf_pub).shap_values(x)
    pub_publicado = pd.read_csv(c.MDL_REGRESSAO / "dados_shap_importancia.csv").set_index("feature")["importancia_media"]
    dif = (pd.Series(np.abs(sv_pub).mean(axis=0), index=f14) - pub_publicado.loc[f14]).abs().max()
    rel.checar("SHAP do modelo publicado reproduz dados_shap_importancia.csv", dif < 1e-6, f"maior diferença {dif:.2e}")

    # ------------------------------------------------------------ 3b. alvo principal, 100%
    rf_c = mr._criar_random_forest().fit(x, base["NT_GER_c"], sample_weight=base["QT_ALUNOS"])
    sv_c = shap.TreeExplainer(rf_c).shap_values(x)

    # ------------------------------------------------------------ 3c. alvo principal, fora da dobra
    soma = np.zeros((len(base), len(f14)))
    prev = np.zeros(len(base))
    for s in es.SEMENTES:
        for itr, ite in KFold(es.N_DOBRAS, shuffle=True, random_state=s).split(base):
            tr, te = _pca_orientado(base.iloc[itr], base.iloc[ite], cargas_ref)
            m = mr._criar_random_forest().fit(tr[f14], tr["NT_GER_c"], sample_weight=tr["QT_ALUNOS"])
            soma[ite] += shap.TreeExplainer(m).shap_values(te[f14])
            prev[ite] += m.predict(te[f14])
    sv_oof = soma / len(es.SEMENTES)
    base["prev_oof"] = prev / len(es.SEMENTES)
    x_oof = x  # valores das variáveis: os de produção (PCA global, mesma orientação)

    t_pub, t_c, t_oof = _por_variavel(sv_pub, x), _por_variavel(sv_c, x), _por_variavel(sv_oof, x_oof)
    junto = t_oof.round(3)
    junto["média |SHAP| 100% (alvo c)"] = t_c["média |SHAP| (pts)"].round(3)
    junto["média |SHAP| produção (nota bruta)"] = t_pub["média |SHAP| (pts)"].round(3)
    junto["direção produção"] = t_pub["direção (corr valor × SHAP)"].round(3)
    junto.insert(0, "rótulo", [ROTULO[v] for v in junto.index])
    junto.to_csv(c.SAIDA / "a4_shap_variaveis.csv")
    rel.info("## SHAP por variável\n\nColunas principais = alvo NT_GER_c **fora da dobra** (10 × 5, PCA dentro da dobra). "
             "Direção > 0: valor maior da variável empurra a previsão para cima. Efeito típico: diferença de SHAP médio "
             "entre os cursos no quartil de cima e no de baixo da variável, em pontos da nota centrada. "
             "Para comparação: média |SHAP| com o alvo principal em 100% dos cursos e no modelo de produção.\n\n"
             + c.tabela_md(junto))

    # ------------------------------------------------------------ 4. blocos
    b = pd.DataFrame({"fora da dobra (alvo c)": _blocos(sv_oof, f14), "100% (alvo c)": _blocos(sv_c, f14),
                      "produção (nota bruta)": _blocos(sv_pub, f14)})
    parte = (b / b.sum()).map(lambda v: f"{v:.0%}")
    b = b.round(3).astype(str) + " (" + parte + ")"
    b.index.name = "bloco"
    rel.info("## SHAP por bloco (alerta 2)\n\nMédia do |soma dos SHAP do bloco| por curso, em pontos (parte do total). "
             "Substitutas = " + ", ".join(es.SUBSTITUTAS) + ".\n\n" + c.tabela_md(b))

    # ------------------------------------------------------------ 5. por cluster (B7)
    base["erro_oof"] = base["prev_oof"] - base["NT_GER_c"]
    linhas = {}
    for nome_cl, g in base.groupby("Cluster_Nome"):
        i = g.index.values
        linha = {"cursos": len(g), "NT_GER_c média": g["NT_GER_c"].mean(), "previsto fora da dobra": g["prev_oof"].mean(),
                 "erro médio (previsto − real)": g["erro_oof"].mean(), "|erro| médio": g["erro_oof"].abs().mean()}
        idx = {v: k for k, v in enumerate(f14)}
        for bl, vs in BLOCOS.items():
            linha[f"SHAP {bl}"] = sv_oof[np.ix_(i, [idx[v] for v in vs])].sum(axis=1).mean()
        linhas[nome_cl] = linha
    pc = pd.DataFrame.from_dict(linhas, orient="index").round(2)
    pc.index.name = "cluster (B7)"
    rel.info("## Por cluster (partição B7, alvo NT_GER_c fora da dobra, em pontos)\n\n" + c.tabela_md(pc))

    caminho = rel.gravar("a4_shap_direcao.md")
    print(f"\nResumo gravado em {caminho}")
    return 1 if rel.falhas else 0


if __name__ == "__main__":
    sys.exit(main())
