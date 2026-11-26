"""
A7 — Associação como contraponto (seção 4.4; critério C9; decisão L6).

1. Conferência: o pipeline de produção (Apriori, suporte 0,03, confiança 0,5, ≤ 3 itens, 50 melhores por
   lift) reproduz as 50 regras publicadas.
2. Lift de cada item (níveis 5 e 6) em cada faixa de desempenho do curso.
3. As 4 regras publicadas com "desempenho_baixo" na condição: confiança e lift da mesma regra sem a
   condição e dentro de cada faixa (a faixa acrescenta algo?).
4. Proporção de alunos que deram a mesma resposta aos 6 itens.
5. Critério C9: faixas (tercis) calculadas DENTRO de cada área com NT_GER_c; "o resultado mudou" se surgir
   regra com desempenho na conclusão ou se alguma das 4 regras sumir ou trocar de faixa.
6. Nível do curso: correlação de Spearman entre a proporção de "concordo" (5 ou 6) em cada item e NT_GER_c.

Só leitura. Saídas: a7_associacao_contraponto.md
"""
import sys

import numpy as np
import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules

import _alvo as al
import _comum as c

ROTULO = {  # conferidos no dicionário do INEP (escala 1 = discordo totalmente … 6 = concordo totalmente)
    "professores_dominio": "QE_I57: professores demonstraram domínio dos conteúdos",
    "infra_salas": "QE_I61: infraestrutura das salas de aula adequada",
    "formacao_critica": "QE_I34: curso desenvolveu o pensamento crítico",
    "oportunidades_ic": "QE_I44: oportunidades de iniciação científica",
    "metodologia_inovadora": "QE_I30: experiências de aprendizagem inovadoras",
    "profs_disponibilidade": "QE_I56: professores disponíveis fora do horário das aulas",
}
FAIXAS = ["desempenho_baixo", "desempenho_medio", "desempenho_alto"]


def _base_alunos(ma, arq4, banda):
    nomes = list(ma.ITENS_ASSOCIACAO.values())
    base = arq4[["CO_CURSO"]].copy()
    base["CO_CURSO"] = base["CO_CURSO"].astype(str)
    for col, nome in ma.ITENS_ASSOCIACAO.items():
        base[nome] = ma._filtrar_likert(arq4, col)
    base = base.dropna(subset=nomes).copy()
    base[nomes] = base[nomes].astype(int)
    base["desempenho"] = base["CO_CURSO"].map(banda)
    return base.dropna(subset=["desempenho"]).reset_index(drop=True)


def _regras(ma, base):
    """Mesmo pipeline de produção (preparar_dados_associacao + filtro de publicação)."""
    nomes = list(ma.ITENS_ASSOCIACAO.values())
    binario = pd.get_dummies(base, columns=nomes + ["desempenho"], dtype=bool).drop(columns=["CO_CURSO"])
    freq = apriori(binario, min_support=0.03, use_colnames=True)
    todas = association_rules(freq, metric="confidence", min_threshold=0.5).sort_values("lift", ascending=False)
    tam = todas["antecedents"].apply(len) + todas["consequents"].apply(len)
    simples = todas[tam <= ma.MAX_ITENS_POR_REGRA]
    top = simples.sort_values(["lift", "confidence"], ascending=[False, False]).head(ma.LIMITE_REGRAS_PUBLICADAS)
    return todas, simples, top.reset_index(drop=True)


def _txt(fs):
    return ", ".join(sorted(fs))


def _com_desempenho(regras, lado):
    return regras[regras[lado].apply(lambda s: any(i.startswith("desempenho_") for i in s))]


