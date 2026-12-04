# MultiENADE — Análises de verificação

Scripts que produzem os números, as tabelas e as figuras do artigo do MultiENADE, componente do
ecossistema EnadeX. Os outros repositórios do ecossistema são o sistema
([EnadeX_Backend](https://github.com/EnadeX/EnadeX_Backend)) e o painel
([EnadeX_Frontend](https://github.com/EnadeX/EnadeX_Frontend)). A versão usada no artigo está
marcada com a tag `artigo-v1` nos três repositórios.

**Regra principal:** tudo aqui é **só leitura** em relação ao sistema. Os scripts leem os CSVs e `.joblib`
locais do backend e os microdados do INEP, ajustam modelos **em memória** e gravam só em `saida/`.
Não chamam o Supabase, não chamam endpoints, não gravam em `EnadeX_Backend/`.
Antes de qualquer medida, cada script confere se a base reproduz os resultados publicados pelo sistema
(`a0_conferencia_base.py`).

## Como reproduzir

1. Coloque, lado a lado na mesma pasta:
   - este repositório (`MultiENADE_Analises/`);
   - `EnadeX_Backend/` (tag `artigo-v1`), com o ambiente Python dele (`.venv`) instalado;
   - os microdados do ENADE 2021 do INEP, extraídos em
     `EnadeX_Documentacao/00_EnadeX_Geral/dados_enade/microdados_Enade_2021_LGPD/2.DADOS/`
     (caminho definido em `scripts/_comum.py`).
2. Rode cada script com o Python do `.venv` do backend, a partir desta pasta, por exemplo:
   `../EnadeX_Backend/.venv/bin/python scripts/a0_conferencia_base.py`.
3. Os resultados vão para `saida/`; as figuras são geradas por `figuras/gerar_figuras.py` e
   `figuras/gerar_figura_arquitetura.py`, que leem `saida/` e exportam PNG com o Chromium headless do Playwright.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `scripts/` | Scripts de análise A0–A9 e módulos comuns (`_comum.py`, `_alvo.py`, `_escada.py`) |
| `saida/` | CSVs e resumos gerados pelos scripts (dados agregados por curso, sem dados individuais) |
| `figuras/` | Figuras do artigo: HTML de origem e PNG (2×) |
| `referencias/` | PDFs das referências (não versionados, ver `.gitignore`) |

| Script | O que verifica |
|---|---|
| `a0_conferencia_base.py` | Se a base local reproduz os resultados do sistema |
| `a1_cluster_x_categoria.py` | Concordância dos grupos com a divisão pública × privada (ARI), com e sem cada pergunta |
| `a2_escolha_k.py` | Varredura do número de grupos (estabilidade e silhouette) |
| `a3_linha_de_base.py` | Escada de modelos na validação cruzada repetida |
| `a4_shap_direcao.py` | Contribuição e direção das variáveis (SHAP) |
| `a5_caracterizacao_amostra.py` | Funil de seleção e caracterização da amostra |
| `a6_robustez_convergencia.py` | Alvos alternativos, convergência entre as técnicas e R² dentro de cada setor |
| `a7_associacao_contraponto.py` | Regras de associação e validação em metades da base |
| `a8_escada_completa.py` | Escada completa e R² em 100 divisões treino/teste |
| `a9_complementares.py` | Análises descritivas complementares (sem critério de decisão prévio) |

Os critérios de decisão citados nos cabeçalhos dos scripts (C0–C9, D1–D6, L3–L8) estão descritos nas seções 3.5 a 3.8 do artigo.

## Referências

| Arquivo | Referência | Link |
|---|---|---|
| `Enade_2021_Relatorios_Sintese_Area_Ciencia_Computacao.pdf` | INEP. Relatório Síntese de Área Enade 2021 — Ciência da Computação | https://download.inep.gov.br/educacao_superior/enade/relatorio_sintese/2021/Enade_2021_Relatorios_Sintese_Area_Ciencia_Computacao.pdf |
| `Enade_2021_Relatorios_Sintese_Area_Sistemas_Informacao.pdf` | INEP. Relatório Síntese de Área Enade 2021 — Sistemas de Informação | mesma série do INEP (servidor com erro de certificado; baixar pelo navegador) |
| `Rezende_2022_RBIE_SI_socioeconomico.pdf` | REZENDE et al. RBIE, v. 30, p. 157-181, 2022. DOI 10.5753/rbie.2022.2093 | https://journals-sol.sbc.org.br/index.php/rbie/article/view/2093 |
| `Rosa_2021_RBIE_CC_longitudinal.pdf` | ROSA et al. RBIE, v. 29, p. 1463-1486, 2021. DOI 10.5753/rbie.2021.2073 | https://journals-sol.sbc.org.br/index.php/rbie/article/view/2073 |
| `VianaFilho_Carvalho_2025_WEI_Computacao.pdf` | VIANA FILHO; CARVALHO. WEI 2025, p. 1324-1334. DOI 10.5753/wei.2025.9291 | https://sol.sbc.org.br/index.php/wei/article/view/36263 |
| `Araujo_2017_UFC_dissertacao_ENADE2013.pdf` | ARAÚJO. Dissertação, CAEN/UFC, 2017 | https://repositorio.ufc.br/bitstream/riufc/29295/1/2017_dis_fhraraujo.pdf |
