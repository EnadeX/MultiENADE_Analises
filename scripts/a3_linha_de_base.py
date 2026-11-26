"""
A3 — Linha de base ("grupo de controle"): o que a análise tradicional já mostra,
no MESMO padrão do resto do artigo (decisão L3): mesmo alvo padronizado por área
(C1), mesma validação cruzada repetida (C2), mesmas métricas.

1. Conferências: o alvo nacional bate com a base de produção; o PCA econômico
   refeito a partir das 3 variáveis brutas reproduz PCA_ECON_1/2.
2. Parâmetros nacionais por área (média e desvio das médias dos cursos).
3. Análise tradicional: NT_GER_c por tipo de instituição, área, turno e região.
4. Efeito público × privado por área, na formação geral e no componente
   específico (critério C10, tabela G2), na amostra e no Brasil.
5. Escada, degraus 0 a 3, na validação 10 × 5, nos 4 alvos (principal, R1, R2, R3);
   vereditos do critério C3 e cenário do C4; teto de ruído (C2).
6. Ponte com o número publicado: o teste único de 33 cursos (semente 42, nota bruta).

Só leitura. Saídas: a3_linha_de_base.md, a3_escada_dobras.csv, a3_parametros_area.csv
"""
import sys

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

import _alvo as al
import _comum as c
import _escada as es

AREA = {"4004": "CC", "4006": "SI"}


def _por(df, col, alvo="NT_GER_c"):
    t = df.groupby(col)[alvo].agg(cursos="size", media="mean", desvio="std").round(2)
    t.index.name = col
    return t


def _efeito_area(df, rotulo):
    """Diferença pública − privada por área, nas três notas (médias simples dos cursos)."""
    linhas = []
    for g, d in df.groupby("CO_GRUPO"):
        for n in al.NOTAS:
            pub, pri = d.loc[d["publica"] == 1, n], d.loc[d["publica"] == 0, n]
            linhas.append({"área": AREA[g], "nota": n, "pública": round(pub.mean(), 2), "privada": round(pri.mean(), 2),
                           "diferença": round(pub.mean() - pri.mean(), 2), "n púb/priv": f"{len(pub)}/{len(pri)}"})
    t = pd.DataFrame(linhas).set_index("área")
    return f"{rotulo}:\n\n" + c.tabela_md(t)


def _cenario(v):
    """Critério C4 a partir dos vereditos 1v0, 2v1 e 3v2."""
    g10, g21, g32 = (v[k] == "ganho conta" for k in ("1 vs 0", "2 vs 1", "3 vs 2"))
    if not g10:
        return ("**não previsto no C4**: pelo critério C3, a categoria sozinha empata com a média "
                "(ganho médio de R² acima de 0,05, mas instável entre as dobras). Os degraus seguintes: "
                f"2 vs 1 = {v['2 vs 1']}; 3 vs 2 = {v['3 vs 2']}; 3 vs 1 = {v['3 vs 1']}")
    if g21 and g32:
        return "**plena**: a categoria explica X; somar o eixo econômico leva a Y; o modelo completo, a Z"
    if g21:
        return ("**sobrevive**: o segundo eixo existe, mas o modelo completo não acrescenta ao par "
                "categoria + economia (o artefato vale pela descrição, não pela predição)")
    return ("**o \"segundo eixo\" cai**: o modelo reencontra a categoria; a parte econômica não acrescenta "
            + ("(mas o modelo completo acrescenta à categoria)" if v["3 vs 1"] == "ganho conta" else ""))


