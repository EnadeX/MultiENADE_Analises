"""
Alvo padronizado por área (critério C1, decisão L2).

Parâmetros nacionais, calculados nos microdados do Brasil inteiro (arq3 + arq1),
com as mesmas regras do recorte: aluno com NT_GER > 0 e curso com pelo menos
5 desses alunos. A média nacional da área é a média das médias dos cursos
(distribuição dos cursos, como no Conceito Enade), não a média dos alunos.

Como os parâmetros vêm de fora da amostra (Brasil inteiro), não dependem de
treino/teste: não há vazamento ao usá-los na validação cruzada (G4).

Alvos gerados por curso:
- NT_GER_c   (principal): média NT_GER do curso − média nacional da área
- NT_GER_z   (R1): NT_GER_c / desvio nacional das médias dos cursos da área
- NT_FGCE_z  (R2): formação geral e componente específico padronizados
                  separadamente (z nacional da área) e combinados 25% / 75%,
                  como o Conceito Enade faz (opção iii da G2)
- NT_GER     (R3): nota bruta
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

import _comum as c

N_MINIMO_ALUNOS = 5
PESO_FG, PESO_CE = 0.25, 0.75
NOTAS = ("NT_GER", "NT_FG", "NT_CE")


@lru_cache(maxsize=1)
def alunos_nacionais() -> pd.DataFrame:
    """Alunos de CC (4004) e SI (4006) do Brasil inteiro, com NT_GER > 0."""
    arq3 = pd.read_csv(c.MICRODADOS / "microdados2021_arq3.txt", sep=";", dtype=str,
                       usecols=["CO_CURSO", *NOTAS]).dropna(how="all")
    for n in NOTAS:
        arq3[n] = pd.to_numeric(arq3[n], errors="coerce")
    arq3 = arq3[arq3["NT_GER"].notna() & (arq3["NT_GER"] > 0)]
    cursos = c.ler_arq1(("CO_CURSO", "CO_GRUPO", "CO_REGIAO_CURSO", "CO_CATEGAD"))
    cursos = cursos[cursos["CO_GRUPO"].isin(c.GRUPOS_RECORTE)]
    return arq3.merge(cursos, on="CO_CURSO", how="inner", validate="many_to_one")


@lru_cache(maxsize=1)
def cursos_nacionais() -> pd.DataFrame:
    """Uma linha por curso (Brasil, CC e SI) com ≥ 5 alunos: médias, variância interna e n."""
    a = alunos_nacionais()
    g = a.groupby("CO_CURSO")
    df = g[list(NOTAS)].mean()
    df["VAR_NT_GER"] = g["NT_GER"].var(ddof=1)
    df["QT_ALUNOS"] = g.size()
    df = df.join(g[["CO_GRUPO", "CO_REGIAO_CURSO", "CO_CATEGAD"]].first())
    return df[df["QT_ALUNOS"] >= N_MINIMO_ALUNOS].reset_index()


@lru_cache(maxsize=1)
def parametros_area() -> pd.DataFrame:
    """Média e desvio nacionais (das médias dos cursos) por área, para NT_GER, NT_FG e NT_CE."""
    df = cursos_nacionais()
    linhas = {}
    for grupo, d in df.groupby("CO_GRUPO"):
        linha = {"cursos": len(d), "alunos": int(d["QT_ALUNOS"].sum())}
        for n in NOTAS:
            linha[f"media_{n}"] = d[n].mean()
            linha[f"desvio_{n}"] = d[n].std(ddof=1)
        linha["media_NT_GER_ponderada_alunos"] = np.average(d["NT_GER"], weights=d["QT_ALUNOS"])
        linhas[grupo] = linha
    p = pd.DataFrame.from_dict(linhas, orient="index")
    p.index.name = "CO_GRUPO"
    return p


def adicionar_alvos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Recebe cursos com CO_CURSO e devolve com CO_GRUPO, NT_FG, NT_CE (médias do
    curso, dos microdados nacionais) e os alvos NT_GER_c, NT_GER_z e NT_FGCE_z.
    A NT_GER que já vem no df é mantida (R3, nota bruta).
    """
    nac = cursos_nacionais().set_index("CO_CURSO")
    p = parametros_area()
    out = df.copy()
    out["CO_CURSO"] = out["CO_CURSO"].astype(str)
    extra = nac.loc[out["CO_CURSO"], ["CO_GRUPO", "NT_FG", "NT_CE", "VAR_NT_GER"]].reset_index(drop=True)
    out = pd.concat([out.reset_index(drop=True), extra], axis=1)
    pa = p.loc[out["CO_GRUPO"]].reset_index(drop=True)
    out["NT_GER_c"] = out["NT_GER"] - pa["media_NT_GER"]
    out["NT_GER_z"] = out["NT_GER_c"] / pa["desvio_NT_GER"]
    z_fg = (out["NT_FG"] - pa["media_NT_FG"]) / pa["desvio_NT_FG"]
    z_ce = (out["NT_CE"] - pa["media_NT_CE"]) / pa["desvio_NT_CE"]
    out["NT_FGCE_z"] = PESO_FG * z_fg + PESO_CE * z_ce
    return out


ALVOS = {
    "NT_GER_c": "principal: pontos acima/abaixo da média nacional da área",
    "NT_GER_z": "R1: z-score nacional por área",
    "NT_FGCE_z": "R2: FG e CE padronizados separadamente, 25% / 75%",
    "NT_GER": "R3: nota bruta",
}
