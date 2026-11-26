"""
A5 — Caracterização da amostra (seção 3.2 do artigo; S27).

Funil de alunos e cursos, do Brasil inteiro até cada um dos três modelos, e a
composição dos 161 cursos modelados por área, categoria administrativa,
organização acadêmica, região, UF e modalidade. Também a nota média por
área × tipo de instituição na amostra (média simples das médias dos cursos).

Códigos conferidos no dicionário do INEP
(multi_enade/dados_brutos/documentacao/Dicionário_arquivos_variáveis_microdados_Enade_2021.xlsx).

Só leitura. Saídas em MultiENADE_Analises/saida/:
    a5_caracterizacao_amostra.md, a5_funil.csv, a5_cursos_modelados.csv
"""
import sys

import pandas as pd

import _comum as c

PRESENCA = {"555": "Presente com resultado válido", "222": "Ausente",
            "556": "Presente com resultado desconsiderado pela Aplicadora",
            "334": "Eliminado por participação indevida", "444": "Ausente devido a dupla graduação"}
CATEGORIA = {"1": "Pública Federal", "2": "Pública Estadual", "3": "Pública Municipal",
             "4": "Privada com fins lucrativos", "5": "Privada sem fins lucrativos", "7": "Especial"}
ORGANIZACAO = {"10019": "Centro Federal de Educação Tecnológica", "10020": "Centro Universitário",
               "10022": "Faculdade", "10026": "Instituto Federal de Educação, Ciência e Tecnologia",
               "10028": "Universidade"}
AREA = {"4004": "Ciência da Computação (bacharelado)", "4006": "Sistemas de Informação"}
REGIAO = {"1": "Norte", "2": "Nordeste"}
MODALIDADE = {"1": "Presencial", "0": "EaD"}
UF = {"11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO", "21": "MA", "22": "PI",
      "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL", "28": "SE", "29": "BA"}


def funil(mr, mc, ma) -> pd.DataFrame:
    arq1_alunos = pd.read_csv(c.MICRODADOS / "microdados2021_arq1.txt", sep=";", dtype=str, encoding="latin1",
                              usecols=["CO_CURSO", "CO_GRUPO", "CO_REGIAO_CURSO"]).dropna(how="all")
    brasil = arq1_alunos[arq1_alunos["CO_GRUPO"].isin(c.GRUPOS_RECORTE)]
    recorte = brasil[brasil["CO_REGIAO_CURSO"].isin(c.REGIOES_RECORTE)]

    arq3 = c.ler_refinado(3)
    presentes = arq3[arq3["TP_PRES"] == "555"]
    com_nota = arq3[arq3["NT_GER"].notna()]
    nota_pos = arq3[arq3["NT_GER"] > 0]

    reg = c.base_regressao(mr)
    clu = c.base_clusters(mc)

    arq4 = c.ler_refinado(4)
    banda = ma.montar_banda_desempenho(arq3)
    nomes = list(ma.ITENS_ASSOCIACAO.values())
    base = arq4[["CO_CURSO"]].copy()
    for col, nome in ma.ITENS_ASSOCIACAO.items():
        base[nome] = ma._filtrar_likert(arq4, col)
    base = base.dropna(subset=nomes)
    base = base[base["CO_CURSO"].map(banda).notna()]

    linhas = [
        ("Inscritos nos grupos 4004 e 4006, Brasil (arq1)", len(brasil), brasil["CO_CURSO"].nunique()),
        ("Inscritos no recorte Norte + Nordeste (arq1)", len(recorte), recorte["CO_CURSO"].nunique()),
        ("Presentes com resultado válido (TP_PRES = 555)", len(presentes), presentes["CO_CURSO"].nunique()),
        ("Com NT_GER preenchida", len(com_nota), com_nota["CO_CURSO"].nunique()),
        ("Com NT_GER > 0", len(nota_pos), nota_pos["CO_CURSO"].nunique()),
        ("Regressão: cursos com ≥ 5 alunos (NT_GER > 0)", int(reg["QT_ALUNOS"].sum()), len(reg)),
        ("Agrupamento: cursos com ≥ 5 alunos (NT_GER preenchida, inclui zeros)", int(clu["QT_ALUNOS"].sum()), len(clu)),
        ("Associação: alunos com os 6 itens válidos, em cursos com faixa de desempenho (sem piso)",
         len(base), base["CO_CURSO"].nunique()),
    ]
    return pd.DataFrame(linhas, columns=["etapa", "alunos", "cursos"]).set_index("etapa")


