"""
A0 — Conferência da base (critério C0 de CRITERIOS_ANALISE.local.md).

Antes de qualquer conta nova, confere se os CSVs locais reproduzem o que está
publicado pelo sistema. Se algo falhar, os outros scripts não devem rodar.

Só leitura: modelos são carregados (joblib.load) ou reajustados em memória;
nada é gravado fora de MultiENADE_Analises/saida/.

Uso (com o Python do backend):
    ../EnadeX_Backend/.venv/bin/python scripts/a0_conferencia_base.py
"""
import sys

import joblib
import numpy as np
import pandas as pd
import shap
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

import _comum as c

TOL = 1e-6


def _alinhar(recalc: pd.DataFrame, publicado: pd.DataFrame):
    a = recalc.copy()
    b = publicado.copy()
    a["CO_CURSO"] = a["CO_CURSO"].astype(str)
    b["CO_CURSO"] = b["CO_CURSO"].astype(str)
    a = a.sort_values("CO_CURSO").reset_index(drop=True)
    b = b.sort_values("CO_CURSO").reset_index(drop=True)
    return a, b


def _max_dif(a: pd.DataFrame, b: pd.DataFrame, colunas) -> float:
    return float(np.nanmax(np.abs(a[colunas].to_numpy(float) - b[colunas].to_numpy(float))))


def conferir_regressao(rel: c.Relatorio, mr):
    rel.info("## Regressão")
    recalc = c.base_regressao(mr)
    publicado = pd.read_csv(c.MDL_REGRESSAO / "dados_regressao_refinados.csv")
    a, b = _alinhar(recalc, publicado)

    rel.checar("Regressão: nº de cursos", len(a) == 161 and len(b) == 161, f"recalculado {len(a)}, publicado {len(b)}")
    rel.checar("Regressão: mesmos cursos", a["CO_CURSO"].tolist() == b["CO_CURSO"].tolist())
    rel.checar("Regressão: mesmas colunas", list(a.columns) == list(b.columns))
    num = [col for col in b.columns if col != "CO_CURSO"]
    dif = _max_dif(a, b, num)
    rel.checar("Regressão: base preparada igual à publicada", dif < TOL, f"maior diferença {dif:.2e}")
    rel.checar("Regressão: nº de alunos", int(a["QT_ALUNOS"].sum()) == 4464, f"{int(a['QT_ALUNOS'].sum())}")

    # Métricas de teste: reajuste em memória com a mesma separação da produção.
    # Usa a base RECALCULADA (o caminho real da produção), não o CSV: o CSV
    # arredonda os números (~1e-15) e o Random Forest muda quando um valor cai
    # exatamente num ponto de corte (com o CSV o R² sai 0,5001, não 0,4983).
    x = recalc.drop(columns=["CO_CURSO", "NT_GER", "QT_ALUNOS"])
    y = recalc["NT_GER"]
    pesos = recalc["QT_ALUNOS"]
    X_tr, X_te, y_tr, y_te, p_tr, _ = train_test_split(x, y, pesos, test_size=0.2, random_state=42)
    rf = mr._criar_random_forest()
    rf.fit(X_tr, y_tr, sample_weight=p_tr)
    prev = rf.predict(X_te)
    r2, mae, rmse = r2_score(y_te, prev), mean_absolute_error(y_te, prev), np.sqrt(mean_squared_error(y_te, prev))
    met = pd.read_csv(c.MDL_REGRESSAO / "metricas_regressao.csv").iloc[0]
    rel.checar("Regressão: R² de teste reproduzido", abs(r2 - met["R2"]) < TOL,
               f"recalculado {r2:.4f}, publicado {met['R2']:.4f} (n teste = {len(X_te)})")
    rel.checar("Regressão: MAE e RMSE reproduzidos",
               abs(mae - met["MAE"]) < TOL and abs(rmse - met["RMSE"]) < TOL,
               f"MAE {mae:.3f} / {met['MAE']:.3f}; RMSE {rmse:.3f} / {met['RMSE']:.3f}")

    # Modelo salvo: previsões e SHAP
    modelo = joblib.load(c.MDL_REGRESSAO / "rf_regressor.joblib")
    pos = pd.read_csv(c.MDL_REGRESSAO / "dados_regressao_pos_treino.csv")
    xp = pos[x.columns]
    dif_prev = float(np.max(np.abs(modelo.predict(xp) - pos["NT_GER_PREVISTA"])))
    rel.checar("Regressão: modelo salvo reproduz as previsões publicadas", dif_prev < TOL, f"maior diferença {dif_prev:.2e}")

    final = mr._criar_random_forest().fit(x, y, sample_weight=pesos)
    dif_final = float(np.max(np.abs(final.predict(x) - modelo.predict(x))))
    rel.checar("Regressão: reajuste com 100% da base reproduz o modelo salvo", dif_final < TOL,
               f"maior diferença {dif_final:.2e}")

    valores = shap.TreeExplainer(modelo).shap_values(xp)
    imp = pd.Series(np.abs(valores).mean(axis=0), index=xp.columns)
    shap_pub = pd.read_csv(c.MDL_REGRESSAO / "dados_shap_importancia.csv").set_index("feature")["importancia_media"]
    dif_shap = float((imp.reindex(shap_pub.index) - shap_pub).abs().max())
    rel.checar("Regressão: importância SHAP reproduzida", dif_shap < TOL,
               f"maior diferença {dif_shap:.2e}; maior = {shap_pub.idxmax()} ({shap_pub.max():.3f})")
    return publicado