def main() -> int:
    _, _, ma = c.importar_backend()
    rel = c.Relatorio("A7 — Associação como contraponto")
    arq3, arq4 = c.ler_refinado(3), c.ler_refinado(4)

    # ------------------------------------------------------------ 1. reprodução
    banda = ma.montar_banda_desempenho(arq3)
    base = _base_alunos(ma, arq4, banda)
    todas, simples, top = _regras(ma, base)
    pub = pd.read_csv(c.MDL_ASSOCIACAO / "dados_associacao_resultado.csv")
    meu = set(zip(top["antecedents"].apply(_txt), top["consequents"].apply(_txt)))
    deles = set(zip(pub["antecedents"], pub["consequents"]))
    rel.checar("Pipeline reproduz as 50 regras publicadas", meu == deles and len(base) == 4657,
               f"{len(base)} alunos, {base['CO_CURSO'].nunique()} cursos; {len(todas)} → {len(simples)} → {len(top)} regras")
    quatro = _com_desempenho(top, "antecedents")
    rel.checar("4 regras com desempenho na condição e 0 na conclusão",
               len(quatro) == 4 and len(_com_desempenho(top, "consequents")) == 0)
    conc = _com_desempenho(simples, "consequents")
    tc = pd.DataFrame({"condição": conc["antecedents"].apply(_txt), "conclusão": conc["consequents"].apply(_txt),
                       "suporte": conc["support"].round(3), "confiança": conc["confidence"].round(3),
                       "lift": conc["lift"].round(3)}).set_index("condição")
    p_alto = (base["desempenho"] == "desempenho_alto").mean()
    rel.info(f"Em **todas** as {len(todas)} regras: {len(_com_desempenho(todas, 'consequents'))} com desempenho na "
             f"conclusão; {len(_com_desempenho(todas, 'antecedents'))} na condição.\n\n"
             f"## Regras com desempenho na CONCLUSÃO que o filtro de publicação corta\n\n"
             f"Entre as {len(simples)} regras simples (≤ 3 itens), {len(conc)} têm desempenho na conclusão. Nenhuma "
             f"entra nas 50 publicadas porque o corte é por lift (menor lift publicado = {top['lift'].min():.3f}). "
             f"Proporção de alunos na faixa alta = {p_alto:.1%}.\n\n" + c.tabela_md(tc))

    # ------------------------------------------------------------ 2. lift por item e faixa
    nomes = list(ma.ITENS_ASSOCIACAO.values())
    linhas = []
    for n in nomes:
        for nivel in (5, 6):
            p = (base[n] == nivel).mean()
            linha = {"item": ROTULO[n], "nível": nivel, "proporção geral": round(p, 3)}
            for f in FAIXAS:
                linha[f"lift em {f.split('_')[1]}"] = round((base.loc[base["desempenho"] == f, n] == nivel).mean() / p, 3)
            linhas.append(linha)
    t = pd.DataFrame(linhas).set_index("item")
    rel.info("## Lift de cada item em cada faixa de desempenho do curso\n\n"
             "Lift = proporção do nível dentro da faixa ÷ proporção geral (1 = sem associação).\n\n" + c.tabela_md(t))

    # ------------------------------------------------------------ 3. as 4 regras com e sem a faixa
    linhas = []
    for _, r in quatro.iterrows():
        x = [i for i in r["antecedents"] if not i.startswith("desempenho_")]
        y = list(r["consequents"])
        def conf(mask):
            sub = base[mask]
            ant = np.ones(len(sub), bool)
            for i in x:
                nome, nivel = i.rsplit("_", 1)
                ant &= (sub[nome] == int(nivel)).values
            cons = np.ones(len(sub), bool)
            for i in y:
                nome, nivel = i.rsplit("_", 1)
                cons &= (sub[nome] == int(nivel)).values
            return cons[ant].mean(), cons.mean()
        cg, pg = conf(np.ones(len(base), bool))
        linha = {"regra": f"{_txt(x)} → {_txt(y)}", "lift publicado": round(r["lift"], 3),
                 "confiança sem a faixa": round(cg, 3), "lift sem a faixa": round(cg / pg, 3)}
        for f in FAIXAS:
            cf, _ = conf((base["desempenho"] == f).values)
            linha[f"confiança em {f.split('_')[1]}"] = round(cf, 3)
        linhas.append(linha)
    t = pd.DataFrame(linhas).set_index("regra")
    rel.info("## As 4 regras com \"desempenho_baixo\" na condição: a faixa acrescenta algo?\n\n"
             "Confiança = P(conclusão | condição). Se a confiança é parecida nas três faixas, a faixa acrescenta pouco: "
             "a regra é sobre a relação entre os itens. A faixa baixa só empurra a confiança um pouco acima do corte "
             "de 0,5, e por isso a regra aparece com ela.\n\n"
             + c.tabela_md(t) + "\n\nAlunos por faixa: "
             + "; ".join(f"{f}: {int((base['desempenho'] == f).sum())}" for f in FAIXAS))

    # ------------------------------------------------------------ 4. mesma resposta nos 6 itens
    iguais = base[nomes].nunique(axis=1) == 1
    valor = base.loc[iguais, nomes[0]].value_counts(normalize=True).sort_index().round(3)
    por_faixa = iguais.groupby(base["desempenho"]).mean().reindex(FAIXAS).round(3)
    rel.info("## Alunos com a mesma resposta nos 6 itens\n\n"
             f"- {iguais.mean():.1%} dos {len(base)} alunos ({int(iguais.sum())})\n"
             "- Resposta repetida (proporção entre eles): "
             + ", ".join(f"{k} = {v:.1%}" for k, v in valor.items()) + "\n- Por faixa: "
             + ", ".join(f"{k} {v:.1%}" for k, v in por_faixa.items()))

    # ------------------------------------------------------------ 5. critério C9: tercis por área
    nt = arq3[["CO_CURSO", "NT_GER"]].copy()
    nt = nt[nt["NT_GER"].notna() & (nt["NT_GER"] > 0)]
    media = nt.groupby("CO_CURSO")["NT_GER"].mean().to_frame()
    media.index = media.index.astype(str)
    grupos = c.ler_arq1(("CO_CURSO", "CO_GRUPO")).set_index("CO_CURSO")["CO_GRUPO"]
    media["CO_GRUPO"] = grupos.reindex(media.index).values
    p = al.parametros_area()
    media["NT_GER_c"] = media["NT_GER"] - p.loc[media["CO_GRUPO"], "media_NT_GER"].values
    banda_area = media.groupby("CO_GRUPO")["NT_GER_c"].transform(
        lambda s: pd.qcut(s, 3, labels=FAIXAS).astype(str))
    rel.checar("Faixas por área para os 169 cursos", media["CO_GRUPO"].notna().all() and len(media) == 169)
    troca = pd.crosstab(banda.reindex(media.index).astype(str), banda_area, margins=True, margins_name="Total")
    troca.index.name = "faixa atual ↓ / por área →"
    base2 = _base_alunos(ma, arq4, banda_area)
    todas2, simples2, top2 = _regras(ma, base2)
    conc2 = _com_desempenho(top2, "consequents")
    conc2_todas = _com_desempenho(todas2, "consequents")
    quatro2 = _com_desempenho(top2, "antecedents")
    antes = set(zip(quatro["antecedents"].apply(_txt), quatro["consequents"].apply(_txt)))
    depois = set(zip(quatro2["antecedents"].apply(_txt), quatro2["consequents"].apply(_txt)))
    mudou = len(conc2) > 0 or not antes <= depois
    lista2 = "\n".join(f"- {a} → {b}" for a, b in sorted(depois)) or "- (nenhuma)"
    rel.info("## Critério C9: faixas de desempenho calculadas dentro de cada área (NT_GER_c)\n\n"
             "Cursos por faixa, atual × por área:\n\n" + c.tabela_md(troca)
             + f"\n\nRegras: {len(todas2)} → {len(simples2)} → {len(top2)}. Com desempenho na conclusão: "
               f"{len(conc2)} nas 50 publicáveis ({len(conc2_todas)} em todas). Regras publicáveis com desempenho "
               f"na condição:\n\n{lista2}\n\n"
             + ("**O resultado mudou** → a produção muda junto com a B3." if mudou else
                "**O resultado não mudou** → a produção fica como está (L6)."))
    rel.checar("Critério C9 aplicado", True, "mudou" if mudou else "não mudou")

    # ------------------------------------------------------------ 6. nível do curso
    concordo = base.assign(**{n: base[n] >= 5 for n in nomes}).groupby("CO_CURSO")[nomes].mean()
    n_resp = base.groupby("CO_CURSO").size()
    cursos = concordo[n_resp.reindex(concordo.index) >= 5].join(media["NT_GER_c"])
    sp = pd.DataFrame({"item": [ROTULO[n] for n in nomes],
                       "Spearman com NT_GER_c": [round(cursos[n].corr(cursos["NT_GER_c"], method="spearman"), 3)
                                                 for n in nomes]}).set_index("item")
    rel.info(f"## Nível do curso ({len(cursos)} cursos com ≥ 5 respondentes)\n\n"
             "Correlação de Spearman entre a proporção de alunos que concordam (5 ou 6) e a nota centrada do curso.\n\n"
             + c.tabela_md(sp))

    caminho = rel.gravar("a7_associacao_contraponto.md")
    print(f"\nResumo gravado em {caminho}")
    return 1 if rel.falhas else 0


if __name__ == "__main__":
    sys.exit(main())
