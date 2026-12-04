"""
A9 — Análises complementares pedidas na revisão do orientador (2026-12-02). Sem critério de decisão
fixado antes: são descritivas e servem à discussão (seção 4.3) e ao método (seção 3.4).

1. Índice de trabalho e renda (PCA_ECON_1) com efeito positivo: de qual componente vem a associação com a
   nota? Correlação de Spearman de NT_GER_c com PCA_ECON_1, com cada variável econômica (QE_I08 renda,
   QE_I09 situação financeira, QE_I10 trabalho), com a idade média do curso (arq6, NU_IDADE) e com a
   proporção no turno noturno, nos 161 cursos e dentro de cada setor.
2. Valores ausentes: quantas linhas de cada arquivo do questionário, nos 161 cursos, ficam sem resposta
   (e, nos itens de percepção, quantas são 7 ou 8).

Só leitura. Saída: a9_complementares.md
"""
import sys

import pandas as pd

import _alvo as al
import _comum as c
import _escada as es

ECON = ["QE_I08_media", "QE_I09_media", "QE_I10_media"]
VARS = ["PCA_ECON_1"] + ECON + ["IDADE_media", "CO_TURNO_GRADUACAO_4"]
ROTULO = {
    "PCA_ECON_1": "índice de trabalho e renda (PCA_ECON_1)",
    "QE_I08_media": "renda familiar (QE_I08, média 0–6)",
    "QE_I09_media": "situação financeira (QE_I09, média 0–5)",
    "QE_I10_media": "trabalho (QE_I10, média 0–4)",
    "IDADE_media": "idade média (NU_IDADE)",
    "CO_TURNO_GRADUACAO_4": "turno noturno (proporção)",
}
ITENS = {17: "QE_I11", 19: "QE_I13", 21: "QE_I15", 14: "QE_I08", 15: "QE_I09", 16: "QE_I10", 10: "QE_I04",
         18: "QE_I12", 25: "QE_I19", 30: "QE_I24", 2: "CO_TURNO_GRADUACAO", 4: "QE_I57"}


def main() -> int:
    mr, _, _ = c.importar_backend()
    rel = c.Relatorio("A9 — Complementares: trabalho e renda; valores ausentes")

    # ------------------------------------------------------------ 1. trabalho e renda
    base = al.adicionar_alvos(es.base_escada(mr))
    base = base.rename(columns={f"{v}_x": v for v in ECON})
    a6 = pd.read_csv(c.MICRODADOS / "microdados2021_arq6.txt", sep=";", dtype=str, usecols=["CO_CURSO", "NU_IDADE"])
    a6["NU_IDADE"] = pd.to_numeric(a6["NU_IDADE"], errors="coerce")
    idade = a6.dropna().groupby("CO_CURSO")["NU_IDADE"].mean().rename("IDADE_media")
    base = base.merge(idade, left_on="CO_CURSO", right_index=True, how="left")
    pub = pd.read_csv(c.MDL_REGRESSAO / "dados_regressao_pos_treino.csv", dtype={"CO_CURSO": str})
    base = base.drop(columns=[x for x in ("PCA_ECON_1", "PCA_ECON_2") if x in base]).merge(
        pub[["CO_CURSO", "PCA_ECON_1"]], on="CO_CURSO", how="left", validate="one_to_one")
    rel.checar("Base com 161 cursos, idade e PCA_ECON_1 de produção", len(base) == 161
               and base[["IDADE_media", "PCA_ECON_1"] + ECON].notna().all().all())

    grupos = {"todos (161)": base, "públicas (74)": base[base["publica"] == 1],
              "privadas (87)": base[base["publica"] == 0]}
    com_nota = pd.DataFrame({g: d[VARS + ["NT_GER_c"]].corr(method="spearman")["NT_GER_c"][VARS]
                             for g, d in grupos.items()}).round(3)
    com_nota.index = [ROTULO[v] for v in com_nota.index]
    com_nota.index.name = "variável"
    com_indice = pd.DataFrame({g: d[VARS].corr(method="spearman")["PCA_ECON_1"][VARS[1:]]
                               for g, d in grupos.items()}).round(3)
    com_indice.index = [ROTULO[v] for v in com_indice.index]
    com_indice.index.name = "variável"
    medias = base.groupby("publica")[VARS + ["NT_GER_c"]].mean().round(2)
    medias.index = ["privadas" if i == 0 else "públicas" for i in medias.index]
    medias.index.name = "setor"
    rel.info("## 1. Trabalho e renda: correlação de Spearman com a nota centrada (NT_GER_c), por curso\n\n"
             + c.tabela_md(com_nota)
             + "\n\n### Correlação de Spearman com o índice (PCA_ECON_1)\n\n" + c.tabela_md(com_indice)
             + "\n\n### Médias por setor\n\n" + c.tabela_md(medias))

    # ------------------------------------------------------------ 2. ausentes
    cursos = set(base["CO_CURSO"].astype(str))
    linhas = []
    for arq, col in ITENS.items():
        d = c.ler_refinado(arq)
        d = d[d["CO_CURSO"].astype(str).isin(cursos)]
        v = d[col]
        vazio = v.isna() | (v.astype(str).str.strip() == "")
        n = pd.to_numeric(v, errors="coerce")
        linha = {"arquivo": f"arq{arq}", "item": col, "linhas": len(d), "sem resposta": int(vazio.sum()),
                 "% sem resposta": round(100 * vazio.mean(), 1),
                 "7 ou 8 (percepção)": int(n.isin([7, 8]).sum()) if col == "QE_I57" else "—"}
        linhas.append(linha)
    d4 = c.ler_refinado(4)
    d4 = d4[d4["CO_CURSO"].astype(str).isin(cursos)]
    n63 = pd.to_numeric(d4["QE_I63"], errors="coerce")
    linhas.append({"arquivo": "arq4", "item": "QE_I63", "linhas": len(d4), "sem resposta": int(n63.isna().sum()),
                   "% sem resposta": round(100 * n63.isna().mean(), 1), "7 ou 8 (percepção)": int(n63.isin([7, 8]).sum())})
    aus = pd.DataFrame(linhas).set_index("arquivo")
    rel.info("## 2. Valores ausentes nos 161 cursos (linhas = inscritos dos cursos)\n\n" + c.tabela_md(aus))

    caminho = rel.gravar("a9_complementares.md")
    print(f"\nResumo gravado em {caminho}")
    return 1 if rel.falhas else 0


if __name__ == "__main__":
    sys.exit(main())
