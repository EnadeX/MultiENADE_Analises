"""
A8 — Escada completa e validação repetida (critérios C2, C3 e C4; decisões L3 e D2).

1. Escada inteira (0, 1, 2, 3, 3L, 4, 5) na validação 10 × 5, mesmas dobras, nos 4 alvos.
2. Vereditos do C3 e leituras do C4 para as comparações novas:
   3L vs 3 (o Random Forest é necessário?), 4 vs 3 (CO_CATEGAD acrescenta?), 3 vs 5 (quanto o modelo
   depende das substitutas).
3. D2: distribuição do R² em 100 divisões 80/20 (sementes 0 a 99), Random Forest de produção, nota bruta e
   alvo principal, com PCA global (como em produção) e PCA dentro do treino (B1). Onde cai o 0,498?

Só leitura. Saídas: a8_escada_completa.md, a8_escada_dobras.csv, a8_divisoes_80_20.csv
"""
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import r2_score
from sklearn.model_selection import train_test_split

import _alvo as al
import _comum as c
import _escada as es

ORDEM = ["0", "1", "2", "3", "3L", "4", "5"]


def _leitura(v, de, para):
    if (de, para) == ("3", "3L"):
        return {"empate": "empate pelo C3 (C4: \"o Random Forest não é necessário\"), mas a média favorece o Random "
                          "Forest e o linear oscila muito mais entre as dobras: ver ΔR² e desvios na tabela",
                "ganho conta": "o modelo linear supera o Random Forest",
                "perda conta": "o Random Forest acrescenta sobre o linear (a não linearidade importa)"}[v]
    if (de, para) == ("3", "4"):
        return {"empate": "confirma o alerta 1: as variáveis substitutas já carregam a categoria",
                "ganho conta": "CO_CATEGAD acrescenta informação que as 14 variáveis não têm",
                "perda conta": "somar CO_CATEGAD piora o modelo"}[v]
    if (de, para) == ("5", "3"):
        return {"empate": "o modelo não depende das substitutas (as outras variáveis compensam)",
                "ganho conta": "o modelo depende das substitutas: tirá-las custa R²",
                "perda conta": "o modelo fica melhor sem as substitutas"}[v]
    return ""