def composicao(reg: pd.DataFrame) -> pd.DataFrame:
    arq1 = c.ler_arq1()
    cursos = reg[["CO_CURSO", "NT_GER", "QT_ALUNOS"]].copy()
    cursos["CO_CURSO"] = cursos["CO_CURSO"].astype(str)
    df = cursos.merge(arq1, on="CO_CURSO", how="left", validate="one_to_one")
    df["area"] = df["CO_GRUPO"].map(AREA)
    df["categoria"] = df["CO_CATEGAD"].map(CATEGORIA).fillna("código " + df["CO_CATEGAD"])
    df["tipo"] = df["CO_CATEGAD"].isin(c.CATEGORIAS_PUBLICAS).map({True: "Pública", False: "Privada"})
    df["organizacao"] = df["CO_ORGACAD"].map(ORGANIZACAO).fillna("código " + df["CO_ORGACAD"])
    df["regiao"] = df["CO_REGIAO_CURSO"].map(REGIAO)
    df["uf"] = df["CO_UF_CURSO"].map(UF).fillna("código " + df["CO_UF_CURSO"])
    df["modalidade"] = df["CO_MODALIDADE"].map(MODALIDADE).fillna("código " + df["CO_MODALIDADE"])
    return df


def _cruzar(df, linha, coluna="area"):
    t = pd.crosstab(df[linha], df[coluna], margins=True, margins_name="Total")
    t.index.name = linha
    return t


def main() -> int:
    mr, mc, ma = c.importar_backend()
    rel = c.Relatorio("A5 — Caracterização da amostra")

    f = funil(mr, mc, ma)
    rel.checar("Funil: regressão = 161 cursos e 4.464 alunos",
               tuple(f.iloc[5]) == (4464, 161), f"{tuple(f.iloc[5])}")
    rel.checar("Funil: agrupamento = 161 cursos e 4.467 alunos",
               tuple(f.iloc[6]) == (4467, 161), f"{tuple(f.iloc[6])}")
    rel.checar("Funil: associação = 169 cursos e 4.657 alunos",
               tuple(f.iloc[7]) == (4657, 169), f"{tuple(f.iloc[7])}")

    arq3 = c.ler_refinado(3)
    pres = arq3["TP_PRES"].value_counts().rename(index=lambda k: f"{k} = {PRESENCA.get(k, '?')}").to_frame("alunos")
    pres.index.name = "TP_PRES"

    reg = c.base_regressao(mr)
    df = composicao(reg)
    rel.checar("Composição: todos os 161 cursos encontrados no arq1", df["CO_GRUPO"].notna().all())

    rel.info("## Funil de alunos e cursos\n\n" + c.tabela_md(f))
    rel.info("Presença no exame, recorte Norte + Nordeste (arq3):\n\n" + c.tabela_md(pres))
    rel.info("## Composição dos 161 cursos modelados\n\nPor categoria administrativa:\n\n"
             + c.tabela_md(_cruzar(df, "categoria")))
    rel.info("Por tipo de instituição:\n\n" + c.tabela_md(_cruzar(df, "tipo")))
    rel.info("Por organização acadêmica:\n\n" + c.tabela_md(_cruzar(df, "organizacao")))
    rel.info("Por região:\n\n" + c.tabela_md(_cruzar(df, "regiao")))
    rel.info("Por UF:\n\n" + c.tabela_md(_cruzar(df, "uf")))
    rel.info("Por modalidade:\n\n" + c.tabela_md(_cruzar(df, "modalidade")))

    q = df["QT_ALUNOS"].describe(percentiles=[0.25, 0.5, 0.75]).round(1).to_frame("alunos por curso").T
    rel.info("## Alunos por curso (161 cursos da regressão)\n\n" + c.tabela_md(q))

    nota = (df.groupby(["area", "tipo"])["NT_GER"].agg(cursos="size", media="mean", desvio="std").round(2))
    nota.index = [f"{a} — {t}" for a, t in nota.index]
    nota.index.name = "área — tipo"
    dif = df.groupby(["area", "tipo"])["NT_GER"].mean().unstack()
    dif["diferença (pública − privada)"] = dif["Pública"] - dif["Privada"]
    dif.index.name = "área"
    rel.info("## NT_GER por área e tipo de instituição (média simples das médias dos cursos)\n\n"
             + c.tabela_md(nota) + "\n\n" + c.tabela_md(dif.round(2)))

    c.SAIDA.mkdir(exist_ok=True)
    f.to_csv(c.SAIDA / "a5_funil.csv")
    df[["CO_CURSO", "QT_ALUNOS", "NT_GER", "CO_GRUPO", "area", "CO_CATEGAD", "categoria", "tipo",
        "CO_ORGACAD", "organizacao", "CO_REGIAO_CURSO", "regiao", "CO_UF_CURSO", "uf", "CO_MODALIDADE", "modalidade"]] \
        .to_csv(c.SAIDA / "a5_cursos_modelados.csv", index=False)
    caminho = rel.gravar("a5_caracterizacao_amostra.md")
    print(f"\nResumo gravado em {caminho}")
    return 1 if rel.falhas else 0


if __name__ == "__main__":
    sys.exit(main())