def conferir_clusters(rel: c.Relatorio, mc):
    rel.info("## Agrupamento")
    recalc = c.base_clusters(mc)
    publicado = pd.read_csv(c.MDL_CLUSTERS / "dados_clusters.csv")
    a, b = _alinhar(recalc, publicado)

    rel.checar("Clusters: nº de cursos", len(a) == 161 and len(b) == 161, f"recalculado {len(a)}, publicado {len(b)}")
    rel.checar("Clusters: mesmas colunas", list(a.columns) == list(b.columns))
    num = [col for col in b.columns if col != "CO_CURSO"]
    dif = _max_dif(a, b, num) if list(a.columns) == list(b.columns) else float("inf")
    rel.checar("Clusters: base preparada igual à publicada", dif < TOL, f"maior diferença {dif:.2e}")
    rel.checar("Clusters: nº de alunos", int(a["QT_ALUNOS"].sum()) == 4467, f"{int(a['QT_ALUNOS'].sum())}")

    treinado = pd.read_csv(c.MDL_CLUSTERS / "dados_clusters_treinado.csv")
    scaler = joblib.load(c.MDL_CLUSTERS / "scaler_clusters.joblib")
    kmeans = joblib.load(c.MDL_CLUSTERS / "kmeans_clusters.joblib")
    xm = publicado.drop(columns=["CO_CURSO", "QT_ALUNOS", "NT_GER"])
    ids = kmeans.predict(scaler.transform(xm))
    t = treinado.set_index(treinado["CO_CURSO"].astype(str)).loc[publicado["CO_CURSO"].astype(str)]
    rel.checar("Clusters: modelo salvo reproduz os grupos publicados", (ids == t["Cluster_ID"].to_numpy()).all())

    # Reajuste em memória, mesma configuração da produção
    km = KMeans(n_clusters=3, random_state=42, n_init=10).fit(StandardScaler().fit_transform(xm))
    ari = adjusted_rand_score(t["Cluster_ID"], km.labels_)
    rel.checar("Clusters: reajuste em memória dá a mesma partição", ari > 1 - TOL, f"ARI = {ari:.4f}")

    resumo = t.groupby("Cluster_Nome").agg(cursos=("NT_GER", "size"), alunos=("QT_ALUNOS", "sum"),
                                           NT_GER_media=("NT_GER", "mean"))
    rel.info("Grupos publicados (média simples da NT_GER dos cursos):\n\n" + c.tabela_md(resumo.round(2)))
    return treinado