def main() -> int:
    mr, _, _ = c.importar_backend()
    rel = c.Relatorio("A8 — Escada completa e validação repetida")
    base = al.adicionar_alvos(es.base_escada(mr))
    rel.checar("Base com 161 cursos", len(base) == 161)
    todos = es.degraus(mr)

    # ------------------------------------------------------------ 1. escada
    alvos = list(al.ALVOS)
    res = es.validar(base, [todos[k] for k in ORDEM], alvos)
    res.to_csv(c.SAIDA / "a8_escada_dobras.csv", index=False)
    a3 = pd.read_csv(c.SAIDA / "a3_escada_dobras.csv", dtype={"degrau": str})
    m = res.merge(a3, on=["semente", "dobra", "alvo", "degrau"], suffixes=("", "_a3"))
    rel.checar("Degraus 0–3 iguais aos do A3 (mesmas dobras)", np.allclose(m["r2"], m["r2_a3"]), f"{len(m)} linhas")

    rs = es.resumo(res).reset_index()
    rs["ordem"] = rs["degrau"].map(ORDEM.index)
    rs = rs.sort_values(["alvo", "ordem"]).drop(columns="ordem")
    rs["degrau"] = rs["degrau"].map(lambda k: f"{k}: {todos[k].descricao}")
    rel.info("## Escada completa (validação 10 × 5, mesmas dobras; PCA dentro da dobra; treino ponderado)\n\n"
             + c.tabela_md(rs.set_index("alvo")))

    # ------------------------------------------------------------ 2. vereditos
    pares = [("0", "1"), ("1", "2"), ("2", "3"), ("3", "3L"), ("3", "4"), ("5", "3")]
    comps = [es.comparar(res, a, de, para) for a in alvos for de, para in pares]
    ct = pd.DataFrame(comps).set_index("alvo")
    rel.info("## Vereditos (critério C3: ΔR² médio ≥ 0,05 e positivo em ≥ 40 de 50 dobras)\n\n"
             "\"para vs de\": ΔR² = para − de.\n\n" + c.tabela_md(ct))
    princ = {r["comparação"]: r["veredito"] for r in comps if r["alvo"] == "NT_GER_c"}
    leit = [f"- **{para} vs {de}** = {princ[f'{para} vs {de}']}: {_leitura(princ[f'{para} vs {de}'], de, para)}"
            for de, para in [("3", "3L"), ("3", "4"), ("5", "3")]]
    estavel = all(ct[ct["comparação"] == f"{para} vs {de}"]["veredito"].nunique() == 1 for de, para in pares)
    rel.info("## Leituras do critério C4 (alvo principal)\n\n" + "\n".join(leit)
             + f"\n\nOs vereditos são iguais nos 4 alvos? **{'sim' if estavel else 'não (ver tabela)'}**.")

    # ------------------------------------------------------------ 3. D2: 100 divisões 80/20
    f14 = list(mr.COLUNAS_FEATURES)
    rf = todos["3"]
    linhas = []
    for s in range(100):
        itr, ite = train_test_split(np.arange(len(base)), test_size=0.2, random_state=s)
        tr_g, te_g = base.iloc[itr], base.iloc[ite]          # PCA global (produção)
        tr_f, te_f = es._pca_na_dobra(tr_g, te_g)            # PCA só no treino (B1)
        for alvo in ("NT_GER", "NT_GER_c"):
            for pca, (tr, te) in (("global", (tr_g, te_g)), ("no treino", (tr_f, te_f))):
                prev = rf.ajustar_prever(tr, te, alvo, "QT_ALUNOS")
                linhas.append({"semente": s, "alvo": alvo, "PCA": pca, "r2": r2_score(te[alvo], prev)})
    d = pd.DataFrame(linhas)
    d.to_csv(c.SAIDA / "a8_divisoes_80_20.csv", index=False)
    pub = d[(d["semente"] == 42) & (d["alvo"] == "NT_GER") & (d["PCA"] == "global")]["r2"].iloc[0]
    rel.checar("Semente 42, nota bruta, PCA global reproduz o 0,498 publicado", abs(pub - 0.4983) < 5e-4, f"{pub:.4f}")
    q = d.groupby(["alvo", "PCA"])["r2"].describe(percentiles=[0.05, 0.25, 0.5, 0.75, 0.95])
    q = q[["mean", "std", "min", "5%", "25%", "50%", "75%", "95%", "max"]].round(3)
    q.index = [f"{a} — PCA {p}" for a, p in q.index]
    q.index.name = "alvo — PCA"
    pos = (d[(d["alvo"] == "NT_GER") & (d["PCA"] == "global")]["r2"] < pub).mean()
    dif_b1 = (d[d["PCA"] == "no treino"].set_index(["semente", "alvo"])["r2"]
              - d[d["PCA"] == "global"].set_index(["semente", "alvo"])["r2"]).groupby("alvo").mean()
    rel.info("## D2: R² do Random Forest em 100 divisões 80/20 diferentes\n\n" + c.tabela_md(q)
             + f"\n\n- O 0,498 publicado (semente 42) fica acima de **{pos:.0%}** das 100 divisões da mesma configuração.\n"
             + "- Efeito médio da B1 (PCA no treino − PCA global): "
             + "; ".join(f"{a}: {v:+.4f}" for a, v in dif_b1.items()))

    caminho = rel.gravar("a8_escada_completa.md")
    print(f"\nResumo gravado em {caminho}")
    return 1 if rel.falhas else 0


if __name__ == "__main__":
    sys.exit(main())
