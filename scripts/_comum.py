"""
Módulo comum das análises do MultiENADE.

Regras (ver README da pasta):
- só leitura em relação ao sistema: lê CSVs e .joblib locais do backend e os
  microdados do INEP; nunca chama o Supabase nem grava em EnadeX_Backend/;
- modelos novos são ajustados só em memória;
- saídas vão para MultiENADE_Analises/saida/.

Reaproveita as funções puras de preparação do backend (preparar_dados_*), para
que a base usada aqui seja exatamente a do sistema. Importar os módulos do
backend não abre conexão com o banco (a conexão só acontece dentro das funções
multi_enade_modelo_*, que nunca são chamadas aqui).
"""
from __future__ import annotations

import sys
import warnings
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------- caminhos
RAIZ_ANALISES = Path(__file__).resolve().parents[1]
RAIZ_ENADEX = RAIZ_ANALISES.parent
BACKEND = RAIZ_ENADEX / "EnadeX_Backend"
MULTI = BACKEND / "multi_enade"
REFINADOS = MULTI / "refinamento_dados"
MDL_REGRESSAO = MULTI / "modelos" / "mdl_regressao"
MDL_CLUSTERS = MULTI / "modelos" / "mdl_clusters"
MDL_ASSOCIACAO = MULTI / "modelos" / "mdl_associacao"
MICRODADOS = (RAIZ_ENADEX / "EnadeX_Documentacao" / "00_EnadeX_Geral" / "dados_enade"
              / "microdados_Enade_2021_LGPD" / "2.DADOS")
SAIDA = RAIZ_ANALISES / "saida"

GRUPOS_RECORTE = ("4004", "4006")   # 4004 = Ciência da Computação (bacharelado); 4006 = Sistemas de Informação
REGIOES_RECORTE = ("1", "2")        # 1 = Norte; 2 = Nordeste
CATEGORIAS_PUBLICAS = ("1", "2", "3")  # CO_CATEGAD: 1 federal, 2 estadual, 3 municipal

warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=FutureWarning)


def importar_backend():
    """Coloca o backend no sys.path e devolve os módulos dos três modelos."""
    if str(BACKEND) not in sys.path:
        sys.path.insert(0, str(BACKEND))
    from multi_enade.modelos.mdl_regressao import modelo_regressao
    from multi_enade.modelos.mdl_clusters import modelo_clusters
    from multi_enade.modelos.mdl_associacao import modelo_associacao
    return modelo_regressao, modelo_clusters, modelo_associacao


# ---------------------------------------------------------------- leitura
def ler_refinado(numero: int) -> pd.DataFrame:
    """
    Lê arqN_refinado.csv como texto, igual ao que o Supabase devolve para as
    colunas do questionário (ler como número muda o resultado: por exemplo,
    o turno lido como 4.0 gera a coluna CO_TURNO_GRADUACAO_4.0 e a variável
    do modelo vira zero). NT_GER vem numérica do banco, então é convertida.
    """
    df = pd.read_csv(REFINADOS / f"arq{numero}_refinado.csv", dtype=str)
    if "NT_GER" in df.columns:
        df["NT_GER"] = pd.to_numeric(df["NT_GER"], errors="coerce")
    return df


def ler_arq1(colunas=("CO_CURSO", "CO_IES", "CO_CATEGAD", "CO_ORGACAD", "CO_GRUPO",
                      "CO_MODALIDADE", "CO_UF_CURSO", "CO_REGIAO_CURSO")) -> pd.DataFrame:
    """
    Microdados nacionais, arq1 (curso e IES), todos os cursos do Brasil.
    O arquivo tem uma linha por ALUNO; aqui volta uma linha por CURSO.
    """
    df = pd.read_csv(MICRODADOS / "microdados2021_arq1.txt", sep=";", dtype=str,
                     encoding="latin1", usecols=list(colunas))
    return df.dropna(how="all").drop_duplicates(subset="CO_CURSO").reset_index(drop=True)


def base_regressao(mr) -> pd.DataFrame:
    a = {n: ler_refinado(n) for n in (3, 4, 21, 2, 10, 14, 16, 15, 17, 18, 19, 25, 30)}
    return mr.preparar_dados_regressao(a[3], a[4], a[21], a[2], a[10], a[14], a[16],
                                       a[15], a[17], a[18], a[19], a[25], a[30])


def base_clusters(mc) -> pd.DataFrame:
    return mc.preparar_dados_cluster_triplo(ler_refinado(3), ler_refinado(4),
                                            ler_refinado(21), ler_refinado(17))


# ---------------------------------------------------------------- relatório
def tabela_md(df: pd.DataFrame) -> str:
    """Tabela Markdown sem depender do pacote tabulate (não está no .venv do backend)."""
    cab = [str(df.index.name or "")] + [str(col) for col in df.columns]
    linhas = ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)]
    for idx, row in df.iterrows():
        linhas.append("| " + " | ".join([str(idx)] + [str(v) for v in row.tolist()]) + " |")
    return "\n".join(linhas)


@dataclass
class Relatorio:
    """Junta as conferências de um script e grava o resumo em Markdown."""
    titulo: str
    linhas: list = field(default_factory=list)
    falhas: int = 0

    def checar(self, nome: str, ok: bool, detalhe: str = "") -> bool:
        marca = "OK" if ok else "FALHOU"
        self.falhas += 0 if ok else 1
        self.linhas.append(f"| {nome} | **{marca}** | {detalhe} |")
        print(f"[{marca}] {nome} — {detalhe}")
        return ok

    def info(self, texto: str):
        self.linhas.append(f"\n{texto}\n")
        print(texto)

    def gravar(self, nome_arquivo: str) -> Path:
        SAIDA.mkdir(exist_ok=True)
        cab = [f"# {self.titulo}", "",
               f"Resultado: **{'tudo conferido' if self.falhas == 0 else f'{self.falhas} falha(s)'}**", "",
               "| Conferência | Status | Detalhe |", "|---|---|---|"]
        caminho = SAIDA / nome_arquivo
        caminho.write_text("\n".join(cab + self.linhas) + "\n", encoding="utf-8")
        return caminho


# ---------------------------------------------------------------- clusters (plano B7)
N_INICIALIZACOES_KMEANS = 50  # B7: produção usa 10 e cai num ótimo local (ver saida/a2_escolha_k.md)


def clusters_b7(mc, k: int = 3):
    """
    Partição corrigida (plano B7): mesma base, padronização e semente 42 de produção,
    com n_init = 50. Fica só em memória até a leva do backend.
    Devolve (df com Cluster_ID e Cluster_Nome, lista de entradas, matriz padronizada).
    Cluster_Nome ainda segue a regra de produção (ranking da nota); os nomes por
    perfil (L8/B5) saem do A1.
    """
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler
    df = base_clusters(mc)
    df["CO_CURSO"] = df["CO_CURSO"].astype(str)
    entradas = [col for col in df.columns if col not in ("CO_CURSO", "QT_ALUNOS", "NT_GER")]
    z = StandardScaler().fit_transform(df[entradas])
    df["Cluster_ID"] = KMeans(k, random_state=42, n_init=N_INICIALIZACOES_KMEANS).fit_predict(z)
    nomes = mc.nomear_clusters(df.groupby("Cluster_ID")["NT_GER"].mean().to_frame())
    df["Cluster_Nome"] = df["Cluster_ID"].map(nomes)
    return df, entradas, z