def conferir_associacao(rel: c.Relatorio, ma):
    rel.info("## Associação")
    arq3, arq4 = c.ler_refinado(3), c.ler_refinado(4)
    banda = ma.montar_banda_desempenho(arq3)
    nomes = list(ma.ITENS_ASSOCIACAO.values())
    base = arq4[["CO_CURSO"]].copy()
    for col, nome in ma.ITENS_ASSOCIACAO.items():
        base[nome] = ma._filtrar_likert(arq4, col)
    base = base.dropna(subset=nomes)
    base["desempenho"] = base["CO_CURSO"].astype(str).map(banda)
    base = base.dropna(subset=["desempenho"])
    rel.checar("Associação: nº de cursos com faixa de desempenho", len(banda) == 169, f"{len(banda)}")
    rel.checar("Associação: nº de alunos na base", len(base) == 4657, f"{len(base)} (em {base['CO_CURSO'].nunique()} cursos)")

    regras = ma.preparar_dados_associacao(arq4, arq3, 0.03, 0.5)
    tam = regras["antecedents"].apply(len) + regras["consequents"].apply(len)
    simples = regras[tam <= ma.MAX_ITENS_POR_REGRA]
    top = simples.sort_values(by=["lift", "confidence"], ascending=[False, False]).head(ma.LIMITE_REGRAS_PUBLICADAS)
    pub = pd.read_csv(c.MDL_ASSOCIACAO / "dados_associacao_resultado.csv")
    recalc = pd.DataFrame({
        "antecedents": top["antecedents"].apply(lambda s: ", ".join(sorted(s))).to_numpy(),
        "consequents": top["consequents"].apply(lambda s: ", ".join(sorted(s))).to_numpy(),
        "lift": top["lift"].round(3).to_numpy(),
    })
    iguais = (len(recalc) == len(pub)
              and (recalc["antecedents"] == pub["antecedents"]).all()
              and (recalc["consequents"] == pub["consequents"]).all()
              and np.allclose(recalc["lift"], pub["lift"], atol=1e-3))
    rel.checar("Associação: regras publicadas reproduzidas", iguais,
               f"{len(regras)} regras → {len(simples)} simples → {len(recalc)} publicadas")
    com_desempenho = pub["consequents"].str.contains("desempenho").sum()
    rel.info(f"Regras publicadas com desempenho na conclusão: {com_desempenho}; "
             f"com desempenho na condição: {pub['antecedents'].str.contains('desempenho').sum()}.")


def conferir_arq1(rel: c.Relatorio, cursos_regressao: pd.DataFrame):
    rel.info("## Microdados nacionais (arq1)")
    arq1 = c.ler_arq1()
    cursos = set(cursos_regressao["CO_CURSO"].astype(str))
    rec = arq1[arq1["CO_CURSO"].isin(cursos)]
    ok_recorte = (rec["CO_GRUPO"].isin(c.GRUPOS_RECORTE) & rec["CO_REGIAO_CURSO"].isin(c.REGIOES_RECORTE)).all()
    rel.checar("arq1: os 161 cursos estão no arq1", rec["CO_CURSO"].nunique() == 161, f"{rec['CO_CURSO'].nunique()}")
    rel.checar("arq1: todos dentro do recorte (grupo 4004/4006, Norte/Nordeste)", bool(ok_recorte))
    rel.info("Composição dos 161 cursos (CO_CATEGAD × CO_GRUPO):\n\n"
             + c.tabela_md(pd.crosstab(rec["CO_CATEGAD"], rec["CO_GRUPO"], margins=True)))
    nac = arq1[arq1["CO_GRUPO"].isin(c.GRUPOS_RECORTE)]
    rel.info("Cursos no Brasil inteiro nos dois grupos (base da média nacional do critério C1): "
             + ", ".join(f"{g}: {n}" for g, n in nac["CO_GRUPO"].value_counts().sort_index().items()))


def main() -> int:
    rel = c.Relatorio("A0 — Conferência da base")
    mr, mc, ma = c.importar_backend()
    pub_reg = conferir_regressao(rel, mr)
    conferir_clusters(rel, mc)
    conferir_associacao(rel, ma)
    conferir_arq1(rel, pub_reg)
    caminho = rel.gravar("a0_conferencia_base.md")
    print(f"\nResumo gravado em {caminho}")
    if rel.falhas:
        print(f"ATENÇÃO: {rel.falhas} conferência(s) falharam. Não rodar os outros scripts antes de investigar.")
    return 1 if rel.falhas else 0


if __name__ == "__main__":
    sys.exit(main())