def main() -> int:
    mr, _, _ = c.importar_backend()
    rel = c.Relatorio("A3 — Linha de base (análise tradicional na mesma validação da escada)")

    # ---------------------------------------------------------------- base e conferências
    base = es.base_escada(mr)
    base = al.adicionar_alvos(base)
    nac = al.cursos_nacionais().set_index("CO_CURSO")
    rel.checar("Base com 161 cursos e as 3 variáveis econômicas brutas",
               len(base) == 161 and base[es.COLUNAS_ECON].notna().all().all())
    dif_nota = (base["NT_GER"] - nac.loc[base["CO_CURSO"], "NT_GER"].values).abs().max()
    dif_n = (base["QT_ALUNOS"] - nac.loc[base["CO_CURSO"], "QT_ALUNOS"].values).abs().max()
    rel.checar("Microdados nacionais reproduzem NT_GER e QT_ALUNOS dos 161 cursos",
               dif_nota < 1e-9 and dif_n == 0, f"maior diferença: nota {dif_nota:.2e}, alunos {dif_n}")
    comp = PCA(n_components=2, random_state=42).fit_transform(
        StandardScaler().fit_transform(base[es.COLUNAS_ECON]))
    corr = [abs(np.corrcoef(comp[:, i], base[f"PCA_ECON_{i + 1}"])[0, 1]) for i in range(2)]
    rel.checar("PCA refeito das variáveis brutas reproduz PCA_ECON_1/2 de produção",
               min(corr) > 0.999999, f"|correlação| = {corr[0]:.6f}, {corr[1]:.6f}")
    rel.checar("Todos os cursos com área e tipo", base["CO_GRUPO"].notna().all() and base["tipo"].notna().all())

    # ---------------------------------------------------------------- parâmetros nacionais
    p = al.parametros_area()
    p.round(3).to_csv(c.SAIDA / "a3_parametros_area.csv")
    pt = p[["cursos", "alunos", "media_NT_GER", "desvio_NT_GER", "media_NT_GER_ponderada_alunos",
            "media_NT_FG", "desvio_NT_FG", "media_NT_CE", "desvio_NT_CE"]].round(2)
    pt.index = pt.index.map(lambda g: f"{g} ({AREA[g]})")
    rel.info("## Parâmetros nacionais por área (C1)\n\nBrasil inteiro, cursos com ≥ 5 alunos com NT_GER > 0. "
             "Média e desvio são das **médias dos cursos** (como no Conceito Enade). A média ponderada por alunos "
             "aparece só para comparação.\n\n" + c.tabela_md(pt))

    # ---------------------------------------------------------------- análise tradicional
    base["turno"] = np.where(base["CO_TURNO_GRADUACAO_4"] > 0.5, "noturno (maioria)", "não noturno")
    base["area_tipo"] = base["area"].str.split(" ").str[0] + " — " + base["tipo"]
    txt = ["## Análise tradicional (alvo principal NT_GER_c, em pontos acima/abaixo da média nacional da área)"]
    for col, tit in [("tipo", "tipo de instituição"), ("area", "área"), ("area_tipo", "área × tipo"),
                     ("turno", "turno"), ("regiao", "região")]:
        txt.append(f"Por {tit}:\n\n" + c.tabela_md(_por(base, col)))
    eta = {a: r2_score(base[a], base.groupby("publica")[a].transform("mean")) for a in al.ALVOS}
    txt.append("Parte da variação explicada só por \"pública\" na amostra inteira (η², dentro da amostra; "
               "o número comparável com o modelo é o da validação cruzada, abaixo):\n\n"
               + "\n".join(f"- {a} ({al.ALVOS[a]}): {v:.3f}" for a, v in eta.items()))
    rel.info("\n\n".join(txt))

    # ---------------------------------------------------------------- C10 / G2
    brasil = nac.reset_index()
    brasil["publica"] = brasil["CO_CATEGAD"].isin(c.CATEGORIAS_PUBLICAS).astype(int)
    rel.info("## Efeito público × privado por área, na formação geral e no componente específico (C10, G2)\n\n"
             "Média simples das médias dos cursos, em pontos.\n\n"
             + _efeito_area(base, "Amostra (161 cursos, Norte + Nordeste)") + "\n\n"
             + _efeito_area(brasil, f"Brasil ({len(brasil)} cursos de CC e SI com ≥ 5 alunos)"))

    # ---------------------------------------------------------------- escada 0–3
    todos = es.degraus(mr)
    lista = [todos[k] for k in ("0", "1", "2", "3")]
    alvos = list(al.ALVOS)
    res = es.validar(base, lista, alvos)
    res.to_csv(c.SAIDA / "a3_escada_dobras.csv", index=False)
    rs = es.resumo(res).reset_index()
    rs["degrau"] = rs["degrau"].map(lambda k: f"{k}: {todos[k].descricao}")
    rs = rs.set_index("alvo")
    rel.info("## Escada, degraus 0 a 3 (validação cruzada 10 × 5, mesmas dobras)\n\n"
             "R² e MAE fora da dobra; PCA econômico ajustado dentro de cada dobra; treino ponderado por alunos. "
             "MAE na unidade do alvo (pontos para NT_GER_c e NT_GER; desvios para os z).\n\n" + c.tabela_md(rs))

    comps, vered = [], {}
    for alvo in alvos:
        for de, para in [("0", "1"), ("1", "2"), ("2", "3"), ("1", "3")]:
            r = es.comparar(res, alvo, de, para)
            comps.append(r)
            if alvo == "NT_GER_c":
                vered[f"{para} vs {de}"] = r["veredito"]
    ct = pd.DataFrame(comps).set_index("alvo")
    rel.info("## Vereditos (critério C3: ΔR² médio ≥ 0,05 e positivo em ≥ 40 de 50 dobras)\n\n" + c.tabela_md(ct))
    rel.info(f"## Cenário do critério C4 (alvo principal)\n\n{_cenario(vered)}\n\n"
             "Os degraus 3L, 4 e 5 (efeito do modelo, de CO_CATEGAD e das substitutas) ficam para o A8.")
    v10 = ct[ct["comparação"] == "1 vs 0"]["veredito"]
    estavel = v10.loc[["NT_GER_c", "NT_GER_z", "NT_FGCE_z"]].nunique() == 1
    rel.info("Critério C10 (o veredito do degrau 1 muda entre o alvo principal e R1/R2?): "
             + ("**não muda**." if estavel else "**muda → vira limitação declarada.**"))

    # ---------------------------------------------------------------- sensibilidade aos pesos (não muda o critério)
    def _sem_peso(cols):
        def f(tr, te, y, w):
            if not cols:
                return np.full(len(te), tr[y].mean())
            return LinearRegression().fit(tr[cols], tr[y]).predict(te[cols])
        return f
    sens = es.validar(base, [es.Degrau("0u", "média sem pesos", _sem_peso([])),
                             es.Degrau("1u", "só \"pública\" sem pesos", _sem_peso(["publica"]))], ["NT_GER_c"])
    sp = pd.DataFrame([es.comparar(sens, "NT_GER_c", "0u", "1u")]).set_index("alvo")
    rel.info("## Sensibilidade: degraus 0 e 1 treinados SEM pesos (só leitura; o critério C2 continua com pesos)\n\n"
             + c.tabela_md(es.resumo(sens).reset_index().set_index("alvo")) + "\n\n" + c.tabela_md(sp))

    # ---------------------------------------------------------------- teto de ruído
    ruido = base["VAR_NT_GER"] / base["QT_ALUNOS"]
    desvio = al.parametros_area().loc[base["CO_GRUPO"], "desvio_NT_GER"].values
    teto = {"NT_GER_c": es.teto_ruido(base["NT_GER_c"], ruido),
            "NT_GER_z": es.teto_ruido(base["NT_GER_z"], ruido / desvio ** 2),
            "NT_GER": es.teto_ruido(base["NT_GER"], ruido)}
    rel.info("## Teto de ruído (C2)\n\nParte da variância das médias dos cursos que é só ruído de amostragem "
             "(variância dentro do curso / n de alunos). R² máximo alcançável:\n\n"
             + "\n".join(f"- {a}: {v:.3f}" for a, v in teto.items())
             + "\n- NT_FGCE_z: não calculado (exigiria a covariância entre FG e CE dentro do curso); "
               "deve ficar próximo do NT_GER_z.")

    # ---------------------------------------------------------------- ponte com o publicado
    x = base[list(mr.COLUNAS_FEATURES)]
    xtr, xte, ytr, yte, wtr, _, ptr, pte = train_test_split(
        x, base["NT_GER"], base["QT_ALUNOS"], base["publica"], test_size=0.2, random_state=42)
    rf = mr._criar_random_forest().fit(xtr, ytr, sample_weight=wtr)
    prev = {"média geral do treino": np.full(len(yte), np.average(ytr, weights=wtr)),
            "média do tipo de instituição (treino)": pte.map(
                {k: np.average(ytr[ptr == k], weights=wtr[ptr == k]) for k in (0, 1)}).values,
            "Random Forest de produção (14 variáveis)": rf.predict(xte)}
    pon = pd.DataFrame([{"previsão": k, "R²": round(r2_score(yte, v), 3), "MAE (pontos)": round(mean_absolute_error(yte, v), 2)}
                        for k, v in prev.items()]).set_index("previsão")
    rel.checar("Ponte: o RF reproduz o R² publicado no teste de 33 cursos",
               len(yte) == 33 and abs(r2_score(yte, prev["Random Forest de produção (14 variáveis)"]) - 0.4983) < 5e-4)
    rel.info("## Ponte com o número publicado (um único teste de 33 cursos, semente 42, nota bruta)\n\n"
             "Só para ligar ao 0,498 do artigo atual; o número principal passa a ser o da validação repetida.\n\n"
             + c.tabela_md(pon))

    caminho = rel.gravar("a3_linha_de_base.md")
    print(f"\nResumo gravado em {caminho}")
    return 1 if rel.falhas else 0


if __name__ == "__main__":
    sys.exit(main())
