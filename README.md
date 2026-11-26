# MultiENADE — Análises do novo argumento

Pasta separada do sistema (`EnadeX_Backend`, `EnadeX_Frontend`) e da documentação (`EnadeX_Documentacao`).
Pode virar um repositório próprio no futuro.

**Regra principal:** tudo aqui é **só leitura** em relação ao sistema. Os scripts leem os CSVs e `.joblib`
locais do backend e os microdados do INEP, ajustam modelos **em memória** e gravam só em `saida/`.
Não chamam o Supabase, não chamam endpoints, não gravam em `EnadeX_Backend/`.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `scripts/` | Scripts de análise A0–A8 e módulos comuns (`_comum.py`, `_alvo.py`, `_escada.py`); rodar com o Python do `.venv` do backend |
| `saida/` | CSVs e resumos gerados pelos scripts |
| `figuras/` | Figuras do artigo: `gerar_figuras.py` lê `saida/`, gera HTML + SVG com a identidade do front-end e exporta PNG (2×) com o Chromium headless do Playwright |
| `referencias/` | PDFs das referências do novo argumento (não versionados, ver `.gitignore`) |
| `backup_supabase_*/` | Cópias das tabelas de resultado do Supabase antes de cada reprocessamento (não versionadas) |

## Documentos de decisão (ficam na documentação, só locais)

Em `EnadeX_Documentacao/01_MultiENADE/artigo/`:
- `REVISAO_ARTIGO.local.md` — estado da revisão, decisões L1–L8, referências com links e páginas;
- `CRITERIOS_ANALISE.local.md` — critérios fixados antes de rodar os scripts (aprovados em 2026-11-22);
- `PLANO_NOVO_ARGUMENTO.local.md` — plano dos scripts A0–A8 e das correções B1–B6;
- `REVISAO_FABLE.local.md`, `REVISAO_FABLE_LOGICA.local.md` — revisões críticas.

## Referências

| Arquivo | Referência | Link |
|---|---|---|
| `Enade_2021_Relatorios_Sintese_Area_Ciencia_Computacao.pdf` | INEP. Relatório Síntese de Área Enade 2021 — Ciência da Computação | https://download.inep.gov.br/educacao_superior/enade/relatorio_sintese/2021/Enade_2021_Relatorios_Sintese_Area_Ciencia_Computacao.pdf |
| `Enade_2021_Relatorios_Sintese_Area_Sistemas_Informacao.pdf` | INEP. Relatório Síntese de Área Enade 2021 — Sistemas de Informação | mesma série do INEP (servidor com erro de certificado; baixar pelo navegador) |
| `Rezende_2022_RBIE_SI_socioeconomico.pdf` | REZENDE et al. RBIE, v. 30, p. 157-181, 2022. DOI 10.5753/rbie.2022.2093 | https://journals-sol.sbc.org.br/index.php/rbie/article/view/2093 |
| `Rosa_2021_RBIE_CC_longitudinal.pdf` | ROSA et al. RBIE, v. 29, p. 1463-1486, 2021. DOI 10.5753/rbie.2021.2073 | https://journals-sol.sbc.org.br/index.php/rbie/article/view/2073 |
| `VianaFilho_Carvalho_2025_WEI_Computacao.pdf` | VIANA FILHO; CARVALHO. WEI 2025, p. 1324-1334. DOI 10.5753/wei.2025.9291 | https://sol.sbc.org.br/index.php/wei/article/view/36263 |
| `Araujo_2017_UFC_dissertacao_ENADE2013.pdf` | ARAÚJO. Dissertação, CAEN/UFC, 2017 | https://repositorio.ufc.br/bitstream/riufc/29295/1/2017_dis_fhraraujo.pdf |
